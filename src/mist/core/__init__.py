import os
import logging
import json
import requests

from hashlib import sha256

from gevent import wsgi

from pyramid.config import Configurator
from pyramid.request import Request
from pyramid.response import Response
from pyramid.renderers import JSONP

from pyramid_mailer.mailer import Mailer

from pymongo import Connection

from beaker.middleware import SessionMiddleware

from mist.io import main as iomain
from mist.core.config import MAILER_SETTINGS
from mist.core.config import LISTEN_HOST
from mist.core.config import SESSION_OPTS
from mist.core.config import BACKENDS
from mist.core.config import KEYPAIRS
from mist.core.cache import CacheMiddleware

log = logging.getLogger('mist.core')


def main(global_config, **settings):
    """ This function returns the mist.io WSGI application wrapper by the
        MistMiddleware.
    """
    import libcloud.security

    # TODO: change this to true after finding a way to validate EC2 cert on OS X
    libcloud.security.VERIFY_SSL_CERT = False

    # Patch beaker to work with memcached
    # https://bitbucket.org/bbangert/beaker/issue/79/attributeerror-when-accessing-a-memcached
    MemcachedNamespaceManager.__init__old = MemcachedNamespaceManager.__init__
    MemcachedNamespaceManager.__init__ = __beaker_memcached_patch
    log.info("monkey patched beaker's memcached module")
    # Libcloud checks only the first available cert,
    # check out libcloud/httplib_ssl.py line 71, so the following has still problems.
    # When tested only with the Ubuntu certs under MacOSX, no effect.
    #libcloud.security.CA_CERTS_PATH.append("cacert.pem")
    config = Configurator(settings=settings)

    # setup mailer
    #config.include('pyramid_mailer')
    config.registry['mailer'] = Mailer.from_settings(MAILER_SETTINGS)

    # enable jsonp renderer
    config.add_renderer('jsonp', JSONP(param_name='callback'))

    # core app routes
    config.add_static_view('core', 'static', cache_max_age=3600)
    config.add_route('home', '/')
    config.add_route('login', '/login')
    config.add_route('logout', '/logout')
    config.add_route('register', '/register')
    config.add_route('confirm', '/confirm')
    config.add_route('backends', '/backends')
    config.add_route('backend_action', '/backends/{backend}')
    config.add_route('alerts', '/backends/{backend}/machines/{machine}/alerts')
    config.add_route('alert_settings', '/backends/{backend}/machines/{machine}/alerts/settings')
    config.add_route('monitoring', '/backends/{backend}/machines/{machine}/monitoring')
    config.add_route('stats', '/backends/{backend}/machines/{machine}/stats')
    config.add_route('realstats', '/backends/{backend}/machines/{machine}/realstats')

    config.scan()

    # Set logging level
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(msg)s")

    # make the core app
    app_core = config.make_wsgi_app()

    # mist.io app should be wrapped by CacheMiddleware
    app_io = CacheMiddleware(iomain(settings))

    # mist middleware bridges the core and io apps
    app_mist = MistMiddleware(app_core, app_io)

    # session middleware wraps everything
    app = SessionMiddleware(app_mist, SESSION_OPTS)

    return app


def dbinit():
    """ Load fixtures in mongodb
    """
    conn = Connection()
    if not conn:
        print "Can't connect to mongodb"

    username = raw_input("email: ")
    password = sha256(raw_input("password: ")).hexdigest()
    users = conn.mist.users
    users.remove({'email' : username})
    user = {'email'     : username,
            'password': password,
            'status'    : 'confirmed',
            'backends'  : BACKENDS,
            'keypairs'  : KEYPAIRS}
    if users.save(user, safe=True):
        print "OK"

    uri = "http://experiment.unweb.me:6543"
    hostname = "experiment.unweb.me"
    monitors = conn.mist.monitors
    monitors.remove({'hostname' : hostname})
    monitor = {'uri': uri, 'hostname': hostname, 'status': 'invalid', 'users': 0 }
    r = requests.get(uri+"/machines")
    if r.status_code == 200:
        monitor['status'] = 'active'
        monitor['users'] = len(r.json)

    if monitors.save(monitor, safe=True):
        print "Added " + hostname + " as a monitoring server"


def run():
    """ Start async WSGI server
    """
    # start pyramid app
    app = main({'__file__': os.getcwd() + '/development.ini', 'here': os.getcwd()})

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
        logged_in = 'email' in session

        # check if logged in and request in mist.io valid paths
        if logged_in and self.app_io.routes_mapper(req)['match'] is not None:
            # TODO: enhance environ
            return self.app_io(environ, start_response)
        else:
            return self.app_core(environ, start_response)


# Beaker memcached monkeypatch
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
