from pyramid.config import Configurator
from mist.io import main as iomain
from webob import Request, Response
from beaker.middleware import SessionMiddleware
import libcloud.security

# TODO: change this to true after finding a way to validate EC2 certificate
#       the problem appears in MacOSX, but not in Ubuntu 10.04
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
            return self.app_io(environ, start_response)
        else:
            return self.app_core(environ, start_response)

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
    app = MistMiddleware(config.make_wsgi_app())
    app = SessionMiddleware(app, session_opts)
    return app
