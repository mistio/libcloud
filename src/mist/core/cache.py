import time
import random
import logging
import memcache

from pyramid.request import Request
from gevent import spawn, spawn_later
from mist.core.config import MEMCACHED_HOST, JOBQUEUE_LIMIT
from mist.io import main as iomain

log = logging.getLogger('mist.core.cache')

class CacheMiddleware(object):
    """ Middleware that retrieves cached responses from memached
    """
    
    def __init__(self, app = None):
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
                log.info("cache hit %s" % key)
                jobs = self.cache.get('jobs') or []
                if len(jobs) > JOBQUEUE_LIMIT:
                    log.warn('Too many pending jobs in the queue. Cache updating disabled!')
                else:
                    env = environ.copy()
                    env['beaker.get_session'] = env['bfg.routes.route'] = env['wsgi.errors'] = env['wsgi.input'] = ''
                    env['beaker.session'] = dict(env['beaker.session'])
                    jobs.append(['update_cache', userid, env, time.time() + 60])
                    if not self.cache.set('jobs', jobs):
                        log.warn('failed to update job queue for %s' % key)
                    else:
                        pass #task = spawn_later(2, self.update_cache)
                start_response('200 OK', [('Content-type', 'application/json'),])
                return cached_response
            else:
                log.info("cache miss %s" % key)
                result = self.app(environ, start_response)
                
                if not self.cache.set(key, result):
                    log.warn("failed to update the cache for key %s" % key)
                return result

    def check_cache(self):
        testkey = "test%d" % int(random.random()*100000)
        self.cache.set(testkey,'success')
        if self.cache.get(testkey) != 'success':
            log.error('memcache client is down!')
            return
        self.cache.delete(testkey)
        
    def update_cache(self):
        log.debug("updating cache")
        jobs = self.cache.get('jobs') or []
        if not jobs:
            return False
        if not self.cache.cas('jobs',jobs[1:]):
            log.error('failed to remove job from queue')
            return False
        else:
            log.info('job sucessfully removed. %d jobs left' % len(jobs[1:]))        
        action, userid, environ, expiry = jobs[0]
        userid = environ['beaker.session']['userid']
        key = userid + environ['PATH_INFO']
        key = key.encode('utf-8')
        if time.time() > expiry:
            log.info('job expired')
        else:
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
        return self.update_cache()
        
def run():
    # Set logging level
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(msg)s")
    app = CacheMiddleware(iomain({}))
    while True:
        if not app.update_cache():
            time.sleep(1)
            
        