import os
import pickle
import memcache

from pyramid.config import Configurator
from mist.io import main as iomain
from webob import Request, Response
from beaker.middleware import SessionMiddleware

import libcloud.security
# TODO: change this to true after finding a way to validate EC2 cert on OS X
libcloud.security.VERIFY_SSL_CERT = False

# Libcloud checks only the first available cert,
# check out libcloud/httplib_ssl.py line 71, so the following has still problems.
# When tested only with the Ubuntu certs under MacOSX, no effect.
#libcloud.security.CA_CERTS_PATH.append("cacert.pem")

session_opts = {
    'session.type': 'memory',
    'session.cookie_expires': True,
}

    
class MistMiddleware(object):
    """ Mist middleware that selects where to route requests
    """
    def __init__(self, app):
        #mist.core app
        self.app_core = app
        #mist.io app
        self.app_io = iomain({})

    def __call__(self, environ, start_response):
        req = Request(environ)
        session = environ['beaker.session']

        # Check to see if a value is in the session
        logged_in = 'userid' in session

        # check if logged in and request in mist.io valid paths
        if logged_in and self.app_io.routes_mapper(req)['match'] is not None:
            # TODO: enhance environ
            #return CacheMiddleware(self.app_io)(environ, start_response)
            return self.app_io(environ, start_response)
        else:
            return self.app_core(environ, start_response)

class CacheMiddleware(object):
    """ Middleware that retrieves cached responses from memached
    """
    
    def __init__(self, app):
        self.app = app
        self.cache = memcache.Client(['127.0.0.1:11211'])
        
    def __call__(self, environ, start_response):
        if environ['REQUEST_METHOD'] != "GET" or environ['PATH_INFO'] == '/' \
            or environ['PATH_INFO'].startswith('/static'):
            # don't ever cache /, /static* and non-GETs
            return self.app(environ, start_response)
        else:
            # calculate cache key
            key = environ['beaker.session']['userid'] + environ['PATH_INFO']
            key = key.encode('utf-8')
            print "key:" + key
            try:
                cached_response = pickle.loads(self.cache.get(key))
                start_response('200 OK', [])
                print "cache hit"
                return cached_response
            except:
                cached_response = False
            
               
            if cached_response.__class__ is Response:
                print "cache hit"
                # There is something in the memcache, so let's breed!
                pid = os.fork()
                if pid == 0:
                    #Child Process returns cached value
                    start_response(cached_response.status, cached_response.headers)
                    return Response('OK', 200) #cached_response
                else:
                    #Parent Process updates cache
                    result = self.app(environ, start_response)
                    if not self.cache.set(key, pickle.dumps(result)):
                        print "failed to update the cache for key %s" % key
                    else:
                        print "cache update succesfully"
            else:
                print "cache miss"
                result = self.app(environ, start_response)
                
                if not self.cache.set(key, pickle.dumps(result)):
                    print "failed to update the cache for key %s" % key
                else:
                    print "cache update succesful"
                return result
                                    
def main(global_config, **settings):
    """ This function returns the mist.io WSGI application wrapper by the
        MistMiddleware.
    """
    config = Configurator(settings=settings)

    config.add_static_view('static', 'static', cache_max_age=3600)
    config.add_route('home', '/')
    config.add_route('login', '/login')
    config.add_route('logout', '/logout')
    config.add_route('alerts', '/backends/{backend}/machines/{machine}/alerts')
    config.add_route('alert_settings', '/backends/{backend}/machines/{machine}/alerts/settings')

    config.scan()
    app = config.make_wsgi_app()
    app = MistMiddleware(app)
    app = SessionMiddleware(app, session_opts)
    return app
