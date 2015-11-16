import random
import logging

from pyramid.config import Configurator
from pyramid.request import Request
from pyramid.response import Response
from pyramid.renderers import JSON

from beaker.middleware import SessionMiddleware

from mist.io import main as iomain
from mist.core.cache import CacheMiddleware
# from mist.io import add_routes as add_routes_io
from mist.core.config import SESSION_OPTS, SOCIAL_AUTH_SETTINGS
from mist.core.config import SOCIAL_AUTH_KEYS
from mist.core.helpers import log_event, ip_from_request, params_from_request
from mist.core.helpers import user_from_email


from mist.core.exceptions import UserUnauthorizedError
from mist.core.exceptions import UserNotFoundError



from mist.core.tokena import SessionToken


log = logging.getLogger(__name__)


def main(global_config, **settings):
    """Returns the mist.io WSGI application wrapper by the MistMiddleware."""
    # TODO: uncomment these in certs don't validate
    # Libcloud checks only the first available cert. Check out
    # libcloud/httplib_ssl.py line 71, so the following has still problems.
    # When tested only with the Ubuntu certs under MacOSX, with
    # libcloud.security.CA_CERTS_PATH.append("cacert.pem")
    # no effect. However in Mountain Lion works
    # import libcloud.security
    # libcloud.security.VERIFY_SSL_CERT = False

    config = Configurator(settings=settings)
    # print "asdkjasdlkjaflksjdf#######################################"
    # session_factory = session_factory_from_settings({"mongo.sessions.secret":"asdas"})
    # print dir(session_factory)
    # # raise session_factory
    # config.set_session_factory(session_factory)
      # Add custom adapter to the JSON renderer to avoid serialization errors
    json_renderer = JSON()

    def string_adapter(obj, request):
        return str(obj)
    json_renderer.add_adapter(object, string_adapter)
    config.add_renderer('json', json_renderer)

    # import routes defined in mist.io
    # config.include(add_routes_io)

    # core app routes
    config.add_static_view('core', 'static', cache_max_age=3600)
    config.add_static_view('docs', path='../../mist.io/docs/build/')
    config.add_route('home', '/')
    config.add_route('about', '/about')
    config.add_route('pledge', '/pledge')
    config.add_route('pricing', '/pricing')
    config.add_route('plans', '/plans')
    config.add_route('login', '/login')
    config.add_route('login_service', 'login/{service}')
    config.add_route('logout', '/logout')
    config.add_route('register', '/register')
    config.add_route('confirm', '/confirm')
    config.add_route('update_monitoring',
                     '/backends/{backend}/machines/{machine}/monitoring')
    config.add_route('stats', '/backends/{backend}/machines/{machine}/stats')
    config.add_route('metrics',
                     '/backends/{backend}/machines/{machine}/metrics')
    config.add_route('metric', '/metrics/{metric}')
    # only monitor sends here autodiscovered new metrics
    config.add_route('new_metrics', '/new_metrics')
    config.add_route('monitoring', '/monitoring')
    config.add_route('deploy_plugin',
                     '/backends/{backend}/machines/{machine}/plugins/{plugin}')

    config.add_route('machines', '/backends/{backend}/machines')
    config.add_route('image', '/backends/{backend}/images/{image}')
    config.add_route('machine_rdp',
                     '/backends/{backend}/machines/{machine}/rdp')

    config.add_route('machine_tags',
                     '/backends/{backend}/machines/{machine}/tags')

    config.add_route('machine_tag',
                     '/backends/{backend}/machines/{machine}/tags/{tag}')

    config.add_route('rules', '/rules')
    config.add_route('rule', '/rules/{rule}')

    config.add_route('logs', '/logs')

    config.add_route('manage', '/manage')
    config.add_route('account', '/account')
    config.add_route('feedback', '/feedback')
    config.add_route('purchase', '/purchase')
    config.add_route('card', '/card')
    config.add_route('promo_codes', '/promo_codes')
    config.add_route('promo_code', '/promo_codes/{promo_code}')
    config.add_route('users', '/users')
    config.add_route('user_actions', '/users/{user}')
    config.add_route('invitation', '/invitation')
    config.add_route('set_password', '/set_password')
    config.add_route('forgot_password', '/forgot')
    config.add_route('reset_password', '/reset_password')
    config.add_route('delete_account', '/delete_account/{email}')
    config.add_route('check_auth', '/auth')
    config.add_route('su', '/su')
    config.add_route('stripe', '/stripe')

    config.add_route('scripts', '/scripts')
    config.add_route('script', '/scripts/{script_id}')
    config.add_route('job', '/jobs/{job_id}')
    config.add_route('story', '/stories/{story_id}')

    config.add_route('social.auth.login', '/social_auth/login/{backend}')
    config.add_route('social.auth.complete', '/social_auth/complete/{backend}')

    config.registry.settings.update(SOCIAL_AUTH_KEYS)
    config.registry.settings.update(SOCIAL_AUTH_SETTINGS)

    config.add_route('ibm_subscr', '/ibm_subscr')

    config.add_route('open_id_login', '/open_id_login')

    config.add_route('open_id_login_success', '/open_id_login/success')



    config.scan()

    # Set logging level
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(msg)s")

    # make the core app
    app_core = config.make_wsgi_app()

    # mist.io app should be wrapped by CacheMiddleware
    app_io = CacheMiddleware(iomain(global_config))

    # mist middleware bridges the core and io apps
    app = MistMiddleware(app_core, app_io)

    app = AuthMiddleware(app)
    
    # app = CsrfMiddleware(app)

    # session middleware wraps everything
    # app = SessionMiddleware(app, SESSION_OPTS)

    return app



class MistMiddleware(object):
    """Mist middleware that selects where to route requests"""
    def __init__(self, app_core, app_io):
        self.app_core = app_core
        self.app_io = app_io

    def __call__(self, environ, start_response):
        req = Request(environ)
        target = self.app_core
        if self.app_io.routes_mapper(req)['match'] is not None:
            if self.app_core.routes_mapper(req)['match'] is None:
                target = self.app_io
        return target(environ, start_response)


from pyramid.events import NewResponse
from pyramid.events import subscriber

@subscriber(NewResponse)
def mysubscriber(event):
   # here we add the response headers 
    session = event.request.environ["beaker.session"]
    if session.new:
        session.new = False
        session.save()
        event.response.set_cookie("beaker.session.id",session.token)
        event.response.headers.add("Cache","max-age:"+str(session.timeout))
        event.response.headers.add("Csrf-Token", session.csrf_token)

    print "##################################"
    if session.email:
        print "Authenticated Request"
    else:
        print "Not authenticated request"

class AuthMiddleware(object):
    def __init__(self,app):
        self.app = app
    def __call__(self, environ, start_response):
        request = Request(environ)
        cookie = request.headers.get("Cookie")
        agent = request.headers.get("User-Agent")
        host= request.headers.get("Host")
        max_age = request.headers.get("Cache-Control")
        session_token = request.cookies.get("beaker.session.id")
        api_token = request.cookies.get("token")
        csrf_token = request.headers.get('Csrf-Token', '').lower()
        try:
            body = request.json_body 
            password = body.get("password","")
            print "Got password"
            if password and request.path == '/login':
                email = body.get("email","")
                try:
                    user = user_from_email(email)
                except UserNotFoundError:
                    raise UserUnauthorizedError(email)
                if user.status != 'confirmed':
                    raise UserUnauthorizedError(email)
                if not user.check_password(password):
                    raise UserUnauthorizedError(email)
                # successfully authenticated
                print "Found User"
                session = SessionToken(email=email)
                print "session: ", session._data
                if body.get("remember",""):
                    session.timeout = 7*24*3600
                    session.ttl = 30*24*3600
                    session.remember = True
                else:
                    session.timeout = 3600
                    session.ttl = 30*24*3600
            if session_token:
                SessionToken.objects.get(token=session_token).invalidate()

        except:
            try:
                print "trying for token: ", session_token
                session= SessionToken.objects.get(token=session_token
                                                )
                print "session",session
                if session.is_valid():
                    print "Valid session"
                    session.touch()
                    if session.remember:
                        session.timeout = 7*24*3600
                    else:
                        session.timeout = 20
                else:
                    print "Not valid session"
                    raise UserUnauthorizedError()
            except:
                print "Anonymous session"
                session = SessionToken()

        if  request.method != 'GET' and (session.email or
                                        request.path == '/login'):
            try:
                SessionToken.objects.get(token=session_token,
                                        csrf_token=csrf_token)
            except:
                log.error("Bad CSRF token '%s'", csrf_token)
                start_response('403 Forbidden',
                               [('Content-Type', 'text/plain')])
                return ["Invalid csrf token\n"]                

        session.user_agent = agent 
        session.ip_address = host
        session.touch()
        session.save()

        environ["beaker.session"] = session
        
        return self.app(environ, start_response)


class CsrfMiddleware(object):
    """Middleware that performs CSRF token validation."""
    def __init__(self, app):
        self.app = app

    def __call__(self, environ, start_response):
        request = Request(environ)
        session = environ['beaker.session']
        # if 'csrf_token' not in session:
        #     session.csrf_token = hex(random.getrandbits(256))[2:-1]
        #     session.save()
        session_token = request.cookies.get("beaker.session.id")
        if  session_token and request.method != 'GET' and ('email' in session or
                                        request.path == '/login'):
            csrf_token = request.headers.get('Csrf-Token', '').lower()
            print "tokens:",session_token,csrf_token
            try:
                SessionToken.objects.get(token=session_token,
                                        csrf_token=csrf_token)
            except:
                log.error("Bad CSRF token '%s'", csrf_token)
                if 'email' in session:
                    email = session['email']
                else:
                    params = params_from_request(request)
                    if 'email' in request:
                        email = requests['email']
                    else:
                        email = ''
                log_event(email=email,
                          request_method=request.method,
                          request_path=request.path,
                          request_ip=ip_from_request(request),
                          user_agent=request.user_agent,
                          csrf_token=csrf_token,
                          session_csrf=session['csrf_token'],
                          event_type='request',
                          action='csrf_validation',
                          error=True)
                start_response('403 Forbidden',
                               [('Content-Type', 'text/plain')])
                return ["Invalid csrf token\n"]

        return self.app(environ, start_response)





from pyramid.session import (
    signed_deserialize,
    signed_serialize,
    )

def _set_cookie(
    request,
    response,
    cookie_name,
    cookie_max_age,
    cookie_path,
    cookie_domain,
    cookie_secure,
    cookie_httponly,
    secret,
    ):
    cookieval = signed_serialize(request.session.session_id, secret)
    response.set_cookie(
        cookie_name,
        value=cookieval,
        max_age=cookie_max_age,
        path=cookie_path,
        domain=cookie_domain,
        secure=cookie_secure,
        httponly=cookie_httponly,
        )

