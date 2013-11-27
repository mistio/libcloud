import os
import logging
import json
import requests

from time import time, strftime

from hashlib import sha256

#from gevent import wsgi

from pyramid.config import Configurator
from pyramid.request import Request
from pyramid.response import Response
from pyramid.renderers import JSONP

from libcloud.compute.types import Provider

from pyramid_mailer.mailer import Mailer

from pymongo import MongoClient

from beaker.middleware import SessionMiddleware

from mist.io import main as iomain
from mist.core.cache import CacheMiddleware
from mist.core.carbonclient import bulkupdate
from mist.core.helpers import encrypt
from mist.core.scripts.user_actions_shell import main as uas_main
from mist.core.views import user_current_plan

log = logging.getLogger('mist.core')


def main(global_config, **settings):
    """Returns the mist.io WSGI application wrapper by the MistMiddleware.
    """
    # TODO: uncomment these in certs don't validate
    # Libcloud checks only the first available cert. Check out
    # libcloud/httplib_ssl.py line 71, so the following has still problems.
    # When tested only with the Ubuntu certs under MacOSX, with
    # libcloud.security.CA_CERTS_PATH.append("cacert.pem")
    # no effect. However in Mountain Lion works
    #import libcloud.security
    #libcloud.security.VERIFY_SSL_CERT = False

    # Patch beaker to work with memcached
    # https://bitbucket.org/bbangert/beaker/issue/79/attributeerror-when-accessing-a-memcached
    MemcachedNamespaceManager.__init__ = MemcachedNamespaceManager.__init__
    #    MemcachedNamespaceManager.__init__ = __beaker_memcached_patch
    #log.info("monkey patched beaker's memcached module")
    log.info("no need to monkey patch beaker's memcached any more")

    # Import settings from settings.py
    user_config = {}
    execfile(global_config['here'] + '/settings.py',
            {'Provider': Provider},
            user_config)

    # Set settings using sensible defaults where applicable
    settings['api_cache'] = user_config.get('API_CACHE', True)
    settings['mongo_uri'] = user_config.get('MONGO_URI', '')
    settings['core_uri'] = user_config.get('CORE_URI', '')
    settings['js_build'] = user_config.get('JS_BUILD', False)
    settings['js_log_level'] = user_config.get('JS_LOG_LEVEL', 3)
    settings['memcached_host'] = user_config.get('MEMCACHED_HOST', ['127.0.0.1:11211'])
    settings['no_cache_urls'] = user_config.get('NO_CACHE_URLS', ['/'])
    session_opts = user_config['SESSION_OPTS']
    settings['jobqueue_limit'] = user_config.get('JOBQUEUE_LIMIT', 20)
    settings['secret'] = user_config.get('SECRET', 'alatopipero')
    settings['default_poll_interval'] = user_config['DEFAULT_POLL_INTERVAL']
    settings['notification_level'] = user_config.get('NOTIFICATION_LEVEL', 0)
    settings['email_from'] = user_config['EMAIL_FROM']
    settings['confirmation_email_subject'] = user_config['CONFIRMATION_EMAIL_SUBJECT']
    settings['confirmation_email_body'] = user_config['CONFIRMATION_EMAIL_BODY']
    settings['promo_confirmation_email_body'] = user_config['PROMO_CONFIRMATION_EMAIL_BODY']
    settings['invitation_email_subject'] = user_config['INVITATION_EMAIL_SUBJECT']
    settings['invitation_email_body'] = user_config['INVITATION_EMAIL_BODY']
    settings['reset_password_email_subject'] = user_config['RESET_PASSWORD_EMAIL_SUBJECT']
    settings['reset_password_email_body'] = user_config['RESET_PASSWORD_EMAIL_BODY']
    settings['reset_password_expiration_time'] = user_config['RESET_PASSWORD_EXPIRATION_TIME']
    mailer_settings = user_config['MAILER_SETTINGS']
    settings['banned_email_providers'] = user_config['BANNED_EMAIL_PROVIDERS']
    settings['invite_only'] = user_config['INVITE_ONLY']
    settings['log_exceptions'] = user_config.get('LOG_EXCEPTIONS', False)
    settings['stripe_secret_api_key'] = user_config['STRIPE_SECRET_APIKEY']
    settings['stripe_public_api_key'] = user_config['STRIPE_PUBLIC_APIKEY']
    settings['google_analytics_id'] = user_config['GOOGLE_ANALYTICS_ID']
    settings['privacy_policy'] = user_config['PRIVACY_POLICY']
    settings['tos'] = user_config['TOS']

    config = Configurator(settings=settings)

    # setup mailer
    #config.include('pyramid_mailer')
    config.registry['mailer'] = Mailer.from_settings(mailer_settings)

    # enable jsonp renderer
    config.add_renderer('jsonp', JSONP(param_name='callback'))

    # core app routes
    config.add_static_view('core', 'static', cache_max_age=3600)
    config.add_route('home', '/')
    config.add_route('about', '/about')
    config.add_route('pricing', '/pricing')
    config.add_route('plans', '/plans')
    config.add_route('login', '/login')
    config.add_route('login_service', 'login/{service}')
    config.add_route('logout', '/logout')
    config.add_route('register', '/register')
    config.add_route('confirm', '/confirm')
    config.add_route('backends', '/backends')
    config.add_route('backend_action', '/backends/{backend}')
    config.add_route('images', '/backends/{backend}/images')
    config.add_route('machines', '/backends/{backend}/machines')
    config.add_route('machine', '/backends/{backend}/machines/{machine}')
    config.add_route('alerts', '/backends/{backend}/machines/{machine}/alerts')
    config.add_route('alert_settings', '/backends/{backend}/machines/{machine}/alerts/settings')
    config.add_route('loadavg', '/backends/{backend}/machines/{machine}/loadavg.png')
    config.add_route('update_monitoring', '/backends/{backend}/machines/{machine}/monitoring')
    config.add_route('stats', '/backends/{backend}/machines/{machine}/stats')
    config.add_route('monitoring', '/monitoring')
    config.add_route('machine_metadata',
                     '/backends/{backend}/machines/{machine}/metadata')

    config.add_route('keys', '/keys')
    config.add_route('key_action', '/keys/{key}')
    config.add_route('key_generate', '/key_generate')
    config.add_route('key_association', '/backends/{backend}/machines/{machine}/keys/{key}')

    config.add_route('rules', '/rules')
    config.add_route('rule', '/rules/{rule}')
    
    config.add_route('manage', '/manage')
    config.add_route('account', '/account')
    config.add_route('feedback', '/feedback')
    config.add_route('purchase', '/purchase')
    config.add_route('card', '/card')
    config.add_route('promo_codes', '/promo_codes')
    config.add_route('promo_code', '/promo_codes/{promo_code}')
    config.add_route('users', '/users')
    config.add_route('metrics', '/metrics')
    config.add_route('user_actions', '/users/{user}')
    config.add_route('invitation', '/invitation')
    config.add_route('set_password', '/set_password')
    config.add_route('forgot_password', '/forgot')
    config.add_route('reset_password', '/reset_password')
    config.add_route('check_auth', '/auth')
    config.add_route('image', '/backends/{backend}/images/{image}')
    config.add_route('memcache', '/memcache/{key}')
    config.add_route('su', '/su')
    config.add_route('stripe', '/stripe')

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
    app = SessionMiddleware(app_mist, session_opts)

    return app


def dbinit():
    """Load fixtures in mongodb"""

    # Get fixtures from settings.py
    try:
        user_config = {}
        execfile(os.getcwd() + '/settings.py',
                {'Provider': Provider},
                user_config)
    except:
        log.error('Local settings.py not available.')
        raise IOError

    backends = user_config['BACKENDS']
    keypairs = user_config['KEYPAIRS']
    uri = user_config['MONITOR_URI']

    # Write fixtures
    mongo_uri = user_config['MONGO_URI']
    conn = MongoClient(mongo_uri)
    if not conn:
        print "Can't connect to mongodb"

    username = raw_input("email: ")
    password = sha256(raw_input("password: ")).hexdigest()
    users = conn.mist.users
    users.remove({'email' : username})

    user = {'email'     : username,
            'password'  : password,
            'status'    : 'confirmed',
            'backends'  : backends,
            'keypairs'  : keypairs,
            'role'      : 'Admin'}

    if users.save(user, safe=True):
        print "OK"

    monitors = conn.mist.monitors
    monitors.remove({'uri' : uri})
    monitor = {'uri': uri, 'status': 'invalid', 'users': 0 }
    # Mist.monitor must be up and running for this to work
    resp = requests.get(uri + "/machines")
    if resp.status_code == 200:
        monitor['status'] = 'active'
        monitor['users'] = len(resp.json())

    if monitors.save(monitor, safe=True):
        print "Added " + uri + " as a monitoring server"


def dbchange():
    """Change password in mongodb"""

    # Get fixtures from settings.py
    try:
        user_config = {}
        execfile(os.getcwd() + '/settings.py',
                {'Provider': Provider},
                user_config)
    except:
        log.error('Local settings.py not available.')
        raise IOError

    mongo_uri = user_config['MONGO_URI']
    conn = MongoClient(mongo_uri)
    if not conn:
        print "Can't connect to mongodb"

    username = raw_input("Username: ")
    password = sha256(raw_input("New Password: ")).hexdigest()
    users = conn.mist.users

    userrow = users.find({'email': username})

    if userrow.count() == 0:
       print "User not found: %s" %(username)
       return

    user = userrow[0]

    user['password'] = password

    if users.save(user, safe=True):
        print "OK"


def update_customer_data():
    """Update date in customer.io"""
    #import csv

    #csvfile = open('users.csv', 'wb')
    #csvwriter = csv.writer(csvfile, delimiter=',')
    try:
        user_config = {}
        execfile(os.getcwd() + '/settings.py',
                {'Provider': Provider},
                user_config)
    except:
        log.error('Local settings.py not available.')
        raise IOError

    # Write fixtures
    mongo_uri = user_config['MONGO_URI']
    conn = MongoClient(mongo_uri)
    if not conn:
        print "Can't connect to mongodb"
    db = conn['mist']
    users = db.users
    logging = db.logging
    
    site_id = user_config['CUSTOMERIO_SITEID']
    api_key = user_config['CUSTOMERIO_APIKEY']
    secret = user_config['SECRET']
    timestamp = int(time())
    
    from customerio import CustomerIO
    cio = CustomerIO(site_id, api_key)
    #csvwriter.writerow(['email', 'first_name', 'last_name', 'status', 'last_login', 'activation_date', 'backends', 'keypairs', 'feedback', 'number_of_servers', 'country', 'number_of_people', 'machine_count', 'monitored_machines', 'token', 'has_trial']) 
    for user in users.find():
        if not user.get('email'):
            continue
        monitored_machines = 0
        if user.get('backends'):
            for b in user['backends']:
                for m in user['backends'][b].get('machines',{}):
                    if user['backends'][b]['machines'][m].get('hasMonitoring'):
                        monitored_machines+=1
        
        total_rules = 0
        user_rules = user.get('rules')
        if user_rules:
            total_rules = len(user_rules)
        total_keypairs = 0
        user_keypairs = user.get('keypairs')
        if user_keypairs:
            total_keypairs = len(user_keypairs)
                
        plan_trial = False
        plan_title = ''
        plan_expiration = 0
        if user.get('plans'):
            plan = user['plans'][-1]
            plan_expiration = float(plan.get('expiration', 0))
            plan_title = str(plan.get('title', ''))
            plan_trial = bool(plan.get('isTrial', False))

        feedback = user.get('feedback', {})
        cio.identify(id = user['email'], 
                     email = user['email'], 
                     first_name = user.get('first_name', None),
                     last_name = user.get('last_name', None),
                     status = user.get('status', None),
                     last_login = user.get('last_login', None),
                     #registation_date = user.get('registration_date', None),
                     created_at = user.get('activation_date', None),
                     invitation_date = user.get('invitation_date', None),
                     invitation_accepted = user.get('invitation_accepted', None),
                     backends = len(user.get('backends', {})),
                     keypairs = len(user.get('keypairs', {})),
                     feedback = feedback.get('submitted', False),
                     number_of_servers = feedback.get('number_of_servers', 0),
                     country = feedback.get('country', 'N/A'),
                     number_of_people = feedback.get('number_of_people', 0),
                     machines = user.get('total_machine_count', 0),
                     monitored_machines = monitored_machines,
                     token = "%s" % encrypt("%s:%s:%s" % (user['_id'], user['email'], timestamp), secret),
                     plan_title = plan_title,
                     plan_trial = plan_trial,
                     plan_expiration = plan_expiration,
                     total_keypairs = total_keypairs,
                     total_rules = total_rules,
                     )
        #csvwriter.writerow([user['email'], user.get('first_name', None), user.get('last_name', None), user.get('status', None), user.get('last_login', None), user.get('activation_date', None), len(user.get('backends', {})), len(user.get('keypairs', {})), user.get('feedback', {}).get('submitted', False), user.get('number_of_servers', 0), user.get('country', 'N/A'), user.get('number_of_people', 0), user.get('total_machine_count', 0), monitored_machines, encrypt("%s:%s:%s" % (user['_id'], user['email'], timestamp), secret), hasTrial])    


def update_metrics():
    """Update metrics in mongo and graphite"""
    try:
        user_config = {}
        execfile(os.getcwd() + '/settings.py',
                {'Provider': Provider},
                user_config)
    except:
        log.error('Local settings.py not available.')
        raise IOError

    # Write fixtures
    mongo_uri = user_config['MONGO_URI']
    conn = MongoClient(mongo_uri)
    if not conn:
        print "Can't connect to mongodb"
    db = conn['mist']
    users = db.users
    logging = db.logging
    
    all_user_count = users.count()

    confirmed_users = users.find({'status': 'confirmed'})
    
    logins = db.logging.find({'action': 'login'})
    logouts = db.logging.find({'action': 'logout'})
    
    machines_created = db.logging.find({'action': 'create'})
    machines_destroyed = db.logging.find({'action': 'destroy'})
    
    backends_added = machines_created = db.logging.find({'action': 'addBackend'})
    backends_deleted = machines_created = db.logging.find({'action': 'delBackend'})
    
    active_users = 0 # users that logged in last week
    seconds_in_week = 60*60*24*7
    
    backends = 0
    machines = 0
    monitored_machines = 0
    total_rules = 0
    total_keypairs = 0
    
    for user in confirmed_users:
        if time() - seconds_in_week < user.get('last_login', 0):
            active_users+=1
        backends += len(user['backends'])
        machines += user.get('total_machine_count', 0)

        rules = user.get('rules')
        if rules:
            total_rules += len(rules)
        
        keypairs = user.get('keypairs')
        if keypairs:
            total_keypairs += len(keypairs)

        for b in user['backends']:
            for m in user['backends'][b].get('machines',{}):                
                if user['backends'][b]['machines'][m].get('hasMonitoring'):
                    monitored_machines+=1

    startup_exp = "not is_admin and has_plan and not has_curr_plan_trial and has_curr_plan_startup and (not curr_plan_has_expiration or not curr_plan_expired)"
    basic_exp = "not is_admin and has_plan and not has_curr_plan_trial and has_curr_plan_basic and (not curr_plan_has_expiration or not curr_plan_expired)"
    enterprise_exp = "not is_admin and has_plan and not has_curr_plan_trial and has_curr_plan_enterprise and (not curr_plan_has_expiration or not curr_plan_expired)"
    promo_exp = "not is_admin and has_plan and not has_curr_plan_trial and has_curr_plan_promo and (not curr_plan_has_expiration or not curr_plan_expired)"
    trial_exp = "not is_admin and has_plan and has_curr_plan_trial and (not curr_plan_has_expiration or not curr_plan_expired)"

    metric = { 'users': users.count(),
               'confirmed_users': confirmed_users.count(),
               'active_users': active_users,
               'backends': backends,
               'backends_added': backends_added.count(),
               'backends_deleted': backends_deleted.count(),
               'machines': machines,
               'monitored_machines': monitored_machines,
               'machines_created': machines_created.count(),
               'machines_destroyed': machines_destroyed.count(),
               'logins': logins.count(),
               'logouts': logouts.count(),
               'startup_users': len(uas_main(mongo_uri, startup_exp)),
               'basic_users': len(uas_main(mongo_uri, basic_exp)),
               'enterprise_users': len(uas_main(mongo_uri, enterprise_exp)),
               'promo_users': len(uas_main(mongo_uri, promo_exp)),
               'trial_users': len(uas_main(mongo_uri, trial_exp)),
               'total_keypairs': total_keypairs,
               'total_rules': total_rules,
               }
    
    print metric
    # send to graphite
    bulkupdate(carbonserver = 'monitoring.mist.io', carbonport = 2003, group = 'metrics', data = metric)
    bulkupdate(carbonserver = 'monitoring-2.mist.io', carbonport = 2003, group = 'metrics', data = metric)

    metric['time'] = time()
    # save to mongo
    db.metrics.save(metric)


class MistMiddleware(object):
    """Mist middleware that selects where to route requests"""
    def __init__(self, app_core, app_io):
        #mist.core app
        self.app_core = app_core
        #mist.io app
        self.app_io = app_io
        self.log_exceptions = app_core.registry.settings.get('log_exceptions', False)

    def __call__(self, environ, start_response):
        req = Request(environ)
        session = environ['beaker.session']

        # Check to see if a value is in the session
        logged_in = 'email' in session

        target = self.app_core
        # check if logged in and request in mist.io valid paths
        if logged_in and self.app_io.routes_mapper(req)['match'] is not None:
            if self.app_core.routes_mapper(req)['match'] is None:
                target = self.app_io
                
        if self.log_exceptions:
            try:
                return target(environ, start_response)
            except:
                import traceback
                d = 'var/log/exceptions'
                if not os.path.exists(d):
                    os.makedirs(d)
                f = open('%s/%s' % (d, int(time())), 'w+')
                msg = "%s %s %s %s %s %s \n%s %s\n------------\n" % \
                      (strftime("%Y-%m-%d %H:%M %Z"), 
                       environ['REMOTE_ADDR'], 
                       environ.get('HTTP_X_REAL_IP', '' ),
                       environ['REQUEST_METHOD'], 
                       environ['PATH_INFO'], environ['QUERY_STRING'], 
                       session.get('email', 'nobody'),
                       environ['HTTP_USER_AGENT'])
                f.write(msg)
                traceback.print_exc(file=f)
                f.close()
                raise
        else:
            log.warn('exception logging is off')
            return target(environ, start_response)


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
