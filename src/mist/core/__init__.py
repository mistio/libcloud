import os
import random
import logging
import json

import memcache

from gevent import wsgi, spawn_later

from pyramid.config import Configurator
from pyramid.request import Request
from pyramid.response import Response

from beaker.middleware import SessionMiddleware

from mist.io import main as iomain
from mist.core.config import MEMCACHED_HOST, LISTEN_HOST, SESSION_OPTS

import libcloud.security

# TODO: change this to true after finding a way to validate EC2 cert on OS X
libcloud.security.VERIFY_SSL_CERT = False

# Libcloud checks only the first available cert,
# check out libcloud/httplib_ssl.py line 71, so the following has still problems.
# When tested only with the Ubuntu certs under MacOSX, no effect.
#libcloud.security.CA_CERTS_PATH.append("cacert.pem")

log = logging.getLogger('mist.core')


def main(global_config, **settings):
    """ This function returns the mist.io WSGI application wrapper by the
        MistMiddleware.
    """
    config = Configurator(settings=settings)

    # core app routes
    config.add_static_view('static', 'static', cache_max_age=3600)
    config.add_route('home', '/')
    config.add_route('login', '/login')
    config.add_route('logout', '/logout')
    config.add_route('alerts', '/backends/{backend}/machines/{machine}/alerts')
    config.add_route('alert_settings', '/backends/{backend}/machines/{machine}/alerts/settings')
    config.scan()
    
    # make the core app
    app_core = config.make_wsgi_app()
    
    # mist.io app should be wrapped by CacheMiddleware
    app_io = CacheMiddleware(iomain(global_config))
    
    # mist middleware bridges the core and io apps
    app_mist = MistMiddleware(app_core, app_io)
    
    # session middleware wraps everything
    app = SessionMiddleware(app_mist, SESSION_OPTS)
    
    return app


def run():
    """ Start async WSGI server
    """
    # Set logging level
    logging.basicConfig(level=logging.DEBUG, format="%(asctime)s %(msg)s")
    
    # Patch beaker to work with memcached
    # https://bitbucket.org/bbangert/beaker/issue/79/attributeerror-when-accessing-a-memcached
    MemcachedNamespaceManager.__init__old = MemcachedNamespaceManager.__init__
    MemcachedNamespaceManager.__init__ = __beaker_memcached_patch
    log.info("monkey patched beaker's memcached module")
    
    # start pyramid app
    app = main({'__file__': 'development.ini', 'here': os.getcwd()})
    
    # start gevent wsgi server
    wsgi.WSGIServer(LISTEN_HOST, app, backlog=1024).serve_forever()


class MistMiddleware(object):
    """ Mist middleware that selects where to route requests
    """
    def __init__(self, app_core, app_io):
        #mist.core app
        self.app_core = app_core
        #mist.io app
        self.app_io = app_io

    def __call__(self, environ, start_response):
        req = Request(environ)
        session = environ['beaker.session']

        # Check to see if a value is in the session
        logged_in = 'userid' in session

        # check if logged in and request in mist.io valid paths
        if logged_in and self.app_io.routes_mapper(req)['match'] is not None:
            # TODO: enhance environ
            return self.app_io(environ, start_response)
        else:
            return self.app_core(environ, start_response)


class CacheMiddleware(object):
    """ Middleware that retrieves cached responses from memached
    """
    
    def __init__(self, app):
        self.app = app
        self.routes_mapper = app.routes_mapper
        self.cache = memcache.Client(MEMCACHED_HOST)
        self.cache.delete('test')
        self.cache.set('test','success')
        if self.cache.get('test') != 'success':
            log.warn('memcached not running on %s. API results will not be cached' % MEMCACHED_HOST)
            self.cache = False
        else:
            log.info('memcached up and running. API results will be cached')
        
    def __call__(self, environ, start_response):
        if environ['REQUEST_METHOD'] != "GET" or environ['PATH_INFO'] == '/' \
            or environ['PATH_INFO'].startswith('/static') or not self.cache:
            # don't ever cache /, /static* and non-GETs
            return self.app(environ, start_response)
        else:
            # calculate cache key
            userid = environ['beaker.session']['userid']
            key = userid + environ['PATH_INFO']
            key = key.encode('utf-8')
            try:
                cached_response = self.cache.get(key)
            except:
                cached_response = False
            
            if cached_response:
                log.debug("cache hit %s" % key)
                jobs = self.cache.get('jobs') or []
                env = environ.copy()
                env['beaker.get_session'] = env['bfg.routes.route'] = env['wsgi.errors'] = env['wsgi.input'] = ''
                env['beaker.session'] = dict(env['beaker.session'])
                jobs.append(['update_cache', userid, env])
                if not self.cache.set('jobs', jobs):
                    log.warn('failed to update job queue for %s' % key)
                else:
                    task = spawn_later(1, self.update_cache)
                start_response('200 OK', [('Content-type', 'application/json'),])
                return cached_response
            else:
                log.debug("cache miss %s" % key)
                result = self.app(environ, start_response)
                
                if not self.cache.set(key, result):
                    log.warn("failed to update the cache for key %s" % key)
                else:
                    print "cache update succesful"
                return result

    def update_cache(self): #app, environ, key):
        log.info("updating cache")
        testkey = "test%d" % int(random.random()*100000)
        self.cache.set(testkey,'success')
        if self.cache.get(testkey) != 'success':
            log.error('memcache client is down!')
            return
        jobs = self.cache.get('jobs') or []
        if not jobs:
            log.error('update_cache was called but jobs queue is empty!')
            return False
        if not self.cache.set('jobs',jobs[1:]):
            log.error('failed to remove job from queue')
            return False
        else:
            log.debug('job sucessfully removed. %d jobs left' % len(jobs[1:]))        
        action, userid, environ = jobs[0]
        userid = environ['beaker.session']['userid']
        key = userid + environ['PATH_INFO']
        key = key.encode('utf-8')
        log.debug('running action %s for %s' % (action, key))        
        request = Request(environ)        
        if self.app.routes_mapper(request)['match'] is not None:
            def no_response(a,b):
                return
            result = self.app(environ, no_response)
            if not self.cache.set(key, result):
                log.warn("failed to update the cache for key %s" % key)
            else:
                log.debug("cache update succesful for key %s" % key)
        else:
            log.error('invalid mist cache request %s' % environ)


from beaker.container import NamespaceManager
from beaker.exceptions import MissingCacheParameter
from beaker.ext.memcached import _client_libs, MemcachedNamespaceManager

def __beaker_memcached_patch(self, namespace, url,
                        memcache_module='auto',
                        data_dir=None, lock_dir=None,
                        **kw):
        NamespaceManager.__init__(self, namespace)

        _memcache_module = _client_libs[memcache_module]

        if not url:
            raise MissingCacheParameter("url is required")

        self.lock_dir = None
        if lock_dir:
            self.lock_dir = lock_dir
        elif data_dir:
            self.lock_dir = data_dir + "/container_mcd_lock"
        if self.lock_dir:
            verify_directory(self.lock_dir)

        self.mc = MemcachedNamespaceManager.clients.get(
                        (memcache_module, url),
                        _memcache_module.Client,
                        url.split(';'))
