import time
import logging

from pyramid.config import Configurator
from pyramid.request import Request
from pyramid.renderers import JSON

from mongoengine import connect

from mist.io import main as iomain
from mist.core import config


log = logging.getLogger(__name__)


def mongo_connect():
    """Connect mongoengine to mongo db. This connection is reused everywhere"""
    for i in xrange(30):
        try:
            log.info("Attempting to connect to %s...", config.MONGO_URI)
            connect(db='mist2', host=config.MONGO_URI)
        except Exception as exc:
            log.warning("Error connecting to mongo, will retry in 1 sec: %r",
                        exc)
            time.sleep(1)
        else:
            log.info("Connected...")
            break
    else:
        log.critical("Unable to connect to %s: %r", config.MONGO_URI, exc)
        raise exc


try:
    import uwsgi
except ImportError:
    log.info('Not in uwsgi context')
    mongo_connect()
else:
    log.info('Uwsgi context')
    from uwsgidecorators import postfork
    mongo_connect = postfork(mongo_connect)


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

    import mist.core.auth.middleware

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

    # polymer resources
    config.add_static_view('bower_components', path='../../../bower_components')
    config.add_static_view('elements', path='../../mist.io/app/elements')
    config.add_static_view('assets', path='../../mist.io/app/images')
    config.add_static_view('styles', path='../../mist.io/app/styles')

    config.add_route('home', '/')
    config.add_route('version', '/version')
    config.add_route('toggle_ui', '/toggle-ui/{ui}')
    config.add_route('add-cloud', '/add-cloud')
    config.add_route('machines', '/machines')
    config.add_route('machine', '/machines/{machine_id}')
    config.add_route('machine-tags', '/machines/{machine_id}/tags')
    config.add_route('create-machine', '/create-machine')
    config.add_route('images', '/images')
    config.add_route('image', '/images/{image_id}')
    config.add_route('keys', '/keys')
    config.add_route('key', '/keys/{key_id}')
    config.add_route('add-key', '/add-key')
    config.add_route('scripts', '/scripts')
    config.add_route('script', '/scripts/{script_id}')
    config.add_route('run-script', '/run-script/{script_id}')
    config.add_route('add-script', '/add-script')
    config.add_route('networks', '/networks')
    config.add_route('network', '/networks/{network_id}')
    config.add_route('add-network', '/add-network')
    config.add_route('job', '/jobs/{job_id}')
    config.add_route('story', '/stories/{story_id}')
    config.add_route('templates', '/templates')
    config.add_route('template', '/templates/{template_id}')
    config.add_route('add-template', '/add-template')
    config.add_route('stacks', '/stacks')
    config.add_route('stack', '/stacks/{stack_id}')
    config.add_route('create-stack', '/create-stack/{template_id}')
    config.add_route('teams', '/teams')
    config.add_route('team', '/teams/{team_id}')
    config.add_route('member', '/members/{member_id}')
    config.add_route('add-member-in-teams', '/members/{member_id}/add-in-teams')
    config.add_route('add-team', '/add-team')
    config.add_route('my-account', '/my-account')
    config.add_route('tunnel', '/tunnels/{tunnel_id}')
    config.add_route('tunnels', '/tunnels')
    config.add_route('add-tunnel', '/add-tunnel')


    config.add_route('about', '/about')
    config.add_route('product', '/product')
    config.add_route('orchestration', '/orchestration')
    config.add_route('role_based_access', '/role_based_access')
    config.add_route('pledge', '/pledge')
    config.add_route('pricing', '/pricing')
    config.add_route('plans', '/plans')
    config.add_route('switch_context', '/switch_context')
    config.add_route('switch_context_org', '/switch_context/{org_id}')
    config.add_route('login', '/login')
    config.add_route('login_service', 'login/{service}')
    config.add_route('logout', '/logout')
    config.add_route('register', '/register')
    config.add_route('request_info', '/request-info')
    config.add_route('confirm', '/confirm')
    config.add_route('confirm_invitation', '/confirm_invitation')

    config.add_route('ping', '/check_token')
    config.add_route('api_v1_ping', '/api/v1/ping')
    config.add_route('check_auth', '/auth')
    config.add_route('api_v1_tokens', '/api/v1/tokens')
    config.add_route('tokens', '/tokens')
    config.add_route('api_v1_sessions', '/api/v1/sessions')
    config.add_route('sessions', '/sessions')
    config.add_route('api_v1_machine_monitoring',
                     '/api/v1/clouds/{cloud}/machines/{machine}/monitoring')
    config.add_route('machine_monitoring',
                     '/clouds/{cloud}/machines/{machine}/monitoring')
    config.add_route('api_v1_stats',
                     '/api/v1/clouds/{cloud}/machines/{machine}/stats')
    config.add_route('stats', '/clouds/{cloud}/machines/{machine}/stats')
    config.add_route('api_v1_metrics',
                     '/api/v1/clouds/{cloud}/machines/{machine}/metrics')
    config.add_route('metrics', '/clouds/{cloud}/machines/{machine}/metrics')
    config.add_route('api_v1_metric', '/api/v1/metrics/{metric}')
    config.add_route('metric', '/metrics/{metric}')

    # only monitor sends here autodiscovered new metrics
    config.add_route('new_metrics', '/new_metrics')
    config.add_route('api_v1_monitoring', '/api/v1/monitoring')
    config.add_route('monitoring', '/monitoring')
    config.add_route('api_v1_deploy_plugin',
                     '/api/v1/clouds/{cloud}/machines/{machine}/plugins/{plugin}')
    config.add_route('deploy_plugin',
                     '/clouds/{cloud}/machines/{machine}/plugins/{plugin}')

    config.add_route('api_v1_machines', '/api/v1/clouds/{cloud}/machines')
    config.add_route('api_v1_image', '/api/v1/clouds/{cloud}/images/{image}')
    config.add_route('api_v1_machine_rdp', '/api/v1/clouds/{cloud}/machines/{machine}/rdp')
    config.add_route('machine_rdp', '/clouds/{cloud}/machines/{machine}/rdp')

    config.add_route('api_v1_rules', '/api/v1/rules')
    config.add_route('rules', '/rules')
    config.add_route('api_v1_rule', '/api/v1/rules/{rule}')
    config.add_route('rule', '/rules/{rule}')
    config.add_route('rule_triggered', '/rule_triggered')

    config.add_route('api_v1_logs', '/api/v1/logs')
    config.add_route('logs', '/logs')

    config.add_route('api_v1_orgs', '/api/v1/orgs')
    config.add_route('api_v1_org', '/api/v1/org')
    config.add_route('api_v1_org_info', '/api/v1/org/{org_id}')
    config.add_route('api_v1_org_billing', '/api/v1/org/{org_id}/billing')

    config.add_route('api_v1_teams', '/api/v1/org/{org_id}/teams')
    config.add_route('api_v1_team', '/api/v1/org/{org_id}/teams/{team_id}')

    config.add_route('api_v1_members', '/api/v1/org/{org_name}/members')
    config.add_route('api_v1_member', '/api/v1/org/{org_name}/members/{user_id}')

    config.add_route('api_v1_team_members', '/api/v1/org/{org_id}/teams/{team_id}/members')

    config.add_route('api_v1_team_member',
                     '/api/v1/org/{org_id}/teams/{team_id}/members/{user_id}')

    config.add_route('api_v1_team_policy', '/api/v1/org/{org_id}/teams/{team_id}/policy')

    config.add_route('api_v1_policy_rules',
                     '/api/v1/org/{org_id}/teams/{team_id}/policy/rules')

    config.add_route('api_v1_policy_rule',
                     '/api/v1/org/{org_id}/teams/{team_id}/policy/rules/{index_id}')

    #orchestration endpoints
    config.add_route('api_v1_templates', '/api/v1/templates')
    config.add_route('api_v1_template', '/api/v1/templates/{template_id}')
    config.add_route('api_v1_stacks', '/api/v1/stacks')
    config.add_route('api_v1_stack', '/api/v1/stacks/{stack_id}')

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
    config.add_route('user_invitations', '/user_invitations')
    config.add_route('set_password', '/set_password')
    config.add_route('forgot_password', '/forgot')
    config.add_route('reset_password', '/reset_password')
    config.add_route('delete_account', '/delete_account/{email}')
    config.add_route('su', '/su')
    config.add_route('stripe', '/stripe')

    config.add_route('api_v1_scripts', '/api/v1/scripts')
    config.add_route('api_v1_script', '/api/v1/scripts/{script_id}')
    config.add_route('api_v1_job', '/api/v1/jobs/{job_id}')

    config.add_route('api_v1_cronjobs', '/api/v1/cronjobs')
    config.add_route('api_v1_cronjob', '/api/v1/cronjobs/{cronjob_id}')
    config.add_route('api_v1_tags', '/api/v1/tags')
    config.add_route('tag', '/tags/{tag_key}')

    config.add_route('script_tags', '/scripts/{script_id}/tags')
    config.add_route('template_tags', '/templates/{template_id}/tags')
    config.add_route('image_tags', '/clouds/{cloud_id}/images/{image:.*}/tags')
    config.add_route('location_tags',
                     '/clouds/{cloud_id}/locations/{location_id}/tags')
    config.add_route('network_tags',
                     '/clouds/{cloud_id}/networks/{network_id}/tags')
    config.add_route('keypair_tags', '/keys/{key_id}/tags')
    config.add_route('stack_tags', '/stacks/{stack_id}/tags')
    config.add_route('cloud_tags', '/clouds/{cloud_id}/tags')
    config.add_route('api_v1_machine_tags',
                     '/api/v1/clouds/{cloud_id}/machines/{machine_id}/tags')

    config.add_route('script_tag', '/scripts/{script_id}/tag')
    config.add_route('template_tag', '/templates/{template_id}/tag/{tag_key}')
    config.add_route('image_tag',
                     '/clouds/{cloud_id}/images/{image:.*}/tag/{tag_key}')
    config.add_route('location_tag',
                     '/clouds/{cloud}/locations/{location_id}/tag/{tag_key}')
    config.add_route('network_tag',
                     '/clouds/{cloud}/networks/{network_id}/tag/{tag_key}')
    config.add_route('keypair_tag', '/keys/{key_id}/tag')
    config.add_route('stack_tag', '/stacks/{stack_id}/tag/{tag_key}')
    config.add_route('cloud_tag', '/clouds/{cloud_id}/tag')
    config.add_route(
        'api_v1_machine_tag',
        '/api/v2/clouds/{cloud_id}/machines/{machine_id}/tags/{tag_key}'
    )

    config.add_route('machine_tag',
                     '/clouds/{cloud_id}/machines/{machine_id}/tag')

    config.add_route('api_v1_tunnels', '/api/v1/tunnels')
    config.add_route('api_v1_tunnel', '/api/v1/tunnels/{tunnel_id}')
    config.add_route('api_v1_tunnel_script', '/api/v1/tunnels/{tunnel_id}/script')
    config.add_route('api_v1_tunnel_command', '/api/v1/tunnels/{tunnel_id}/command')
    config.add_route('api_v1_fetch', '/api/v1/fetch')

    config.add_route('social.auth.login', '/social_auth/login/{backend}')
    config.add_route('social.auth.complete', '/social_auth/complete/{backend}')

    # FIXME this should not be necessary
    from mist.core.config import SOCIAL_AUTH_SETTINGS
    from mist.core.config import SOCIAL_AUTH_KEYS
    config.registry.settings.update(SOCIAL_AUTH_KEYS)
    config.registry.settings.update(SOCIAL_AUTH_SETTINGS)
    # /FIXME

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

    # mist middleware bridges the core and io apps
    app = MistMiddleware(app_core, app_io)

    app = mist.core.auth.middleware.CsrfMiddleware(app)

    app = mist.core.auth.middleware.AuthMiddleware(app)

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
