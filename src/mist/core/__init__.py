import logging

from pyramid.config import Configurator
from pyramid.request import Request
from pyramid.renderers import JSON

from mist.io import main as iomain
from mist.core.cache import CacheMiddleware
# from mist.io import add_routes as add_routes_io
from mist.core.config import SESSION_OPTS, SOCIAL_AUTH_SETTINGS
from mist.core.config import SOCIAL_AUTH_KEYS
from mist.core.helpers import log_event, ip_from_request, params_from_request


from mist.core.exceptions import UserUnauthorizedError
from mist.core.exceptions import UserNotFoundError

from mist.core.auth.middleware import AuthMiddleware
from mist.core.auth.models import SessionToken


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

    config.add_route('ping', '/ping')

    config.add_route('api_v1_tokens', '/api/v1/tokens')
    config.add_route('tokens', '/tokens')
    config.add_route('api_v1_sessions', '/api/v1/sessions')
    config.add_route('sessions', '/sessions')
    config.add_route('api_v1_update_monitoring', '/api/v1/clouds/{cloud}/machines/{machine}/monitoring')
    config.add_route('update_monitoring', '/clouds/{cloud}/machines/{machine}/monitoring')
    config.add_route('api_v1_stats', '/api/v1/clouds/{cloud}/machines/{machine}/stats')
    config.add_route('stats', '/clouds/{cloud}/machines/{machine}/stats')
    config.add_route('api_v1_metrics', '/api/v1/clouds/{cloud}/machines/{machine}/metrics')
    config.add_route('metrics', '/clouds/{cloud}/machines/{machine}/metrics')
    config.add_route('api_v1_metric', '/api/v1/metrics/{metric}')
    config.add_route('metric', '/metrics/{metric}')
    # only monitor sends here autodiscovered new metrics
    config.add_route('new_metrics', '/new_metrics')
    config.add_route('api_v1_monitoring', '/api/v1/monitoring')
    config.add_route('monitoring', '/monitoring')
    config.add_route('api_v1_deploy_plugin', '/api/v1/clouds/{cloud}/machines/{machine}/plugins/{plugin}')
    config.add_route('deploy_plugin', '/clouds/{cloud}/machines/{machine}/plugins/{plugin}')

    config.add_route('api_v1_machines', '/api/v1/clouds/{cloud}/machines')
    config.add_route('machines', '/clouds/{cloud}/machines')
    config.add_route('api_v1_image', '/api/v1/clouds/{cloud}/images/{image}')
    config.add_route('image', '/clouds/{cloud}/images/{image}')
    config.add_route('api_v1_machine_rdp', '/api/v1/clouds/{cloud}/machines/{machine}/rdp')
    config.add_route('machine_rdp', '/clouds/{cloud}/machines/{machine}/rdp')

    config.add_route('api_v1_machine_tags', '/api/v1/clouds/{cloud}/machines/{machine}/tags')
    config.add_route('machine_tags', '/clouds/{cloud}/machines/{machine}/tags')

    config.add_route('api_v1_machine_tag', '/api/v1/clouds/{cloud}/machines/{machine}/tags/{tag}')
    config.add_route('machine_tag', '/clouds/{cloud}/machines/{machine}/tags/{tag}')

    config.add_route('api_v1_rules', '/api/v1/rules')
    config.add_route('rules', '/rules')
    config.add_route('api_v1_rule', '/api/v1/rules/{rule}')
    config.add_route('rule', '/rules/{rule}')
    config.add_route('rule_triggered', '/rule_triggered')

    config.add_route('api_v1_logs', '/api/v1/logs')
    config.add_route('logs', '/logs')

    config.add_route('api_v1_scripts', '/api/v1/scripts')
    config.add_route('scripts', '/scripts')
    config.add_route('api_v1_script', '/api/v1/scripts/{script_id}')
    config.add_route('script', '/scripts/{script_id}')

    config.add_route('api_v1_cronjobs', '/api/v1/cronjobs')
    config.add_route('cronjobs', '/cronjobs')
    config.add_route('api_v1_cronjob', '/api/v1/cronjobs/{job_id}')
    config.add_route('cronjob', '/cronjobs/{cronjob_id}')

    config.add_route('api_v1_job', '/api/v1/jobs/{job_id}')
    config.add_route('job', '/jobs/{job_id}')

    config.add_route('api_v1_story', '/api/v1/stories/{story_id}')
    config.add_route('story', '/stories/{story_id}')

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

    config.add_route('api_v1_scripts', '/api/v1/scripts')
    config.add_route('scripts', '/scripts')
    config.add_route('api_v1_script', '/api/v1/scripts/{script_id}')
    config.add_route('script', '/scripts/{script_id}')

    config.add_route('cronjobs', '/cronjobs')
    config.add_route('cronjob', '/cronjobs/{cronjob_id}')

    config.add_route('api_v1_job', '/api/v1/jobs/{job_id}')

    config.add_route('job', '/jobs/{job_id}')
    config.add_route('story', '/stories/{story_id}')

    config.add_route('social.auth.login', '/social_auth/login/{backend}')
    config.add_route('social.auth.complete', '/social_auth/complete/{backend}')

    config.registry.settings.update(SOCIAL_AUTH_KEYS)
    config.registry.settings.update(SOCIAL_AUTH_SETTINGS)

    config.add_route('ibm_subscr', '/ibm_subscr')

    config.add_route('open_id_login', '/open_id_login')

    config.add_route('open_id_login_success', '/open_id_login/success')

    config.add_route('swagger', '/swagger')
    config.add_route('swaggerui', '/swagger/ui')

    config.scan()

    # Set logging level
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(msg)s")

    # make the core app
    app_core = config.make_wsgi_app()
    app_io = iomain(global_config)

    # mist.io app should be wrapped by CacheMiddleware
    app_io = CacheMiddleware(app_io)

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


class CsrfMiddleware(object):
    """Middleware that performs CSRF token validation."""

    exempt = ('/auth', '/new_metrics', '/rule_triggered', '/stripe')

    def __init__(self, app):
        self.app = app

    def __call__(self, environ, start_response):
        request = Request(environ)
        session = environ['session']
        # when someone is POSTing to /auth (check_auth) then he is trying
        # to authenticate and does not have a csrf token in the SessionToken
        # which has been produced by default
        if request.path not in self.exempt:
            if isinstance(session, SessionToken):
                if request.method in ('POST', 'PUT', 'PATCH', 'DELETE'):
                    csrf_token = request.headers.get('Csrf-Token', '').lower()
                    if csrf_token != session.csrf_token:
                        log.error("Bad CSRF token '%s'", csrf_token)
                        user = session.get_user()
                        if user is not None:
                            email = user.email
                        else:
                            email = params_from_request(request).get('email',
                                                                     '')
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
