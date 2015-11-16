import random
import logging

from pyramid.config import Configurator
from pyramid.request import Request
from pyramid.response import Response
from pyramid.renderers import JSON
from pyramid.events import subscriber, NewResponse


from mist.io import main as iomain
from mist.core.cache import CacheMiddleware
# from mist.io import add_routes as add_routes_io
from mist.core.config import SESSION_OPTS, SOCIAL_AUTH_SETTINGS
from mist.core.config import SOCIAL_AUTH_KEYS
from mist.core.helpers import log_event, ip_from_request, params_from_request
from mist.core.helpers import user_from_email

from mist.core.exceptions import UserUnauthorizedError
from mist.core.exceptions import UserNotFoundError

from mongoengine import DoesNotExist
from mist.core.model2 import SessionToken, ApiToken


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

    app = CsrfMiddleware(app)

    app = AuthMiddleware(app)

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


class AuthMiddleware(object):
    def __init__(self, app):
        self.app = app

    def __call__(self, environ, start_response):
        request = Request(environ)
        session = None
        try:
            api_token = ApiToken.objects.get(
                token=request.headers.get('Authorization')
            )
            if api_token.is_valid():
                session = api_token
        except DoesNotExist:
            pass
        if session is None:
            session_token = request.cookies.get('session.id')
            try:
                session_token = SessionToken.objects.get(
                    token=request.cookies.get('session.id')
                )
                if session_token.is_valid():
                    session = session_token
            except DoesNotExist:
                pass
        if session is None:
            session = SessionToken(user_agent=request.user_agent,
                                   ip_address=ip_from_request(request))
            session.save()
        if isinstance(session, SessionToken):
            request.add_
        environ['session'] = session

        def session_start_response(status, headers, exc_info=None):
            if isinstance(session, SessionToken) and not session.last_accessed_at:
                cookie = 'session.id=%s' % session.token
                headers.append(('Set-cookie', cookie))
            session.touch()
            session.save()
            return start_response(status, headers, exc_info)

        return self.app(environ, session_start_response)


class CsrfMiddleware(object):
    """Middleware that performs CSRF token validation."""
    def __init__(self, app):
        self.app = app

    def __call__(self, environ, start_response):
        request = Request(environ)
        session = environ['session']
        if isinstance(session, SessionToken) and request.method != 'GET':
            csrf_token = request.headers.get('Csrf-Token', '').lower()
            if csrf_token != session.csrf_token:
                log.error("Bad CSRF token '%s'", csrf_token)
                if session.get_user() is not None:
                    email = session.email
                else:
                    email = params_from_request(request).get('email', '')
                log_event(email=email,
                          request_method=request.method,
                          request_path=request.path,
                          request_ip=ip_from_request(request),
                          user_agent=request.user_agent,
                          csrf_token=csrf_token,
                          session_csrf=session.csrf_token,
                          event_type='request',
                          action='csrf_validation',
                          error=True)
                start_response('403 Forbidden',
                               [('Content-Type', 'text/plain')])
                return ["Invalid csrf token\n"]
        return self.app(environ, start_response)
