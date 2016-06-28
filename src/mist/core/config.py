"""Parses user defined settings from settings.py in top level dir."""

import os
import socket
import struct
import logging
import urlparse
import etcd
import ast

# import constants from io
from mist.io.config import EC2_IMAGES
from mist.io.config import EC2_PROVIDERS
from mist.io.config import EC2_SECURITYGROUP
from mist.io.config import LINODE_DATACENTERS
from mist.io.config import STATES
from mist.io.config import SUPPORTED_PROVIDERS, SUPPORTED_PROVIDERS_V_2
from mist.io.config import DOCKER_IMAGES
from mist.io.config import GCE_IMAGES


# Parse user defined settings from settings.py in the top level project dir
log = logging.getLogger(__name__)

# If SETTINGS_FILE ebv variable exists, it will point to a mounted
# file that hosts the configuration option of our Kubernetes
# configMap.
settings_file = os.getenv('SETTINGS_FILE') or 'settings.py'

settings = {}
try:
    execfile(settings_file, settings)
except IOError:
    log.warning("No %s file found." % settings_file)
except Exception as exc:
    log.error("Error parsing settings py: %r", exc)

ETCD_BACKEND = os.getenv('ETCD_BACKEND') or settings.get('ETCD_BACKEND')
ETCD_PORT = os.getenv('ETCD_PORT') or settings.get('ETCD_PORT')


def get_default_gateway_ip():
    with open("/proc/net/route") as fh:
        for line in fh:
            fields = line.strip().split()
            if fields[1] != '00000000' or not int(fields[3], 16) & 2:
                continue

            return socket.inet_ntoa(struct.pack("<L", int(fields[2], 16)))


def etcd_get(client, key, default_value, type='string'):
    try:
        key = client.read('/mist/settings/%s' % key).value
        if type is 'string':
            key = str(key)
        elif type is 'integer':
            key = int(key)
        elif type is 'boolean':
            key = ast.literal_eval(key)
        elif type is 'list':
            key = [key]
    except etcd.EtcdKeyNotFound:
        key = default_value

    return key

if ETCD_BACKEND:
    if ETCD_BACKEND in ["gce", "gke", "GKE", "GCE"]:
        ETCD_URI = "etcd"
    elif ETCD_BACKEND in ["local", "LOCAL", "localhost", "LOCALHOST", "127.0.0.1"]:
        ETCD_URI = get_default_gateway_ip()
    else:
        ETCD_URI = ETCD_BACKEND

    if ETCD_PORT:
        ETCD_PORT=int(ETCD_PORT)
    else:
        ETCD_PORT=2379

    try:
        client = etcd.Client(ETCD_URI, port=ETCD_PORT)
        machines = client.machines
        ETCD_EXISTS = True
    except:
        ETCD_EXISTS = False
        pass
else:
    ETCD_EXISTS = False

if ETCD_EXISTS:
    log.warning("Using etcd backend for settings")
    CORE_URI = etcd_get(client, 'CORE_URI', "http://localhost:8000")
    AMQP_URI = etcd_get(client, 'AMQP_URI', "http://localhost:8000")
    BROKER_URL = etcd_get(client, 'BROKER_URL', "amqp://guest:guest@127.0.0.1/")
    SSL_VERIFY = etcd_get(client, 'SSL_VERIFY', True, type='boolean')
    MONGO_URI = etcd_get(client, 'MONGO_URI', "localhost:27017")
    MONITOR_URI = etcd_get(client, 'MONITOR_URI', "http://monitor.mist.io:6545")
    COLLECTD_HOST = etcd_get(client, 'COLLECTD_HOST', urlparse.urlparse(MONITOR_URI).hostname)
    COLLECTD_PORT = etcd_get(client, 'COLLECTD_PORT', "25826")
    MEMCACHED_HOST = etcd_get(client, 'MEMCACHED_HOST', ["127.0.0.1:11211"], type='list')
    CSS_BUILD = etcd_get(client, 'CSS_BUILD', False, type='boolean')
    JS_BUILD = etcd_get(client, 'JS_BUILD', False, type='boolean')
    NO_VERIFY_HOSTS = etcd_get(client, 'NO_VERIFY_HOSTS', [], type='list')
    SSO_TEST_EMAIL = etcd_get(client, 'SSO_TEST_EMAIL', '', type='string')
    SSO_TEST_PASSWORD = etcd_get(client, 'SSO_TEST_PASSWORD', '', type='string')
    mail_host = etcd_get(client, 'MAIL_HOST', 'localhost', type='string')
    mail_tls = etcd_get(client, 'MAIL_TLS', True, type='boolean')
    mail_starttls = etcd_get(client, 'MAIL_START_TLS', True, type='boolean')
    mail_port = etcd_get(client, 'MAIL_PORT', '465', type='string')
    mail_username = etcd_get(client, 'MAIL_USERNAME', '', type='string')
    mail_password = etcd_get(client, 'MAIL_PASSWORD', '', type='string')
    MAILER_SETTINGS = {
        'mail.host': mail_host,
        'mail.port': mail_port,
        'mail.tls': mail_tls,
        'mail.starttls': mail_starttls,
        'mail.username': mail_username,
        'mail.password': mail_password
    }
    SOCIAL_AUTH_GOOGLE_OAUTH2_KEY = etcd_get(client, 'SOCIAL_AUTH_GOOGLE_OAUTH2_KEY', '', type='string')
    SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET = etcd_get(client, 'SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET', '', type='string')
    SOCIAL_AUTH_GITHUB_KEY = etcd_get(client, 'SOCIAL_AUTH_GITHUB_KEY', '', type='string')
    SOCIAL_AUTH_GITHUB_SECRET = etcd_get(client, 'SOCIAL_AUTH_GITHUB_SECRET', '', type='string')
    SOCIAL_AUTH_INTRALOT_OAUTH2_KEY = etcd_get(client, 'SOCIAL_AUTH_INTRALOT_OAUTH2_KEY', type='string')
    SOCIAL_AUTH_INTRALOT_OAUTH2_SECRET = etcd_get(client, 'SOCIAL_AUTH_INTRALOT_OAUTH2_SECRET', type='string')
    SOCIAL_AUTH_KEYS = {
        'SOCIAL_AUTH_GOOGLE_OAUTH2_KEY': SOCIAL_AUTH_GOOGLE_OAUTH2_KEY,
        'SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET': SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET,
        'SOCIAL_AUTH_GITHUB_KEY': SOCIAL_AUTH_GITHUB_KEY,
        'SOCIAL_AUTH_GITHUB_SECRET': SOCIAL_AUTH_GITHUB_SECRET,
        'SOCIAL_AUTH_INTRALOT_OAUTH2_KEY': SOCIAL_AUTH_INTRALOT_OAUTH2_KEY,
        'SOCIAL_AUTH_INTRALOT_OAUTH2_SECRET': SOCIAL_AUTH_INTRALOT_OAUTH2_SECRET
    }
    CUSTOMERIO_SITEID = etcd_get(client, 'CUSTOMERIO_SITEID', '', type='string')
    CUSTOMERIO_APIKEY = etcd_get(client, 'CUSTOMERIO_APIKEY', '', type='string')
    STRIPE_SECRET_APIKEY = etcd_get(client, 'STRIPE_SECRET_APIKEY', '', type='string')
    STRIPE_PUBLIC_APIKEY = etcd_get(client, 'STRIPE_PUBLIC_APIKEY', '', type='string')
    MIXPANEL_TOKEN = etcd_get(client, 'MIXPANEL_TOKEN', '', type='string')
    ZOHO_TOKEN = etcd_get(client, 'ZOHO_TOKEN', '', type='string')
    GOOGLE_ANALYTICS_ID = etcd_get(client, 'GOOGLE_ANALYTICS_ID', '', type='string')
    USE_EXTERNAL_AUTHENTICATION = etcd_get(client, 'USE_EXTERNAL_AUTHENTICATION', 'Nope', type='string')
    INTRALOT_OAUTH2_SERVER_URL = etcd_get(client, 'INTRALOT_OAUTH2_SERVER_URL', 'http://localhost:9999/',
                                          type='string')
    INTRALOT_OAUTH2_AUTHORIZATION_URL = etcd_get(client, 'INTRALOT_OAUTH2_AUTHORIZATION_URL',
                                                 INTRALOT_OAUTH2_SERVER_URL + "uaa/oauth/authorize",
                                                 type='string')
    INTRALOT_OAUTH2_ACCESS_TOKEN_URL = etcd_get(client, 'INTRALOT_OAUTH2_ACCESS_TOKEN_URL',
                                                INTRALOT_OAUTH2_SERVER_URL + "uaa/oauth/token",
                                                type='string')
    INTRALOT_JWT_KEY_URL = etcd_get(client, 'INTRALOT_JWT_KEY_URL',
                                    INTRALOT_OAUTH2_SERVER_URL + "uaa/oauth/token_key",
                                    type='string')
    INTRALOT_OAUTH2_COMPLETE_PASSWORD = etcd_get(client, 'INTRALOT_OAUTH2_COMPLETE_PASSWORD', 'a',
                                                 type='string')
    INTRALOT_ORG_NAME = etcd_get(client, 'INTRALOT_ORG_NAME', 'intralot', type='string')
    INTRALOT_AUTOREMOVE_USER_FROM_TEAMS = etcd_get(client, 'INTRALOT_AUTOREMOVE_USER_FROM_TEAMS', True, type='boolean')
    INTRALOT_AUTOUPDATE_USERS_TEAMS = etcd_get(client, 'INTRALOT_AUTOREMOVE_USER_FROM_TEAMS', True, type='boolean')
    INTRALOT_OAUTH2_MAX_SESSION_DURATION = etcd_get(client, 'INTRALOT_OAUTH2_MAX_SESSION_DURATION', 14400,
                                                    type='integer')
    INTRALOT_OAUTH2_EXTRA_USER_DATA_API_CALL = etcd_get(client,
        'INTRALOT_OAUTH2_EXTRA_USER_DATA_API_CALL',
        INTRALOT_OAUTH2_SERVER_URL + 'api/user')
else:
    log.warning("Using legacy settings.py import")
    CORE_URI = settings.get("CORE_URI", os.environ.get("CORE_URI", 'http://localhost:8000'))
    AMQP_URI = settings.get("AMQP_URI", "localhost:5672")
    BROKER_URL = settings.get("BROKER_URL", "amqp://guest:guest@127.0.0.1/")
    # SSL_VERIFY mainly affects the io app. The only time (currently) that also
    # affects core is to pass the --no-check-certificate to the wget command
    # to deploy collectd (in io code but used from core)
    SSL_VERIFY = settings.get("SSL_VERIFY", True)
    MONGO_URI = settings.get("MONGO_URI", os.environ.get("MONGO_URI", "localhost:27017"))
    MONITOR_URI = settings.get("MONITOR_URI", os.environ.get("MONITOR_URI", ""))
    COLLECTD_HOST = settings.get("COLLECTD_HOST",
                        os.environ.get("COLLECTD_HOST",
                                    urlparse.urlparse(MONITOR_URI).hostname))
    COLLECTD_PORT = settings.get("COLLECTD_PORT", "25826")
    MEMCACHED_HOST = settings.get("MEMCACHED_HOST", ["127.0.0.1:11211"])
    CSS_BUILD = settings.get("CSS_BUILD", False)
    JS_BUILD = settings.get("JS_BUILD", False)
    NO_VERIFY_HOSTS = settings.get("NO_VERIFY_HOSTS", [])
    if os.environ.get("DOCKER_IP"):
        NO_VERIFY_HOSTS.append(os.environ.get("DOCKER_IP"))
    DOCKER_IP = settings.get("DOCKER_IP", os.environ.get("DOCKER_IP"))
    DOCKER_PORT = settings.get("DOCKER_PORT", os.environ.get("DOCKER_PORT"))
    DOCKER_TLS_KEY = settings.get("DOCKER_TLS_KEY", os.environ.get("DOCKER_TLS_KEY"))
    DOCKER_TLS_CERT = settings.get("DOCKER_TLS_CERT", os.environ.get("DOCKER_TLS_CERT"))
    DOCKER_TLS_CA = settings.get("DOCKER_TLS_CA", os.environ.get("DOCKER_TLS_CA"))
    SSH_KEY = settings.get("SSH_KEY", os.environ.get("SSH_KEY"))
    SSO_TEST_EMAIL = settings.get("SSO_TEST_EMAIL", "")
    SSO_TEST_PASSWORD = settings.get("SSO_TEST_PASSWORD", "")
    MAILER_SETTINGS = settings.get(
        "MAILER_SETTINGS",
        {
            'mail.host': 'localhost',
            'mail.port': '8025',
            'mail.starttls': True
        }
    )
    SOCIAL_AUTH_KEYS = {
        'SOCIAL_AUTH_GOOGLE_OAUTH2_KEY':
            settings.get('SOCIAL_AUTH_GOOGLE_OAUTH2_KEY'),
        'SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET':
            settings.get('SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET'),
        'SOCIAL_AUTH_GITHUB_KEY': settings.get('SOCIAL_AUTH_GITHUB_KEY'),
        'SOCIAL_AUTH_GITHUB_SECRET': settings.get('SOCIAL_AUTH_GITHUB_SECRET'),
        'SOCIAL_AUTH_INTRALOT_OAUTH2_KEY': settings.get('SOCIAL_AUTH_INTRALOT_OAUTH2_KEY'),
        'SOCIAL_AUTH_INTRALOT_OAUTH2_SECRET': settings.get('SOCIAL_AUTH_INTRALOT_OAUTH2_SECRET')
    }
    CUSTOMERIO_SITEID = settings.get("CUSTOMERIO_SITEID", "")
    CUSTOMERIO_APIKEY = settings.get("CUSTOMERIO_APIKEY", "")
    STRIPE_SECRET_APIKEY = settings.get("STRIPE_SECRET_APIKEY", "")
    STRIPE_PUBLIC_APIKEY = settings.get("STRIPE_PUBLIC_APIKEY", "")
    MIXPANEL_TOKEN = settings.get("MIXPANEL_TOKEN", "")
    ZOHO_TOKEN = settings.get("ZOHO_TOKEN", "")
    GOOGLE_ANALYTICS_ID = settings.get("GOOGLE_ANALYTICS_ID", "")
    USE_EXTERNAL_AUTHENTICATION = settings.get('USE_EXTERNAL_AUTHENTICATION',
                                               'Nope')
    INTRALOT_OAUTH2_SERVER_URL = settings.get('INTRALOT_OAUTH2_SERVER_URL',
                                              'http://localhost:9999/')
    INTRALOT_OAUTH2_AUTHORIZATION_URL = settings.get(
        'INTRALOT_OAUTH2_AUTHORIZATION_URL',
        INTRALOT_OAUTH2_SERVER_URL + "uaa/oauth/authorize")
    INTRALOT_OAUTH2_ACCESS_TOKEN_URL = settings.get(
        'INTRALOT_OAUTH2_ACCESS_TOKEN_URL',
        INTRALOT_OAUTH2_SERVER_URL + "uaa/oauth/token")
    INTRALOT_JWT_KEY_URL = settings.get(
        'INTRALOT_JWT_KEY_URL',
        INTRALOT_OAUTH2_SERVER_URL + "uaa/oauth/token_key")
    INTRALOT_OAUTH2_COMPLETE_PASSWORD = settings.get(
        'INTRALOT_OAUTH2_COMPLETE_PASSWORD', 'a')
    INTRALOT_ORG_NAME = settings.get('INTRALOT_ORG_NAME', "intralot")
    INTRALOT_AUTOREMOVE_USER_FROM_TEAMS = settings.get(
        'INTRALOT_AUTOREMOVE_USER_FROM_TEAMS', True)
    INTRALOT_AUTOUPDATE_USERS_TEAMS = settings.get(
        'INTRALOT_AUTOREMOVE_USER_FROM_TEAMS', True)
    INTRALOT_OAUTH2_MAX_SESSION_DURATION = settings.get(
        'INTRALOT_OAUTH2_MAX_SESSION_DURATION', 14400)
    INTRALOT_OAUTH2_EXTRA_USER_DATA_API_CALL = settings.get(
        'INTRALOT_OAUTH2_EXTRA_USER_DATA_API_CALL', INTRALOT_OAUTH2_SERVER_URL + 'api/user')

if NO_VERIFY_HOSTS:
    def _new_verify_hostname(self, hostname, cert,
                             no_verify_hosts=NO_VERIFY_HOSTS):
        if hostname in no_verify_hosts:
            return True
        return self._real_verify_hostname(hostname, cert)
    from libcloud import httplib_ssl
    httplib_ssl.LibcloudHTTPSConnection._real_verify_hostname = httplib_ssl.LibcloudHTTPSConnection._verify_hostname
    httplib_ssl.LibcloudHTTPSConnection._verify_hostname = _new_verify_hostname

# number of api tokens user can have
ACTIVE_APITOKEN_NUM = settings.get('ACTIVE_APITOKEN_NUM', 20)
ALLOW_CONNECT_LOCALHOST = settings.get('ALLOW_CONNECT_LOCALHOST', True)
ALLOW_CONNECT_PRIVATE = settings.get('ALLOW_CONNECT_PRIVATE', True)
SAVE_TAGS_ON_PROVIDER = settings.get('SAVE_TAGS_ON_PROVIDER', True)
ALLOW_LIBVIRT_LOCALHOST = settings.get('ALLOW_LIBVIRT_LOCALHOST', False)

EMAIL_FROM = settings.get("EMAIL_FROM", "mist.io <we@mist.io>")
EMAIL_ALERTS = settings.get("EMAIL_ALERTS", "alert@mist.io")
EMAIL_ALERTS_BCC = settings.get("EMAIL_ALERTS_BCC", "")

SECRET = settings.get("SECRET", "alatopipero")
SIGN_KEY = settings.get("SIGN_KEY")
if not SIGN_KEY:
    log.error("SIGN_KEY not configured!!!")

LOG_EXCEPTIONS = settings.get("LOG_EXCEPTIONS", True)
INVITE_ONLY = settings.get("INVITE_ONLY", False)
COMMAND_TIMEOUT = settings.get("COMMAND_TIMEOUT", 20)
JOBQUEUE_LIMIT = settings.get("JOBQUEUE_LIMIT", 200)
DEFAULT_POLL_INTERVAL = settings.get("DEFAULT_POLL_INTERVAL", 10000)
NOTIFICATION_LEVEL = settings.get("NOTIFICATION_LEVEL", 0)

NOTIFICATION_EMAIL = {
    'all': settings.get("NOTIFICATION_EMAIL", "team@mist.io"),
    'dev': settings.get("NOTIFICATION_EMAIL_DEV", "dev@mist.io"),
    'ops': settings.get("NOTIFICATION_EMAIL_OPS", "ops@mist.io"),
    'sales': settings.get("NOTIFICATION_EMAIL_SALES", "sales@mist.io"),
    'demo': settings.get("NOTIFICATION_EMAIL_DEMO", "demo@mist.io"),
    'support':  settings.get("NOTIFICATION_EMAIL_SUPPORT", "support@mist.io"),
    }

JS_LOG_LEVEL = settings.get("JS_LOG_LEVEL", 3)

settings_py = {}
try:
    execfile("settings.py", settings_py)
except IOError:
    log.warning("No settings.py file found.")
except Exception as exc:
    log.error("Error parsing settings py: %r", exc)

LAST_BUILD = settings_py.get("LAST_BUILD", '')
BUILD_TAG = settings_py.get("BUILD_TAG", '')

PY_LOG_LEVEL = settings.get("PY_LOG_LEVEL", logging.INFO)
PY_LOG_FORMAT = settings.get("PY_LOG_FORMAT", '%(asctime)s %(levelname)s %(threadName)s %(module)s - %(funcName)s: %(message)s')
PY_LOG_FORMAT_DATE = settings.get("PY_LOG_FORMAT_DATE", "%Y-%m-%d %H:%M:%S")

GITHUB_BOT_TOKEN = settings.get("GITHUB_BOT_TOKEN", "749486070c5790ebe5bc6de87d12ba8f292fc039")

CELERY_SETTINGS = {
    'BROKER_URL': BROKER_URL,
    'CELERY_TASK_SERIALIZER': 'json',
    'CELERYD_LOG_FORMAT': PY_LOG_FORMAT,
    'CELERYD_TASK_LOG_FORMAT': PY_LOG_FORMAT,
    'CELERYD_CONCURRENCY': 16,
    'CELERYD_MAX_TASKS_PER_CHILD': 32,

    'CELERY_MONGODB_SCHEDULER_DB': "mist2",
    'CELERY_MONGODB_SCHEDULER_COLLECTION': "schedules",
    'CELERY_MONGODB_SCHEDULER_URL': MONGO_URI,
    #'CELERY_RESULT_BACKEND': 'rpc://',
    'CELERY_ROUTES': {
        'mist.core.tasks.group_run_script': {'queue': 'scripts'},
        'mist.core.tasks.run_script': {'queue': 'scripts'},
        'mist.core.tasks.group_machines_actions': {'queue': 'scripts'}, # actions
        'mist.core.tasks.machine_action': {'queue': 'scripts'},
        'mist.io.tasks.ssh_command': {'queue': 'command'},
        'mist.io.tasks.ListMachines': {'queue': 'machines'},
        'mist.io.tasks.ProbeSSH': {'queue': 'probe'},
        'mist.io.tasks.Ping': {'queue': 'ping'},
    },
}
# SCRIPTS_CELERY_SETTINGS = CELERY_SETTINGS.copy()
# SCRIPTS_CELERY_SETTINGS.update({
#    'CELERYD_CONCURRENCY': 100,
# })
CELERY_SETTINGS.update(settings.get('CELERY_SETTINGS', {}))
# SCRIPTS_CELERY_SETTINGS.update(settings.get('SCRIPTS_CELERY_SETTINGS', {})

CLOUDS = settings.get("CLOUDS", {})
KEYPAIRS = settings.get("KEYPAIRS", {})
CLOUD_KEYS = settings.get(
    "CLOUD_KEYS",
    {
        'EC2': {
            'api_key': '',
            'api_secret': ''
        },
        'Rackspace': {
            'username': '',
            'api_key': ''
        }
    }
)

FAILED_LOGIN_RATE_LIMIT = settings.get(
    "FAILED_LOGIN_RATE_LIMIT",
    {
        'max_logins': 5,            # allow that many failed login attempts
        'max_logins_period': 60,    # in that many seconds
        'block_period': 60          # after that block for that many seconds
    }
)

##### mist.core constants #####

BUILTIN_METRICS = {
    'cpu.total.nonidle': {
        'name': 'CPU',
        'unit': '%',
        'max_value': 100,
        'min_value': 0,
    },
    'load.shortterm': {
        'name': 'Load',
        'unit': '',
        'max_value': 64,
        'min_value': 0,
    },
    'memory.nonfree_percent': {
        'name': 'RAM',
        'unit': '%',
        'max_value': 100,
        'min_value': 0,
    },
    'disk.total.disk_octets.read': {
        'name': 'Disks Read',
        'unit': 'B/s',
        'max_value': 750000000,  # 6Gbps (SATA3)
        'min_value': 0,
    },
    'disk.total.disk_octets.write': {
        'name': 'Disks Write',
        'unit': 'B/s',
        'max_value': 750000000,
        'min_value': 0,
    },
    'interface.total.if_octets.rx': {
        'name': 'Ifaces Rx',
        'unit': 'B/s',
        'max_value': 1250000000,  # 10Gbps (10G eth)
        'min_value': 0,
    },
    'interface.total.if_octets.tx': {
        'name': 'Ifaces Tx',
        'unit': 'B/s',
        'max_value': 1250000000,
        'min_value': 0,
    },
}

PLANS = [
    {
        'title': 'Lite',
        'description': 'No monitoring',
        'price': 0,
        'machine_limit': 0,
        'is_ibm_compatible': False,
        'visible': False,
    },
    {
        'title': 'Basic',
        'description': '',
        'price': 39,
        'machine_limit': 5,
        'is_ibm_compatible': True,
        'visible': False,
    },
    {
        'title': 'Startup',
        'description': '',
        'price': 149,
        'machine_limit': 20,
        'is_ibm_compatible': True,
        'visible': False,
    },
    {
        'title': 'Small',
        'description': '',
        'price': 150,
        'manage_limit': 50,
        'machine_limit': 20,
        'is_ibm_compatible': False,
        'visible': True,
    },
    {
        'title': 'Medium',
        'description': '',
        'price': 400,
        'manage_limit': 150,
        'machine_limit': 40,
        'is_ibm_compatible': False,
        'visible': True,
    },
    {
        'title': 'Large',
        'description': '',
        'price': 750,
        'manage_limit': 300,
        'machine_limit': 100,
        'is_ibm_compatible': False,
        'visible': True,
    },
    {
        'title': 'Enterprise',
        'description': 'Contact us',
        'price': None,
        'machine_limit': None,
        'is_ibm_compatible': False,
        'visible': True
    }
]

NO_CACHE_URLS = ['/', '/clouds', '/login', '/keys']

"""
================= IBM Subscription API Constants ================
"""

IBM_CONSUMER_KEY = settings.get('IBM_CONSUMER_KEY')
IBM_CONSUMER_SECRET = settings.get('IBM_CONSUMER_SECRET')
# This boolean can be set to False when testing the service to prevent
# verification of requests
VERIFY_IBM_REQUESTS = True
IBM_MARKETPLACE_URL = "https://marketplace.ibmcloud.com/account/apps"


"""
=================================================================
"""

SESSION_OPTS = {
    'session.type': 'ext:memcached',
    'session.url': MEMCACHED_HOST[0],
    'session.cookie_expires': True,
    'session.lock_dir': 'var/lock',
    'session.autosave': False,
}

if CORE_URI.startswith('https'):
    SESSION_OPTS['session.secure'] = True
    SESSION_OPTS['session.httponly'] = True

###############################################################
# SOCIAL AUTH LIBRARY SETTINGS
###############################################################

SOCIAL_AUTH_SETTINGS = {

    'SOCIAL_AUTH_PREFIX': 'social_auth',
    'SOCIAL_AUTH_STORAGE':
        'mist.core.auth.social.storage.MistSocialAuthStorage',
    'SOCIAL_AUTH_USER_MODEL': 'mist.core.model.User',
    'SOCIAL_AUTH_STRATEGY': 'mist.core.auth.social.strategy.MistStrategy',
    'SOCIAL_AUTH_USER_FIELDS': ['username', 'verified_emails', 'request',
                                'backend', 'first_name', 'last_name', 'company',
                                'g_plus_url', 'github_url'],
    # the LOGGEDIN_FUNCTION is only used when the user is trying to disconnect
    # to make sure that he is logged in. currently it is not used
    'SOCIAL_AUTH_LOGGEDIN_FUNCTION':
        'mist.core.auth.social.methods.login_required',
    'SOCIAL_AUTH_LOGIN_REDIRECT_URL': '/',
    'SOCIAL_AUTH_GITHUB_SCOPE': ['user'],

    'SOCIAL_AUTH_AUTHENTICATION_BACKENDS': [
        'social.backends.google.GoogleOAuth2',
        'social.backends.github.GithubOAuth2',
        'mist.core.auth.social.backends.intralot.IntralotOAuth2'
    ],
    'SOCIAL_AUTH_REVOKE_TOKENS_ON_DISCONNECT': True,

    'SOCIAL_AUTH_PIPELINE': (
        # Get the information we can about the user and return it in a simple
        # format to create the user instance later. On some cases the details
        # are already part of the auth response from the provider, but
        # sometimes this could hit a provider API.
        'social.pipeline.social_auth.social_details'

        # Get the social uid from whichever service we're authenticating
        # through. The uid is the unique identifier of the given user in the
        # provider.
        , 'social.pipeline.social_auth.social_uid'

        # Verifies that the current auth process is valid within the current
        # project, this is were emails and domains whitelists are applied (if
        # defined).
        # , 'social.pipeline.social_auth.auth_allowed'

        # checks if the provider is among the untrusted providers
        # and then hits an endpoint to check if the email has been
        # verified. untrusted are providers that do not enforce email
        # validation like Github.
        , 'mist.core.auth.social.methods.get_user_info'

        # Used instead of the standard auth_allowed function because it checks
        # if there is a user with the email given in the database. If there is
        # no such user then the process is stopped.
        , 'mist.core.auth.social.methods.auth_allowed'

        # Create a user account if we haven't found one yet.
        , 'social.pipeline.user.create_user'

        # Checks if the current social-account is already associated in the site
        , 'social.pipeline.social_auth.social_user'

        # Make up a username for this person, appends a random string at the
        # end if there's any collision. Inside here the user_exists method is
        # called
        , 'social.pipeline.user.get_username'

        # Send a validation email to the user to verify its email address.
        # Disabled by default.
        # , 'social.pipeline.mail.mail_validation'

        # Associates the current social details with another user account with
        # a similar email address. Disabled by default.
        # , 'social.pipeline.social_auth.associate_by_email'

        # Create the record that associated the social account with this user.
        , 'social.pipeline.social_auth.associate_user'

        # Populate the extra_data field in the social record with the values
        # specified by settings (and the default ones like access_token, etc).
        , 'social.pipeline.social_auth.load_extra_data'

        # Update the user record with any changed info from the auth service.
        # , 'social.pipeline.user.user_details'
        , 'mist.core.auth.social.methods.user_details'

        # Update the user's teams
        , 'mist.core.auth.social.methods.fix_user_groups'
    ),

    'SOCIAL_AUTH_DISCONNECT_PIPELINE': (
        # Verifies that the social association can be disconnected from the
        # current user (ensure that the user login mechanism is not compromised
        #  by this disconnection).
        'mist.core.auth.social.methods.allowed_to_disconnect'

        # Collects the social associations to disconnect.
        , 'social.pipeline.disconnect.get_entries'

        # Revoke any access_token when possible.
        , 'social.pipeline.disconnect.revoke_tokens'

        # Do whatever final actions are needed
        , 'mist.core.auth.social.methods.finalize_disconnect'

    )

}

###############################################################
# END OF SOCIAL AUTH LIBRARY CONSTANTS
###############################################################

ORG_TEAM_STATUS_CHANGE_EMAIL_SUBJECT = "Your status in an organization has" \
                                       " changed"

###############################################################
# NOTIFY USER THAT HE WAS ADDED TO ORG TEAM
###############################################################
ORG_NOTIFICATION_EMAIL_SUBJECT = "[mist.io] Subscribed to team"

USER_NOTIFY_ORG_TEAM_ADDITION = \
"""Hi

You have been added to the team "%s" of organization %s.

Best regards,
The mist.io team

--
%s
"""

###############################################################
# END OF NOTIFY USER THAT HE WAS ADDED TO ORG TEAM
###############################################################

###############################################################
# INVITE AN EXISTING USER TO ORGANIZATION
###############################################################
USER_CONFIRM_ORG_INVITATION_EMAIL_BODY = \
"""Hi

You have been invited by %s to join the %s organization
as a member of the %s.

To confirm your invitation, please click on the following link:

%s/confirm_invitation?invitoken=%s

Once you are done with the confirmation process,
you will be able to login to your Mist.io user account
as a member of the team%s.

Best regards,
The mist.io team

--
%s
"""

###############################################################
# END OF INVITE AN EXISTING USER TO ORGANIZATION
###############################################################

###############################################################
# INVITE USER TO JOIN MIST.IO AND ORGANIZATION
###############################################################
ORG_INVITATION_EMAIL_SUBJECT = "[mist.io] Confirm your invitation"

REGISTRATION_AND_ORG_INVITATION_EMAIL_BODY = \
"""Hi

You have been invited by %s to join the %s organization
as a member of the %s.

Before joining the team you must also activate your account in  mist.io and set
a password. To activate your account and join the team, please click on the
following link:

%s/confirm?key=%s&invitoken=%s

Once you are done with the registration process,
you will be able to login to your Mist.io user account
as a member of the team%s.

Best regards,
The mist.io team

--
%s
"""
###############################################################
# END INVITE USER TO JOIN MIST.IO AND ORGANIZATION
###############################################################

###############################################################
# NOTIFY REMOVED FROM TEAM
###############################################################
NOTIFY_REMOVED_FROM_TEAM = \
"""Hi

You have been removed from team %s of organization %s by the
administrator %s.

Best regards,
The mist.io team

--
%s
"""
###############################################################
# END NOTIFY REMOVED FROM TEAM
###############################################################

###############################################################
# NOTIFY REMOVED FROM ORGANIZATION
###############################################################
NOTIFY_REMOVED_FROM_ORG = \
"""Hi

You are no longer a member of the organization %s.

Best regards,
The mist.io team

--
%s
"""
###############################################################
# END NOTIFY REMOVED FROM ORGANIZATION
###############################################################

###############################################################
# NOTIFY INVITATION REVOKED
###############################################################
NOTIFY_INVITATION_REVOKED_SUBJECT = "Invitation for organization revoked"

NOTIFY_INVITATION_REVOKED = \
"""Hi

Your invitation to the organization %s has been revoked.

Best regards,
The mist.io team

--
%s
"""
###############################################################
# END NOTIFY INVITATION REVOKED
###############################################################

BETA_ACCESS_USERS = settings.get('BETA_ACCESS_USERS', [])

CONFIRMATION_EMAIL_SUBJECT = "[mist.io] Confirm your registration"

CONFIRMATION_EMAIL_BODY = \
"""Hi %s,

I received a registration request to mist.io from this email address.

To activate your account, please click on the following link:

%s/confirm?key=%s

In the meantime, stay up-to-date by following us on https://twitter.com/mist_io

This request originated from the IP address %s. If it wasn't you, simply ignore
this message.

Best regards,
The mist.io bot

--
%s
Cloud management in your pocket
"""

PROMO_CONFIRMATION_EMAIL_BODY = \
"""Hi %s,

We are excited to invite you to the mist.io private beta!

Please click on the following link to set your password and start using the service:

    %s/confirm?key=%s

We're looking forward to your feedback. Please send us an email at feedback@mist.io

To see an overview of what you can do with mist.io, check out the screencast at:
https://www.youtube.com/watch?v=NZbpz1_sNQ8

Stay up to date by following us on https://twitter.com/mist_io

Best regards,
The mist.io bot

--
%s
Cloud management in your pocket
"""

INVITATION_EMAIL_SUBJECT = u"[mist.io] you are invited to join the private beta"

INVITATION_EMAIL_BODY = \
"""Hi %s,

We are excited to invite you to the mist.io private beta!

Please click on the following link to set your password and start using the service:

    %s/confirm?key=%s

We're looking forward to your feedback. Please send us an email at feedback@mist.io

To see an overview of what you can do with mist.io, check out the screencast at:
https://www.youtube.com/watch?v=NZbpz1_sNQ8

Stay up to date by following us on https://twitter.com/mist_io

Best regards,
The mist.io team
--
%s
Cloud management in your pocket
"""

RESET_PASSWORD_EXPIRATION_TIME = 60*60*24

RESET_PASSWORD_EMAIL_SUBJECT = "[mist.io] Password reset request"

RESET_PASSWORD_EMAIL_BODY = \
"""Hi %s,

We have received a request to change your password.
Please click on the following link:

%s/reset_password?key=%s

This request originated from the IP address %s. If it wasn't you, simply ignore
this message. Your password has not been changed.


Best regards,
The mist.io bot

--
%s
Down to earth cloud computing
"""

ALERT_EMAIL_BODY = """
================== mist.io alert ===================

Machine name: %s
Host: %s
Condition: %s
State: %s
Action: %s
Date: %s

===================== Details ======================

%s - %s is %s
%s

%s
"""

FAILED_LOGIN_ATTEMPTS_EMAIL_SUBJECT = "[mist.io] Failed login attempts warning"

FAILED_LOGIN_ATTEMPTS_EMAIL_BODY = """
================= Failed login attempts warning =================

Too many failed login attempts for the same account and from the same IP
address occurred. Future login attempts for this user/ip will be
temporarily blocked to thwart a brute-force attack.

User: %s
IP address: %s
Number of failed attempts: %s
Time period of failed login attempts: %s
Blocking period: %s
"""

PROMO_CODES = {
    'SINGLE_PLAN_NO_PURCHASE' : '',
    'SINGLE_PLAN_PURCHASE' : '',
    'DUAL_PLAN_NO_PURCHASE' : '',
    'DUAL_PLAN_PURCHASE' : ''
}

BANNED_EMAIL_PROVIDERS = [
    'mailinator.com',
    'bob.info',
    'veryreallemail.com',
    'spamherelots.com',
    'putthisinyourspamdatabase.com',
    'thisisnotmyrealemail.com',
    'binkmail.com',
    'spamhereplease.com',
    'sendspamhere.com',
    'chogmail.com',
    'spamthisplease.com',
    'frapmail.com',
    'obobbo.com',
    'devnullmail.com',
    'dispostable.com',
    'yopmail.com',
    'soodonims.com',
    'spambog.com',
    'spambog.de',
    'discardmail.com',
    'discardmail.de',
    'spambog.ru',
    'cust.in',
    '0815.ru',
    's0ny.net',
    'hochsitze.com',
    'hulapla.de',
    'misterpinball.de',
    'nomail2me.com',
    'dbunker.com',
    'bund.us',
    'teewars.org',
    'superstachel.de',
    'brennendesreich.de',
    'ano-mail.net',
    '10minutemail.com',
    'rppkn.com',
    'trashmail.net',
    'dacoolest.com',
    'junk1e.com',
    'throwawayemailaddress.com',
    'imgv.de',
    'spambastion.com',
    'dreameheap.com',
    'trollbot.org',
    'getairmail.com',
    'anonymizer.com',
    'dudmail.com',
    'scatmail.com',
    'trayna.com',
    'spamgourmet.com',
    'incognitomail.org',
    'mailexpire.com',
    'mailforspam.com',
    'sharklasers.com',
    'guerillamail.com',
    'guerrillamailblock.com',
    'guerrillamail.net',
    'guerrillamail.org',
    'guerrillamail.biz',
    'spam4.me',
    'grr.la',
    'guerrillamail.de',
    'trbvm.com',
    'byom.de'
]

TOS = """
<p>Last Updated: September 18, 2013</p>

<p>Welcome, and thank you for your interest in Mist.io Inc. (&ldquo;Mist.io&rdquo;, &ldquo;we,&rdquo; or &ldquo;us&rdquo;) and our Web site at https://mist.io (the &ldquo;Site&rdquo;), as well as all related web sites, networks, embeddable widgets, downloadable software, mobile applications (including tablet applications), and other services provided by us and on which a link to these Terms of Service is displayed (collectively, together with the Site, our &ldquo;Service&rdquo;). These Terms of Service are a legally binding contract between you and Mist.io regarding your use of the Service.</p>
<p>PLEASE READ THE FOLLOWING TERMS OF USE CAREFULLY. BY CLICKING &ldquo;Sign up&rdquo;, YOU ACKNOWLEDGE THAT YOU HAVE READ, UNDERSTOOD, AND AGREE TO BE BOUND BY THE FOLLOWING TERMS AND CONDITIONS, INCLUDING THE MIST.IO PRIVACY POLICY (COLLECTIVELY, THESE &ldquo;TERMS&rdquo;). If you are not eligible, or do not agree to these Terms, then please do not use the Service.</p>
<p>These Terms of Service provide that all disputes between you and Mist.io will be resolved by BINDING ARBITRATION. YOU AGREE TO GIVE UP YOUR RIGHT TO GO TO COURT to assert or defend your rights under this contract (except for matters that may be taken to small claims court). Your rights will be determined by a NEUTRAL ARBITRATOR and NOT a judge or jury and your claims cannot be brought as a class action. Please review the Arbitration Agreement below for the details regarding your agreement to arbitrate any disputes with Mist.io. </p>
<ol>
  <li>  <strong>Mist.io Service Overview.</strong> Mist.io is mobile management, monitoring and automation for servers across clouds. It provides actionable intelligence to address common issues from anywhere, using any web device. It is a freemium service with an open source component that aims to provide a unified interface that supports popular public and private clouds. <br />
    <br />
  </li>
  <li>  <strong>Eligibility.</strong> You must be at least 18 years of age to use the Service. By accepting these terms or registering for an account for the Service, you represent and warrant to us: (i) that you are at least 18 years of age; (ii) that you have not previously been suspended or removed from the Service; and (iii) that your registration and your use of the Service is in compliance with any and all applicable laws and regulations. If you are using the Service on behalf of an entity, organization, or company, you represent and warrant that you have the authority to bind that organization to these Terms and you agree to be bound by these Terms on behalf of that organization. <br />
    <br />
  </li>
  <li>  <strong>Permission to Use the Service.</strong> Subject to your compliance with these Terms, Mist.io grants to you a personal, limited, non-exclusive, non-transferable, freely revocable right and license to access and use the Service and the content made available via the Service. Certain downloadable Mist.io software made available on or through the Service or via third parties may be provided to you under separate licensing terms. <br />
    <br />
  </li>
  <li>    <strong>Accounts and Registration.</strong> To access most features of the Service, you must register for an account. When you register for an account, you may be required to provide us with some information about yourself (such as your name, location, e-mail address or other contact information). You agree that the information you provide to us is and will be accurate and that you will keep it accurate and up-to-date at all times. When you register, you will be asked to provide a password. You are solely responsible for maintaining the confidentiality of your account and password. You agree to accept responsibility for all activities that occur under your account. If you have reason to believe that your account is no longer secure, then you must immediately notify us at <a href="mailto:support@mist.io">support@mist.io</a>. <br />
    <br />
  </li>
  <li>    <strong>Payment.</strong> Access to the Service, or to certain features of the Service, may require you to pay fees, including a periodic subscription fee. Additionally, our third party payment services providers may charge additional fees for the use of their services, including fees in connection with cross-border monetary transactions. Before you are required to pay any fees, you will have an opportunity to review and accept the applicable fees that you will be charged. All fees are in U.S. Dollars and are non-refundable. Mist.io or its third party payment service providers may change any fees, including by adding fees, on a going-forward basis at any time. Mist.io or its third party payment service providers will charge the payment method you specify at the time of purchase (the &ldquo;Payment Method&rdquo;), which you represent and warrant that you are authorized to use. You authorize Mist.io to charge all sums described in these Terms to that Payment Method. If you pay any applicable fees with a credit card, Mist.io may seek pre-authorization of your credit card account prior to your purchase to verify that the credit card is valid and has the necessary funds or credit available to cover your purchase. <br />
    <br />
  </li>
  <li><strong>Subscription; Automatic Renewal.</strong> Your &ldquo;Subscription Billing Date&rdquo; is the date when you purchase your first subscription to the Service. Your Payment Method will be charged automatically on the Subscription Billing Date all applicable fees for the next subscription period. The subscription will continue unless and until you cancel your subscription or we terminate it. You must cancel your subscription before it renews in order to avoid billing of the next periodic subscription fees to your Payment Method. We will bill the periodic subscription fee to the Payment Method you provide to us during registration (or to a different Payment Method if you change your account information). <br />
    <br />
  </li>
  <li><strong>Free Trial.</strong> Mist.io may make available a 15-day trial for a subscription to the Service without charge to you (&ldquo;Free Trial&rdquo;). You will be required to create an account for the Service in order to register for a Free Trial. If you wish to continue using the Service at the end of the Free Trial, you will be required to enter a Payment Method which will be charged in accordance with Sections 5 and 6. <br />
    <br />
  </li>
  <li><strong>Prohibited Conduct.</strong> BY USING THE SERVICE YOU AGREE NOT TO: <br />
    <br />
    <ol>
      <li>use the Service for any illegal purpose, or in violation of any local, state, national, or international law;<br />
      </li>
      <li>violate, or encourage others to violate, the rights of third parties, including by infringing or misappropriating third party intellectual property rights; <br />
      </li>
      <li>download any content posted on the Service that you know, or reasonably should know, that cannot be legally distributed in this manner;<br />
      </li>
      <li>remove any copyright, trademark or other proprietary rights notices contained in or on the Service or any content made available on or through the Service;<br />
      </li>
      <li>impersonate another person or entity, or falsify or delete any author attributions, legal or other proper notices or proprietary designations or labels of the origin or source of software or other material;<br />
      </li>
      <li>restrict or inhibit any other user from using and enjoying Service; <br />
      </li>
      <li>interfere with security-related features of the Service, including without limitation by (i) disabling or circumventing features that prevent or limit use or copying of any content, or (ii) reverse engineering or otherwise attempting to discover the source code of the Service or any part thereof except to the extent that such activity is expressly permitted by applicable law; <br />
      </li>
      <li>interfere with the operation of the Service or any user's enjoyment of the Service, including without limitation by (i) uploading or otherwise disseminating viruses, adware, spyware, worms, or other malicious code, (ii) making unsolicited offers or advertisements to other users of the Service, (iii) attempting to collect, personal information about users or third parties without their consent; or (iv) interfering with or disrupting any networks, equipment, or servers connected to or used to provide the Service, or violating the regulations, policies, or procedures of those networks, equipment, or servers;<br />
      </li>
      <li>perform any fraudulent activity including impersonating any person or entity, claiming false affiliations, accessing the Service accounts of others without permission, or falsifying your age or date of birth; <br />
      </li>
      <li>sell or otherwise transfer the access granted herein or any Materials (as defined in Section 14 below) or any right or ability to view, access, or use any Materials; or<br />
      </li>
      <li>attempt to do any of the foregoing in this Section 8, or assist or permit any persons in engaging in any of the activities described in this Section 8.<br />
        <br />
      </li>
    </ol>
  </li>
  <li><strong>Third-Party Services and Linked Sites.</strong> The Service may include links to other websites or services (&ldquo;Linked Sites&rdquo;) solely as a convenience to you and other users. The Service may also provide certain tools that enable you to export information to certain Linked Sites. By using these tools, you agree that we may transfer such information to the applicable Linked Sites. Linked Sites are not under our control, and we are not responsible for their use of your exported information. Furthermore, we make no express or implied warranties with regard to the information, material, products, or services that are contained on or accessible through Linked Sites. ACCESS AND USE OF LINKED SITES, INCLUDING THE INFORMATION, MATERIAL, PRODUCTS, AND SERVICES ON LINKED SITES OR AVAILABLE THROUGH LINKED SITES, IS SOLELY AT YOUR OWN RISK. <br />
    <br />
  </li>
  <li><strong>Termination of Use; Discontinuation and Modification of the Service.</strong> If you violate any provision of these Terms, your permission to use the Service will terminate automatically. Additionally, Mist.io, in its sole discretion may terminate your user account on the Service or suspend or terminate your access to the Service at any time, with or without notice. We also reserve the right to modify or discontinue the Service at any time (including, without limitation, by limiting or discontinuing certain features of the Service) without notice to you. We will have no liability whatsoever on account of any change to the Service or any suspension or termination of your access to or use of the Service. You may terminate your account at any time by contacting customer service at <a href="mailto:support@mist.io">support@mist.io</a>. If you terminate your account, you will remain obligated to pay all outstanding fees, if any, relating to your use of the Service incurred prior to termination. Upon any termination or expiration of these Terms, whether by you or Mist.io, ANY INFORMATION THAT YOU HAVE SUBMITTED OR UPLOADED ON OR THROUGH THE SERVICE OR THAT WHICH IS RELATED TO YOUR ACCOUNT MAY NO LONGER BE ACCESSED BY YOU and Mist.io will have no obligation to maintain any information in its databases or to forward any information to you or any third party. Upon any termination of these Terms, any provision that by its nature or express terms should survive will survive such termination or expiration, including, but not limited to, Sections 5 and 9 through 20.<br />
    <br />
  </li>
  <li><strong>Feedback. </strong>If you provide any comments, suggestions or other feedback to Mist.io regarding the Service (&ldquo;Feedback&rdquo;), you acknowledge that the Feedback is not confidential and you authorize Mist.io to use that Feedback without restriction and without payment to you. Accordingly, you hereby grant to Mist.io a nonexclusive, royalty-free, fully-paid, perpetual, irrevocable, transferable, and fully sublicensable right to use the Feedback in any manner and for any purpose.<br />
    <br />
  </li>
  <li><strong>Privacy Policy; Additional Terms </strong><br />
    <ol>
      <li><strong>Privacy Policy. </strong>Please read the Mist.io <a href="#" id="privacy-link">Privacy Policy</a> carefully for information relating to our collection, use, storage and disclosure of your personal information. The Mist.io Privacy Policy is hereby incorporated by reference into, and made a part of, these Terms. </li>
      <li>  <strong>Additional Terms.</strong> Your use of the Service is subject to any and all additional terms, policies, rules, or guidelines applicable to the Service or certain features of the Service that we may post on or link to on the Service (the &quot;Additional Terms&quot;), such as end-user license agreements for any downloadable software or applications that we may offer, or rules applicable to particular features or content on the Service, subject to Section 13 below. All Additional Terms are hereby incorporated by reference into, and made a part of, these Terms.<br />
        <br />
      </li>
    </ol>
  </li>
  <li><strong>Modification of these Terms. </strong>We reserve the right, at our discretion, to change these Terms on a going-forward basis at any time. Please check these Terms periodically for changes. In the event that a change to these Terms materially modifies your rights or obligations, we will make reasonable efforts to notify you of that change. We may provide that notice by posting on the Service, by sending an email to any address you may have used to register for an account, or through other mechanisms. Our changed Terms will automatically take effect 60 days after it is made available through the Site. If you do not accept the changed Terms, you may terminate your access to and use of the Service. Your continued use of the Service after the changed Terms have become effective indicates that you have read, understood and agreed to the current version of the Terms. Notwithstanding the foregoing, any disputes arising under these Terms will be resolved in accordance with the Terms in effect that the time the dispute arose.<br />
    <br />
  </li>
  <li><strong>Ownership; Proprietary Rights.</strong> The Service is owned and operated by Mist.io. The visual interfaces, graphics, design, compilation, information, data, computer code (including source code or object code), products, software, services, and all other elements of the Service (the &ldquo;Materials&rdquo;) provided by Mist.io are protected by all relevant intellectual property and proprietary rights and applicable laws. All Materials contained in the Service are the property of Mist.io or our third-party licensors. Except as expressly authorized by Mist.io, you may not make use of the Materials. Mist.io reserves all rights to the Materials not granted expressly in these Terms.<br />
    <br />
  </li>
  <li><strong>Indemnity.</strong> You agree that you will be responsible for your use of the Service, and you agree to defend, indemnify, and hold harmless Mist.io and its officers, directors, employees, consultants, affiliates, subsidiaries and agents (collectively, the &quot;Mist.io Entities&quot;) from and against any and all claims, liabilities, damages, losses, and expenses, including reasonable attorneys' fees and costs, arising out of or in any way connected with (i) your access to, use of, or alleged use of the Service; (ii) your violation of these Terms or any representation, warranty, or agreements referenced herein, or any applicable law or regulation; (iii) your violation of any third-party right, including without limitation any intellectual property right, publicity, confidentiality, property or privacy right; or (iv) any disputes or issues between you and any third party. We reserve the right, at our own expense, to assume the exclusive defense and control of any matter otherwise subject to indemnification by you (and without limiting your indemnification obligations with respect to such matter), and in that case, you agree to cooperate with our defense of the claim.<br />
    <br />
  </li>
  <li><strong>Disclaimers; No Warranties</strong><br />
    THE SERVICE AND ALL MATERIALS AND CONTENT AVAILABLE THROUGH THE SERVICE ARE PROVIDED &quot;AS IS&quot; AND ON AN &quot;AS AVAILABLE&quot; BASIS, WITHOUT WARRANTY OR CONDITION OF ANY KIND, EITHER EXPRESS OR IMPLIED. THE MIST.IO ENTITIES SPECIFICALLY (BUT WITHOUT LIMITATION) DISCLAIM ALL WARRANTIES OF ANY KIND, WHETHER EXPRESS OR IMPLIED, RELATING TO THE SERVICE AND ALL MATERIALS AND CONTENT AVAILABLE THROUGH THE SERVICE, INCLUDING BUT NOT LIMITED TO (i) ANY IMPLIED WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, TITLE, QUIET ENJOYMENT, OR NON-INFRINGEMENT; AND (ii) ANY WARRANTIES ARISING OUT OF COURSE OF DEALING, USAGE, OR TRADE. THE MIST.IO ENTITIES DO NOT WARRANT THAT THE SERVICE OR ANY PART THEREOF, OR ANY MATERIALS OR CONTENT OFFERED THROUGH THE SERVICE, WILL BE UNINTERRUPTED, SECURE, OR FREE OF ERRORS, VIRUSES, OR OTHER HARMFUL COMPONENTS, AND DO NOT WARRANT THAT ANY OF THE FOREGOING WILL BE CORRECTED. <br />
    <br />
    NO ADVICE OR INFORMATION, WHETHER ORAL OR WRITTEN, OBTAINED BY YOU FROM THE SERVICE OR ANY MATERIALS OR CONTENT AVAILABLE ON OR THROUGH THE SERVICE WILL CREATE ANY WARRANTY REGARDING ANY OF THE MIST.IO ENTITIES OR THE SERVICE THAT IS NOT EXPRESSLY STATED IN THESE TERMS. YOU ASSUME ALL RISK FOR ALL DAMAGES THAT MAY RESULT FROM YOUR USE OF OR ACCESS TO THE SERVICE, YOUR DEALINGS WITH OTHER SERVICE USERS, AND ANY MATERIALS OR CONTENT AVAILABLE THROUGH THE SERVICE. YOU UNDERSTAND AND AGREE THAT YOU USE THE SERVICE AND USE, ACCESS, DOWNLOAD, OR OTHERWISE OBTAIN MATERIALS OR CONTENT THROUGH THE SERVICE AND ANY ASSOCIATED SITES OR SERVICES AT YOUR OWN DISCRETION AND RISK, AND YOU WILL BE SOLELY RESPONSIBLE FOR ANY DAMAGE TO YOUR PROPERTY (INCLUDING YOUR COMPUTER SYSTEM USED IN CONNECTION WITH THE SERVICE) OR LOSS OF DATA THAT RESULTS FROM THE USE OF THE SERVICE OR THE DOWNLOAD OR USE OF SUCH MATERIALS OR CONTENT. <br />
  SOME JURISDICTIONS MAY PROHIBIT A DISCLAIMER OF WARRANTIES AND YOU MAY HAVE OTHER RIGHTS THAT VARY FROM JURISDICTION TO JURISDICTION.<br />
  <br />
</li>
  <li><strong>Limitation of Liability</strong><br />
    IN NO EVENT WILL THE MIST.IO ENTITIES BE LIABLE TO YOU FOR ANY INDIRECT, INCIDENTAL, SPECIAL, CONSEQUENTIAL OR PUNITIVE DAMAGES (INCLUDING, WITHOUT LIMITATION, DAMAGES FOR LOSS OF PROFITS, GOODWILL, USE, DATA, OR OTHER INTANGIBLE LOSSES) ARISING OUT OF OR RELATING TO YOUR ACCESS TO OR USE OF, OR YOUR INABILITY TO ACCESS OR USE, THE SERVICE OR ANY MATERIALS OR CONTENT ON THE SERVICE, WHETHER BASED ON WARRANTY, CONTRACT, TORT (INCLUDING NEGLIGENCE), STATUTE OR ANY OTHER LEGAL THEORY, WHETHER OR NOT THE MIST.IO ENTITIES HAVE BEEN INFORMED OF THE POSSIBILITY OF SUCH DAMAGE. <br />
    YOU AGREE THAT THE AGGREGATE LIABILITY OF THE MIST.IO ENTITIES TO YOU FOR ANY AND ALL CLAIMS ARISING OUT OF RELATING TO THE USE OF OR ANY INABILITY TO USE THE SERVICE (INCLUDING ANY MATERIALS OR CONTENT AVAILABLE THROUGH THE SERVICE) OR OTHERWISE UNDER THESE TERMS, WHETHER IN CONTRACT, TORT, OR OTHERWISE, IS LIMITED TO THE GREATER OF (i) THE AMOUNTS YOU HAVE PAID TO MIST.IO FOR ACCESS TO AND USE OF THE SERVICE IN THE 12 MONTHS PRIOR TO THE CLAIM OR (ii) $100. <br />
    SOME JURISDICTIONS DO NOT ALLOW THE EXCLUSION OR LIMITATION OF LIABILITY FOR CONSEQUENTIAL OR INCIDENTAL DAMAGES. ACCORDINGLY, THE ABOVE LIMITATION MAY NOT APPLY TO YOU. <br />
    EACH PROVISION OF THESE TERMS THAT PROVIDES FOR A LIMITATION OF LIABILITY, DISCLAIMER OF WARRANTIES, OR EXCLUSION OF DAMAGES IS TO ALLOCATE THE RISKS UNDER THESE TERMS BETWEEN THE PARTIES. THIS ALLOCATION IS AN ESSENTIAL ELEMENT OF THE BASIS OF THE BARGAIN BETWEEN THE PARTIES. EACH OF THESE PROVISIONS IS SEVERABLE AND INDEPENDENT OF ALL OTHER PROVISIONS OF THESE TERMS. THE LIMITATIONS IN THIS SECTION 17 WILL APPLY EVEN IF ANY LIMITED REMEDY FAILS OF ITS ESSENTIAL PURPOSE.<br />
    <br />
  </li>
  <li><strong>Governing Law. </strong>These Terms shall be governed by the laws of the State of California without regard to conflict of law principles. To the extent that any lawsuit or court proceeding is permitted hereunder, you and Mist.io agree to submit to the personal and exclusive jurisdiction of the state courts and federal courts located within Santa Clara County, California for the purpose of litigating all disputes. <br />
    <br />
  </li>
  <li><strong>Dispute Resolution and Arbitration </strong>
<ol>
      <li><strong>Generally.</strong> In the interest of resolving disputes between you and Mist.io in the most expedient and cost effective manner, you and Mist.io agree that any and all disputes arising in connection with these Terms shall be resolved by binding arbitration. Arbitration is more informal than a lawsuit in court. Arbitration uses a neutral arbitrator instead of a judge or jury, may allow for more limited discovery than in court, and can be subject to very limited review by courts. Arbitrators can award the same damages and relief that a court can award. Our agreement to arbitrate disputes includes, but is not limited to all claims arising out of or relating to any aspect of these Terms, whether based in contract, tort, statute, fraud, misrepresentation or any other legal theory, and regardless of whether the claims arise during or after the termination of these Terms. YOU UNDERSTAND AND AGREE THAT, BY ENTERING INTO THESE TERMS, YOU AND MIST.IO ARE EACH WAIVING THE RIGHT TO A TRIAL BY JURY OR TO PARTICIPATE IN A CLASS ACTION.</li>
      <li><strong>Exceptions.</strong> Notwithstanding subsection 19.1, we both agree that nothing herein will be deemed to waive, preclude, or otherwise limit either of our right to (i) bring an individual action in small claims court, (ii) pursue enforcement actions through applicable federal, state, or local agencies where such actions are available, (iii) seek injunctive relief in a court of law, or (iv) to file suit in a court of law to address intellectual property infringement claims. <br />
      </li>
      <li><strong>Arbitrator.</strong> Any arbitration between you and Mist.io will be governed by the Commercial Dispute Resolution Procedures and the Supplementary Procedures for Consumer Related Disputes (collectively, &quot;AAA Rules&quot;) of the American Arbitration Association (&quot;AAA&quot;), as modified by these Terms, and will be administered by the AAA. The AAA Rules and filing forms are available online at www.adr.org, by calling the AAA at 1-800-778-7879, or by contacting Mist.io.<br />
      </li>
      <li><strong>Notice; Process.</strong> A party who intends to seek arbitration must first send a written notice of the dispute to the other, by certified mail or Federal Express (signature required), or in the event that we do not have a physical address on file for you, by electronic mail (&quot;Notice&quot;). Mist.io's address for Notice is: Mist.io, Inc., c/o Todd Carpenter, Esq., Wilson Sonsini Goodrich &amp; Rosati, 139 Townsend Street, Suite 150, San Francisco, CA 94107. The Notice must (i) describe the nature and basis of the claim or dispute; and (ii) set forth the specific relief sought (&quot;Demand&quot;). We agree to use good faith efforts to resolve the claim directly, but if we do not reach an agreement to do so within 30 days after the Notice is received, you or Mist.io may commence an arbitration proceeding. During the arbitration, the amount of any settlement offer made by you or Mist.io shall not be disclosed to the arbitrator until after the arbitrator makes a final decision and award, if any. In the event our dispute is finally resolved through arbitration in your favor, Mist.io shall pay you (i) the amount awarded by the arbitrator, if any, (ii) the last written settlement amount offered by Mist.io in settlement of the dispute prior to the arbitrator's award; or (iii) $1,000.00, whichever is greater.<br />
      </li>
      <li><strong>Fees.</strong> In the event that you commence arbitration in accordance with these Terms, Mist.io will reimburse you for your payment of the filing fee, unless your claim is for greater than $10,000, in which case the payment of any fees shall be decided by the AAA Rules. Any arbitration hearings will take place at a location to be agreed upon in Santa Clara County, California, provided that if the claim is for $10,000 or less, you may choose whether the arbitration will be conducted (i) solely on the basis of documents submitted to the arbitrator; (ii) through a non-appearance based telephonic hearing; or (iii) by an in-person hearing as established by the AAA Rules in the county (or parish) of your billing address.  If the arbitrator finds that either the substance of your claim or the relief sought in the Demand is frivolous or brought for an improper purpose (as measured by the standards set forth in Federal Rule of Civil Procedure 11(b)), then the payment of all fees will be governed by the AAA Rules. In such case, you agree to reimburse Mist.io for all monies previously disbursed by it that are otherwise your obligation to pay under the AAA Rules. Regardless of the manner in which the arbitration is conducted, the arbitrator shall issue a reasoned written decision sufficient to explain the essential findings and conclusions on which the decision and award, if any, are based. The arbitrator may make rulings and resolve disputes as to the payment and reimbursement of fees or expenses at any time during the proceeding and upon request from either party made within 14 days of the arbitrator's ruling on the merits.<br />
      </li>
      <li><strong>No Class Actions.</strong> YOU AND MIST.IO AGREE THAT EACH MAY BRING CLAIMS AGAINST THE OTHER ONLY IN YOUR OR ITS INDIVIDUAL CAPACITY AND NOT AS A PLAINTIFF OR CLASS MEMBER IN ANY PURPORTED CLASS OR REPRESENTATIVE PROCEEDING. Further, unless both you and Mist.io agree otherwise, the arbitrator may not consolidate more than one person's claims, and may not otherwise preside over any form of a representative or class proceeding.<br />
      </li>
      <li><strong>Modifications.</strong> In the event that Mist.io makes any future change to this arbitration provision (other than a change to Mist.io's address for Notice), you may reject any such change by sending us written notice within 30 days of the change to Mist.io's address for Notice, in which case your account with Mist.io shall be immediately terminated and this arbitration provision, as in effect immediately prior to the amendments you reject shall survive.</li>
      <li><strong>Enforceability.</strong> If Subsection 19.6 is found to be unenforceable or if the entirety of this Section 19 is found to be unenforceable, then the entirety of this Section 19 shall be null and void and, in such case, the parties agree that the exclusive jurisdiction and venue described in Section 18 shall govern any action arising out of or related to these Terms. <br />
        <br />
      </li></ol></li>
  <li><strong>Consent to Electronic Communications.</strong> By using the Service, you consent to receiving certain electronic communications from us as further described in our Privacy Policy. Please read our Privacy Policy to learn more about your choices regarding our electronic communications practices. You agree that any notices, agreements, disclosures, or other communications that we send to you electronically will satisfy any legal communication requirements, including that such communications be in writing. <br />
    <br />
  </li>
  <li><strong>Miscellaneous.</strong> These Terms, together with the Privacy Policy and any other agreements expressly incorporated by reference herein, constitute the entire and exclusive understanding and agreement between you and Mist.io regarding your use of and access to the Service, and except as expressly permitted above may be amended only by a written agreement signed by authorized representatives of all parties to these Terms. You may not assign or transfer these Terms or your rights hereunder, in whole or in part, by operation of law or otherwise, without our prior written consent. We may assign these Terms at any time without notice. The failure to require performance of any provision will not affect our right to require performance at any time thereafter, nor shall a waiver of any breach or default of these Terms or any provision of these Terms constitute a waiver of any subsequent breach or default or a waiver of the provision itself. Use of section headers in these Terms is for convenience only and shall not have any impact on the interpretation of particular provisions. In the event that any part of these Terms is held to be invalid or unenforceable, the unenforceable part shall be given effect to the greatest extent possible and the remaining parts will remain in full force and effect. <br />
    <br />
  </li>
  <li><strong>Contact Information.</strong> The services hereunder are offered by Mist.io Inc., located at 620 Folsom St #100 San Francisco, CA 94107. You may contact us by sending correspondence to the foregoing address or by emailing us at support<img src="/core/at.png" />mist.io. If you are a California resident, you may have these Terms mailed to you electronically by sending a letter to the foregoing address with your electronic mail address and a request for these Terms.</li>
</ol>
            """

PRIVACY_POLICY = u"""
    <p dir="ltr">Last Updated: September 18, 2013</p>
    <p dir="ltr">Welcome, and thank you for your interest in Mist.io, Inc. (&ldquo;Mist.io&rdquo;, &ldquo;we,&rdquo; or &ldquo;us&rdquo;) and our Web site at <a href="https://mist.io">https://mist.io</a> (the &ldquo;Site&rdquo;). This Privacy Policy applies to this Site and all related web sites and mobile applications (including tablet applications) owned and operated by Mist.io. Mist.io values the privacy of all individuals who visit and use the Site (individually, &ldquo;User&rdquo; and collectively, &ldquo;Users&rdquo;) and makes it a priority to protect any personally identifiable information that it obtains from its Users. This Privacy Policy describes Mist.io&rsquo;s policies regarding what personally identifiable information Mist.io gathers from its Users, how Mist.io uses that information, and what Mist.io does to protect that information. This Privacy Policy is incorporated by reference in the Mist.io Terms of Use, and capitalized terms not defined herein are defined in the Mist.io Terms of Use. [hyperlink to Terms of Use]</p>
    <p dir="ltr">By using the Site (whether or not you register for an account for the Site), you expressly consent to the information handling practices described in this policy. If you do not want the personally identifiable information provided to Mist.io to be used in the manner set forth in this Privacy Policy, please do not use the Site or any services provided through it.</p>
    <p dir="ltr"><strong>The Information Mist.io Collects:</strong></p>
    <ul>
      <li dir="ltr">
        <p dir="ltr">User-provided Information: When you register for an account for the Service or at any later time, you may provide to Mist.io what is generally known as &ldquo;personally identifiable information&rdquo; (such as your name, password, email address, postal mailing address, and telephone number). From time to time, Mist.io may also ask you to provide other information if you so choose and if Mist.io deems it necessary or helpful in the provision of Mist.io Services or any part thereof. If you choose to provide such information, during registration or otherwise, you are giving Mist.io the permission to use and store it consistent with this policy. Please note that any credit card or other information related to your Payment Method is provided directly by you to a third party payment services provider; Mist.io does not collect or store that information and this Privacy Policy does not apply to that information. </p>
      </li>
      <li dir="ltr">
        <p dir="ltr">&ldquo;Cookies&rdquo; Information: When you visit the Site, whether or not you register for an account, Mist.io may send one or more cookies - small text files containing a string of alphanumeric characters - to your computer. Cookies remember information about your activities on a website. Mist.io may use both session cookies and persistent cookies. A session cookie disappears after you close your browser. A persistent cookie remains after you close your browser and may be used by your browser on subsequent visits to the Site. Persistent cookies can be removed. Please review your web browser &ldquo;Help&rdquo; file to learn the proper way to modify your cookie settings. However, without cookies you may not have access to certain services or features available on Service.</p>
      </li>
      <li dir="ltr">
        <p dir="ltr">&ldquo;Automatically Collected&rdquo; Information: When you access or use the Site or any other part of Service, Mist.io&rsquo;s servers may automatically record certain information from your browser by using different types of technology, including standard log files, &ldquo;clear gifs&rdquo; or &ldquo;web beacons.&rdquo; These &ldquo;server logs&rdquo; may include your Internet Protocol (IP) address, browser type, operating system type, internet service provider (ISP), referring or exit pages, click stream data, operating system and the dates and times that you visit the Site. Additionally, Mist.io may record certain information regarding your use of the Service, such as information regarding the services or features you have used, the number of servers you connect to the Service, and certain statistics related to your usage of the Service. </p>
      </li>
      <li dir="ltr">
        <p dir="ltr">Third Party Web Beacons: Mist.io may also implement third party content, such as textual or graphical links, on the Site that uses &ldquo;clear gifs,&rdquo; &ldquo;web beacons,&rdquo; or other similar techniques, which allow the third party content provider to read and write cookies to your browser, or implement similar tracking mechanisms, in connection with your viewing of that third party content displayed on the Site or otherwise made available through Service. This information is collected directly by such third party, and Mist.io does not participate in that data transmission. Information collected by third parties in this manner is subject to that third party&rsquo;s own data collection, use, and disclosure policies and Mist.io is not responsible for, reviews or controls those policies. </p>
      </li>
      <li dir="ltr">
        <p dir="ltr">Third party analytics services: Mist.io may use third party analytics services, such as Google Analytics, which may collect certain types of information in connection with your use of the Service. However, these third party analytics services do not provide Mist.io with any personally identifiable information about you. </p>
      </li>
      <li dir="ltr">
        <p dir="ltr">Your communications: When you send email or other communications to Mist.io, Mist.io may retain that email or other communications and collect information associated with that email or other communications such as the content, date and time of these messages.</p>
      </li>
      <li dir="ltr">
        <p dir="ltr">Information from Other Sources: Mist.io may also obtain information, including personally identifiable information, from third parties and sources other than Service. If Mist.io combines or associates information from other sources with personally identifiable information that it collects through Service, it will treat the combined information as personally identifiable information in accordance with this Privacy Policy.</p>
      </li>
    </ul>
    <strong><br />
    </strong>
    <p dir="ltr"><strong>The Way Mist.io Uses Information: </strong></p>
    <ul>
      <li dir="ltr">
        <p dir="ltr">Mist.io generally uses the information you provide or that we collect to operate, maintain, enhance, and provide all of the features and services found on or through the Site. Mist.io may use information that you provide or that it collects from Users to understand and analyze the usage trends and preferences of our Users, to improve the way the Service works and looks, and to create new features and functionality. </p>
      </li>
      <li dir="ltr">
        <p dir="ltr">Mist.io may also use your personally identifiable information to provide you with information, newsletters or offers about Mist.io&rsquo;s features and services that may be of interest to you. </p>
      </li>
      <li dir="ltr">
        <p dir="ltr">Mist.io may use &ldquo;cookies&rdquo; information to: (a) remember your information so that you will not have to re-enter it during your visit or the next time you visit the Site; and (b) monitor aggregate site usage metrics such as total number of visitors and pages viewed, information about users interested in a program, feature, or function, etc. </p>
      </li>
    </ul>
    <strong><br />
    </strong>
    <p dir="ltr"><strong>When Mist.io Discloses Information: </strong></p>
    <ul>
      <li dir="ltr">
        <p dir="ltr">Mist.io&rsquo;s employees, agents and contractors must have a legitimate business reason to obtain access to the personally identifiable information you may provide or that Mist.io collects. Mist.io may share your personally identifiable information with companies that provide services to it, including outside contractors or agents who help manage its information activities, but they may only use your personally identifiable information to provide Mist.io with a specific service and not for any other purpose. </p>
      </li>
      <li dir="ltr">
        <p dir="ltr">Mist.io may also disclose your personally identifiable information if required to do so by law or in the good-faith belief that such action is necessary to comply with state and federal laws (such as U.S. Copyright law) or respond to a court order, judicial or other government subpoena, or warrant. In some cases, Mist.io may make these disclosures without first providing notice to you. </p>
      </li>
      <li dir="ltr">
        <p dir="ltr">Mist.io also reserves the right to disclose User information that it believes, in good faith, is appropriate or necessary to take precautions against liability; to protect Mist.io from fraudulent, abusive, or unlawful uses; to investigate and defend itself against any third-party claims or allegations; to assist government enforcement agencies; to protect the security or integrity of the Site; or to protect the rights, property, or personal safety of Mist.io, its Users, or others. </p>
      </li>
      <li dir="ltr">
        <p dir="ltr">In the event that Mist.io is acquired by or merged with a third-party entity, it reserves the right, in any of these circumstances, to transfer or assign the information that it has collected from its Users as part of that merger, acquisition, sale, or other change of control. </p>
      </li>
    </ul>
    <p dir="ltr"><strong>Your Choices:</strong></p>
    <p dir="ltr">You may, of course, decline to share your personally identifiable information with Mist.io, in which case Mist.io will not be able to provide to you some of the features and functionality found on or through the Site. If you register for an account for the Service, you may update or correct your account information at any time by going to your account settings page or by contacting us at support<img src="/core/at.png" />mist.io. Mist.io may retain all information you submit for a variety of purposes, including backups and archiving, prevention of fraud and abuse, and analytics.</p>
    <p dir="ltr"><strong>Links to Other Sites:</strong></p>
    <p dir="ltr">The Site may be linked to internet websites or online services operated by Mist.io&rsquo;s affiliates or other third parties. Any information that you provide to or is automatically collected by these third-party websites or services is subject to the respective privacy policies of these third parties. Mist.io&rsquo;s Privacy Policy does not apply to, and Mist.io cannot control the activities of, these other third party websites or services. Please be aware that Mist.io does not warn you when you have chosen to link through to another website or service from the Site.</p>
    <p dir="ltr"><strong>Children:</strong></p>
    <p dir="ltr">Mist.io does not knowingly collect or maintain personally identifiable information on the Site from persons under 13 years-of-age. If Mist.io learns that personally identifiable information of persons less than 13-years-of-age has been collected through the Site, then Mist.io will take the appropriate steps to delete this information.</p>
    <p dir="ltr"><strong>Our Commitment to Data Security:</strong></p>
    <p dir="ltr">We use certain physical, managerial, and technical safeguards and systems to preserve the integrity and security of your personal information. We periodically audit these safeguards and systems to ensure that they work as intended and that we are able to respond quickly to a security breach. We cannot, however, ensure or warrant the security of any information you transmit to Mist.io, and you do so at your own risk. We cannot guarantee that your information may not be accessed, disclosed, altered, or destroyed by breach of any physical, technical, or managerial safeguards.</p>
    <p dir="ltr">If we learn of a security systems breach, then we may attempt to notify you electronically so that you can take appropriate protective steps. We may post a notice on the Site if a security breach occurs. Depending on where you live, you may have a legal right to receive notice of a security breach in writing.</p>
    <p dir="ltr"><strong>International Visitors:</strong></p>
    <p dir="ltr">The Site may be accessed and/or used by Users located outside the United States. If you choose to use the Site from the European Union or other regions of the world with laws governing data collection and use that may differ from U.S. law, then please note that you are transferring your personally identifiable information outside of those regions and by providing your personally identifiable information on or through the Site you consent to that transfer.</p>
    <p dir="ltr"><strong>Changes and Updates to this Privacy Policy:</strong></p>
    <p dir="ltr">This Privacy Policy may be revised periodically without further notice to you and this will be reflected by a &ldquo;last updated&rdquo; date above. Please revisit this page to stay aware of any changes. Your continued use of the Site constitutes your agreement to this Privacy Policy and any future revisions.</p>
    <p dir="ltr"><strong>Contact Information:</strong></p>
    <p dir="ltr">Please contact Mist.io with any questions or comments about this Privacy Policy, your personal information, our third-party disclosure practices, or your consent choices by email at support@mist.io or by mail at: Mist.io, Inc., c/o Todd Carpenter, Esq., Wilson Sonsini Goodrich &amp; Rosati, 139 Townsend Street, Suite 150, San Francisco, CA 94107.</p>
"""
