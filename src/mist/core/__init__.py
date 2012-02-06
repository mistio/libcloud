from pyramid.config import Configurator
from mist.io import main as iomain
from webob import Request, Response

class MistMiddleware(object):
    """ Mist middleware that selects where to route requests 
    """
    def __init__(self, app):
        self.app_core = app
        self.app_io = iomain({})

    def __call__(self, environ, start_response):
        req = Request(environ)
        if self.app_core.routes_mapper(req)['match'] is not None:
            return self.app_core(environ, start_response) 
        elif self.app_io.routes_mapper(req)['match'] is not None:
            # enhance environ
            return self.app_io(environ, start_response)
        else:
            # 404
            response_headers = []
            start_response('404 Not Found', response_headers)
            return

def main(global_config, **settings):
    """ This function returns a Pyramid WSGI application.
    """
    config = Configurator(settings=settings)
    config.add_static_view('static', 'static', cache_max_age=3600)
    config.add_route('home', '/')
    config.scan()
    app = MistMiddleWare(config.make_wsgi_app())
    return app
