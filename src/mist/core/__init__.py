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
from mist.core.views import curr_plan_as_dict
from mist.io import add_routes as add_routes_io
from mist.core.config import SESSION_OPTS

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
    # import libcloud.security
    # libcloud.security.VERIFY_SSL_CERT = False

    config = Configurator()

    # import routes defined in mist.io
    config.include(add_routes_io)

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
    config.add_route('alerts', '/backends/{backend}/machines/{machine}/alerts')
    config.add_route('alert_settings', '/backends/{backend}/machines/{machine}/alerts/settings')
    config.add_route('loadavg', '/backends/{backend}/machines/{machine}/loadavg.png')
    config.add_route('update_monitoring', '/backends/{backend}/machines/{machine}/monitoring')
    config.add_route('stats', '/backends/{backend}/machines/{machine}/stats')
    config.add_route('monitoring', '/monitoring')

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
    config.add_route('memcache', '/memcache/{key}')
    config.add_route('su', '/su')
    config.add_route('stripe', '/stripe')

    config.scan()

    # Set logging level
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(msg)s")

    # make the core app
    app_core = config.make_wsgi_app()

    # session middleware wraps everything
    app = SessionMiddleware(app_core, SESSION_OPTS)

    return app


def dbinit():
    """Load fixtures in mongodb"""
    #FIXME
    #~ # Get fixtures from settings.py
    #~ try:
        #~ user_config = {}
        #~ execfile(os.getcwd() + '/settings.py',
                #~ {'Provider': Provider},
                #~ user_config)
    #~ except:
        #~ log.error('Local settings.py not available.')
        #~ raise IOError
#~
    #~ backends = user_config['BACKENDS']
    #~ keypairs = user_config['KEYPAIRS']
    #~ uri = user_config['MONITOR_URI']
#~
    #~ # Write fixtures
    #~ mongo_uri = user_config['MONGO_URI']
    #~ conn = MongoClient(mongo_uri)
    #~ if not conn:
        #~ print "Can't connect to mongodb"
#~
    #~ username = raw_input("email: ")
    #~ password = sha256(raw_input("password: ")).hexdigest()
    #~ users = conn.mist.users
    #~ users.remove({'email' : username})
#~
    #~ user = {'email'     : username,
            #~ 'password'  : password,
            #~ 'status'    : 'confirmed',
            #~ 'backends'  : backends,
            #~ 'keypairs'  : keypairs,
            #~ 'role'      : 'Admin'}
#~
    #~ if users.save(user, safe=True):
        #~ print "OK"
#~
    #~ monitors = conn.mist.monitors
    #~ monitors.remove({'uri' : uri})
    #~ monitor = {'uri': uri, 'status': 'invalid', 'users': 0 }
    #~ # Mist.monitor must be up and running for this to work
    #~ resp = requests.get(uri + "/machines")
    #~ if resp.status_code == 200:
        #~ monitor['status'] = 'active'
        #~ monitor['users'] = len(resp.json())
#~
    #~ if monitors.save(monitor, safe=True):
        #~ print "Added " + uri + " as a monitoring server"


def dbchange():
    """Change password in mongodb"""
    #FIXME
    #~ # Get fixtures from settings.py
    #~ try:
        #~ user_config = {}
        #~ execfile(os.getcwd() + '/settings.py',
                #~ {'Provider': Provider},
                #~ user_config)
    #~ except:
        #~ log.error('Local settings.py not available.')
        #~ raise IOError
#~
    #~ mongo_uri = user_config['MONGO_URI']
    #~ conn = MongoClient(mongo_uri)
    #~ if not conn:
        #~ print "Can't connect to mongodb"
#~
    #~ username = raw_input("Username: ")
    #~ password = sha256(raw_input("New Password: ")).hexdigest()
    #~ users = conn.mist.users
#~
    #~ userrow = users.find({'email': username})
#~
    #~ if userrow.count() == 0:
       #~ print "User not found: %s" %(username)
       #~ return
#~
    #~ user = userrow[0]
#~
    #~ user['password'] = password
#~
    #~ if users.save(user, safe=True):
        #~ print "OK"


def update_customer_data():
    """Update date in customer.io"""
    #FIXME
    #~ #import csv
#~
    #~ #csvfile = open('users.csv', 'wb')
    #~ #csvwriter = csv.writer(csvfile, delimiter=',')
    #~ try:
        #~ user_config = {}
        #~ execfile(os.getcwd() + '/settings.py',
                #~ {'Provider': Provider},
                #~ user_config)
    #~ except:
        #~ log.error('Local settings.py not available.')
        #~ raise IOError
#~
    #~ # Write fixtures
    #~ mongo_uri = user_config['MONGO_URI']
    #~ conn = MongoClient(mongo_uri)
    #~ if not conn:
        #~ print "Can't connect to mongodb"
    #~ db = conn['mist']
    #~ users = db.users
    #~ logging = db.logging
#~
    #~ site_id = user_config['CUSTOMERIO_SITEID']
    #~ api_key = user_config['CUSTOMERIO_APIKEY']
    #~ secret = user_config['SECRET']
    #~ timestamp = int(time())
#~
    #~ from customerio import CustomerIO
    #~ cio = CustomerIO(site_id, api_key)
    #~ #csvwriter.writerow(['email', 'first_name', 'last_name', 'status', 'last_login', 'activation_date', 'backends', 'keypairs', 'feedback', 'number_of_servers', 'country', 'number_of_people', 'machine_count', 'monitored_machines', 'token', 'has_trial'])
    #~ for user in users.find():
        #~ if not user.get('email'):
            #~ continue
        #~ monitored_machines = 0
        #~ if user.get('backends'):
            #~ for b in user['backends']:
                #~ for m in user['backends'][b].get('machines',{}):
                    #~ if user['backends'][b]['machines'][m].get('hasMonitoring'):
                        #~ monitored_machines+=1
        #~
        #~ total_rules = 0
        #~ user_rules = user.get('rules')
        #~ if user_rules:
            #~ total_rules = len(user_rules)
        #~ total_keypairs = 0
        #~ user_keypairs = user.get('keypairs')
        #~ if user_keypairs:
            #~ total_keypairs = len(user_keypairs)
                #~
        #~ plan_trial = False
        #~ plan_title = ''
        #~ plan_expiration = 0
        #~ if user.get('plans'):
            #~ plan = user['plans'][-1]
            #~ plan_expiration = float(plan.get('expiration', 0))
            #~ plan_title = str(plan.get('title', ''))
            #~ plan_trial = bool(plan.get('isTrial', False))
#~
        #~ feedback = user.get('feedback', {})
        #~ cio.identify(id = user['email'],
                     #~ email = user['email'],
                     #~ first_name = user.get('first_name', None),
                     #~ last_name = user.get('last_name', None),
                     #~ status = user.get('status', None),
                     #~ last_login = user.get('last_login', None),
                     #~ #registation_date = user.get('registration_date', None),
                     #~ created_at = user.get('activation_date', None),
                     #~ invitation_date = user.get('invitation_date', None),
                     #~ invitation_accepted = user.get('invitation_accepted', None),
                     #~ backends = len(user.get('backends', {})),
                     #~ keypairs = len(user.get('keypairs', {})),
                     #~ feedback = feedback.get('submitted', False),
                     #~ number_of_servers = feedback.get('number_of_servers', 0),
                     #~ country = feedback.get('country', 'N/A'),
                     #~ number_of_people = feedback.get('number_of_people', 0),
                     #~ machines = user.get('total_machine_count', 0),
                     #~ monitored_machines = monitored_machines,
                     #~ token = "%s" % encrypt("%s:%s:%s" % (user['_id'], user['email'], timestamp), secret),
                     #~ plan_title = plan_title,
                     #~ plan_trial = plan_trial,
                     #~ plan_expiration = plan_expiration,
                     #~ total_keypairs = total_keypairs,
                     #~ total_rules = total_rules,
                     #~ )
        #~ #csvwriter.writerow([user['email'], user.get('first_name', None), user.get('last_name', None), user.get('status', None), user.get('last_login', None), user.get('activation_date', None), len(user.get('backends', {})), len(user.get('keypairs', {})), user.get('feedback', {}).get('submitted', False), user.get('number_of_servers', 0), user.get('country', 'N/A'), user.get('number_of_people', 0), user.get('total_machine_count', 0), monitored_machines, encrypt("%s:%s:%s" % (user['_id'], user['email'], timestamp), secret), hasTrial])


def update_metrics():
    """Update metrics in mongo and graphite"""
    #FIXME
    #~ try:
        #~ user_config = {}
        #~ execfile(os.getcwd() + '/settings.py',
                #~ {'Provider': Provider},
                #~ user_config)
    #~ except:
        #~ log.error('Local settings.py not available.')
        #~ raise IOError
#~
    #~ # Write fixtures
    #~ mongo_uri = user_config['MONGO_URI']
    #~ conn = MongoClient(mongo_uri)
    #~ if not conn:
        #~ print "Can't connect to mongodb"
    #~ db = conn['mist']
    #~ users = db.users
    #~ logging = db.logging
#~
    #~ all_user_count = users.count()
#~
    #~ confirmed_users = users.find({'status': 'confirmed'})
#~
    #~ logins = db.logging.find({'action': 'login'})
    #~ logouts = db.logging.find({'action': 'logout'})
#~
    #~ machines_created = db.logging.find({'action': 'create'})
    #~ machines_destroyed = db.logging.find({'action': 'destroy'})
#~
    #~ backends_added = machines_created = db.logging.find({'action': 'addBackend'})
    #~ backends_deleted = machines_created = db.logging.find({'action': 'delBackend'})
#~
    #~ active_users = 0 # users that logged in last week
    #~ seconds_in_week = 60*60*24*7
#~
    #~ backends = 0
    #~ machines = 0
    #~ monitored_machines = 0
    #~ total_rules = 0
    #~ total_keypairs = 0
    #~
    #~ for user in confirmed_users:
        #~ if time() - seconds_in_week < user.get('last_login', 0):
            #~ active_users+=1
        #~ backends += len(user['backends'])
        #~ machines += user.get('total_machine_count', 0)
#~
        #~ rules = user.get('rules')
        #~ if rules:
            #~ total_rules += len(rules)
        #~
        #~ keypairs = user.get('keypairs')
        #~ if keypairs:
            #~ total_keypairs += len(keypairs)
#~
        #~ for b in user['backends']:
            #~ for m in user['backends'][b].get('machines',{}):
                #~ if user['backends'][b]['machines'][m].get('hasMonitoring'):
                    #~ monitored_machines+=1
#~
    #~ startup_exp = "not is_admin and has_plan and not has_curr_plan_trial and has_curr_plan_startup and (not curr_plan_has_expiration or not curr_plan_expired)"
    #~ basic_exp = "not is_admin and has_plan and not has_curr_plan_trial and has_curr_plan_basic and (not curr_plan_has_expiration or not curr_plan_expired)"
    #~ enterprise_exp = "not is_admin and has_plan and not has_curr_plan_trial and has_curr_plan_enterprise and (not curr_plan_has_expiration or not curr_plan_expired)"
    #~ promo_exp = "not is_admin and has_plan and not has_curr_plan_trial and has_curr_plan_promo and (not curr_plan_has_expiration or not curr_plan_expired)"
    #~ trial_exp = "not is_admin and has_plan and has_curr_plan_trial and (not curr_plan_has_expiration or not curr_plan_expired)"
#~
    #~ metric = { 'users': users.count(),
               #~ 'confirmed_users': confirmed_users.count(),
               #~ 'active_users': active_users,
               #~ 'backends': backends,
               #~ 'backends_added': backends_added.count(),
               #~ 'backends_deleted': backends_deleted.count(),
               #~ 'machines': machines,
               #~ 'monitored_machines': monitored_machines,
               #~ 'machines_created': machines_created.count(),
               #~ 'machines_destroyed': machines_destroyed.count(),
               #~ 'logins': logins.count(),
               #~ 'logouts': logouts.count(),
               #~ 'startup_users': len(uas_main(mongo_uri, startup_exp)),
               #~ 'basic_users': len(uas_main(mongo_uri, basic_exp)),
               #~ 'enterprise_users': len(uas_main(mongo_uri, enterprise_exp)),
               #~ 'promo_users': len(uas_main(mongo_uri, promo_exp)),
               #~ 'trial_users': len(uas_main(mongo_uri, trial_exp)),
               #~ 'total_keypairs': total_keypairs,
               #~ 'total_rules': total_rules,
               #~ }
#~
    #~ print metric
    #~ # send to graphite
    #~ bulkupdate(carbonserver = 'monitoring.mist.io', carbonport = 2003, group = 'metrics', data = metric)
    #~ bulkupdate(carbonserver = 'monitoring-2.mist.io', carbonport = 2003, group = 'metrics', data = metric)
#~
    #~ metric['time'] = time()
    #~ # save to mongo
    #~ db.metrics.save(metric)
