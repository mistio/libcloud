import os
import time
import random
import logging
import memcache

from libcloud.compute.types import Provider

from pymongo import MongoClient

from pyramid.request import Request
from gevent import Greenlet
from mist.io import main as iomain

log = logging.getLogger('mist.core.cache')


class CacheMiddleware(object):
    """Middleware that retrieves cached responses from memached"""
    def __init__(self, app = None):
        self.app = app
        self.routes_mapper = app.routes_mapper
        self.host = app.registry.settings['memcached_host']
        self.cache = memcache.Client(self.host)
        self.queue_limit = app.registry.settings['jobqueue_limit']
        self.no_cache_urls = app.registry.settings['no_cache_urls']
        if not app.registry.settings.get('api_cache', True):
            log.warn("API caching is off")
            self.cache = False
        elif not self.check_cache():
            log.warn('memcached not running on %s. API results will not be cached'\
                     % self.host)
            self.cache = False
        else:
            log.info('memcached up and running. API results will be cached')

    def __call__(self, environ, start_response):
        if environ['REQUEST_METHOD'] != "GET" or\
          environ['PATH_INFO'] in self.no_cache_urls or\
          environ['PATH_INFO'].startswith('/static') or\
          environ['PATH_INFO'].startswith('/resources') or\
          environ['PATH_INFO'].startswith('/keys') or\
          environ['PATH_INFO'].endswith('/shell') or\
          not self.cache:
            # don't cache /static, non-GETs and the list provided
            return self.app(environ, start_response)
        else:
            # calculate cache key
            email = environ['beaker.session']['email']
            key = email + environ['PATH_INFO']
            key = key.encode('utf-8')

            # delete uncachable objects from environment
            env = environ.copy()

            env['beaker.get_session'] = ''
            env['bfg.routes.route'] = ''
            env['wsgi.errors'] = ''
            env['wsgi.input'] = ''
            env['wsgi.file_wrapper'] = ''
            env['gunicorn.socket'] = ''
            env['beaker.session'] = dict(env['beaker.session'])

            job = ['update_cache', env, time.time() + 60]
            try:
                cached_response = self.cache.get(key)
            except:
                cached_response = False

            if cached_response:
                log.debug('cache hit %s' % key)
                jobs = self.cache.get('jobs') or []

                if len(jobs) > self.queue_limit:
                    log.warn('Too many jobs in the queue. Cache updating disabled!')
                else:
                    jobs.append(job)
                    if not self.cache.cas('jobs', jobs):
                        log.warn('Failed to update job queue for %s' % key)

                start_response('200 OK',
                               [('Content-type', 'application/json'),])
                return cached_response
            else:
                log.info('cache miss %s' % key)
                task = MistGreenlet(self.app, job)
                task.start()
                result = task.get() #self.app(environ, start_response)
                if result == ['Backend unavailable']  or not self.cache.set(key, result):
                    log.warn('Failed to update the cache for key %s' % key)
                    start_response('503 Backend unavailable', [])
                else:
                    start_response('200 OK',
                                   [('Content-type', 'application/json'),])
                return result

    def check_cache(self):
        testkey = 'test%d' % int(random.random()*100000)
        self.cache.set(testkey,'success')
        if self.cache.get(testkey) != 'success':
            log.error('memcache client is down!')
            return False
        self.cache.delete(testkey)
        return True

    def update_cache(self):
        log.debug('updating cache')
        jobs = self.cache.get('jobs') or []
        if not jobs:
            return False
        # try to remove the first job from the queue
        if self.cache.cas('jobs',jobs[1:]):
            task = MistGreenlet(self.app, jobs[0])
            task.start_later(1)
            log.info('Job sucessfully removed. %d jobs left' % len(jobs[1:]))
            return True
        else:
            log.error('Failed to remove job from queue')
            return False
        
    def update_metrics(self):
        log.debug('updating metrics')
        jobs = self.cache.get('metric_jobs') or []
        if not jobs:
            return False
        # try to remove the first job from the metric queue
        job = jobs[0]
        if self.cache.cas('metric_jobs',jobs[1:]):
            if job[0] == 'update_machine_count':
                email = job[1]
                backend_id = job[2]
                machine_count = job[3]
                connection = MongoClient(self.app.registry.settings['mongo_uri'])
                db = connection['mist']
                users = db.users
                user = users.find_one({'email': email})
                try:
                    backend = user['backends'][backend_id]
                    if backend.get('machine_count', 0) != machine_count:
                        backend['machine_count'] = machine_count
                        total_machine_count = 0
                        for b in user['backends']:
                            total_machine_count += user['backends'][b].get('machine_count', 0)
                        user['total_machine_count'] = total_machine_count
                        users.save(user)
                        log.info('updated machine count for user %s' % email)
                            
                    return True
                except:
                    log.warn('something went wrong when updating machine count for user %s' % email)
                    return False
            else:
                log.warn('unknown metric job type: %s' % job[0])
                return False
        else:
            log.error('Failed to remove job from metric queue')
            return False        


class MistGreenlet(Greenlet):
    def __init__(self, app, job):
        Greenlet.__init__(self)
        self.action, self.environ, self.expiry = job
        self.email = self.environ['beaker.session']['email']
        key = self.email + self.environ['PATH_INFO']
        self.key = key.encode('utf-8')
        self.app = app
        self.host = app.registry.settings['memcached_host']
        self.cache = memcache.Client(self.host)

    def _run(self):
        if time.time() > self.expiry:
            log.info('job expired')
            return

        log.info('running action %s for %s' % (self.action, self.key))
        request = Request(self.environ)
        if self.app.routes_mapper(request)['match'] is not None:
            def no_response(a,b):
                return
            result = self.app(self.environ, no_response)
            #if result.__class__ != list:
            if result == ['Backend unavailable'] or\
              not self.cache.set(self.key, result):
                log.warn('Failed to update the cache for key %s' % self.key)
                log.info(result)
            else:
                log.debug('Cache update succesful for key %s' % self.key)
        else:
            log.error('Invalid mist cache request %s' % self.environ)
            return
        return result

    def __str__(self):
        return 'MistGreenlet(%s)' % self.key


def run():
    # Set logging level
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(msg)s")

    # TODO: uncomment these if certs don't validate, possible in MacOSX
    #import libcloud.security
    #libcloud.security.VERIFY_SSL_CERT = False
    from gevent import monkey
    monkey.patch_all()
    log.info('patched')

    # Import settings from settings.py
    user_config = {}
    execfile(os.getcwd() + '/settings.py',
            {'Provider': Provider},
            user_config)

    # Set settings using sensible defaults where applicable
    settings = {}
    settings['memcached_host'] = user_config.get('MEMCACHED_HOST', ['127.0.0.1:11211'])
    settings['no_cache_urls'] = user_config.get('NO_CACHE_URLS', ['/'])
    settings['jobqueue_limit'] = user_config.get('JOBQUEUE_LIMIT', 20)
    settings['mongo_uri'] = user_config.get('MONGO_URI', 'localhost:27017')

    app = CacheMiddleware(iomain(settings))
    while True:
        if not app.update_cache():
            time.sleep(.1)
        if not app.update_metrics():
            time.sleep(.1)
