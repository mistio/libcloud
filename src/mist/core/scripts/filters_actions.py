import requests
import json
from time import time
from pymongo import MongoClient
from datetime import datetime as dt

# email settings
from pyramid_mailer.mailer import Mailer
from pyramid_mailer.message import Message
from email.utils import formatdate
from copy import deepcopy

from mist.core.views import disable_monitoring as core_disable_monitoring
import logging

log = logging.getLogger(__name__)
try:
    user_config = {}
    execfile('settings.py', {}, user_config)
    MAILER_SETTINGS = user_config.get('MAILER_SETTINGS')
    EMAIL_FROM = user_config.get('EMAIL_FROM')
    SECRET = user_config.get('SECRET')
    MONGO_URI = user_config.get('MONGO_URI')
except:
    log.error('Local settings.py not available.')
    raise IOError

MAIL_TRIAL_EXPIRES_SUBJECT = "Your free trial expires %(when)s"
MAIL_TRIAL_EXPIRES_BODY = \
"""Hi %(who)s,

Your free trial period expires %(when)s. To continue monitoring your servers please purchase a plan.

Visit your account page to select the plan that best fits your needs at:

https://mist.io/account

Best regards,

The mist.io team

--

https://mist.io

Cloud management in your pocket
"""


"""Filters are functions that take as input a user dict
and output a boolean value.
Actions are functions that take as input a user list and act on them.
"""

##### Start metrics section #####
get_field = lambda field: lambda user: user.get(field)
get_email = lambda user: user.get('email', '')
get_last_login = lambda user: float(user.get('last_login', 0))
get_backends_len = lambda user: len(user.get('backends', {}))
def get_curr_plan(user):
    plans = user.get('plans', [])
    if plans:
        return plans[-1]
    return {}
get_plan_exp = lambda user: float(get_curr_plan(user).get('expiration', 0))
get_plan_exp_in_days = lambda user: (dt.fromtimestamp(get_plan_exp(user)) - dt.today()).days
#~ def get_plan_exp_in_days(user):
    #~ exp_dt = dt.fromtimestamp(get_plan_exp(user))
    #~ now_dt = dt.today()
    #~ delta = exp_dt - now_dt
    #~ return delta.days

METRICS = {
        'email': get_email,
        'backends_len': get_backends_len,
        'curr_plan_expiration': get_plan_exp,
        'curr_plan_expiration_days': get_plan_exp_in_days,
        'last_login': get_last_login
}

##### End metrics section #####

##### Start filters section #####

### filter constructors (return filter functions) ###

# filter by user field
has_field_test= lambda field, test: lambda user: test(user.get(field))
has_field = lambda field: has_field_test(field, bool)

# filter by machine field
def has_machine_with_field_test(field, test):
    """Constructor Function"""
    def f(user):
        """Filter function that returns True if user has any machines
        with specified field."""
        backends = user.get('backends', {})
        for backend_id in backends:
            backend = backends[backend_id]
            machines = backend.get('machines', {})
            for machine_id in machines:
                machine = machines[machine_id]
                if test(machine.get(field)):
                    return True
        return False
    return f
has_machine_with_field = lambda field: has_machine_with_field_test(field, bool)

# filter by plan field
def has_curr_plan_with_field_test(field, test):
    def f(user):
        plans = user.get('plans', [])
        if plans:
            plan = plans[-1]
            if test(plan.get(field)):
                return True
        return False
    return f
    
# logic operations on filters (constructs complex filter out of filters)
_or = lambda f, g: lambda user: f(user) or g(user)
_xor = lambda f, g: lambda user: f(user) ^ g(user)
_and = lambda f, g: lambda user: f(user) and g(user)
_not = lambda f: lambda user: not f(user)

### test functions ###
eq = lambda c: lambda x: x == c
neq = lambda c: lambda x: x != c
gt = lambda c: lambda x: x > c
gte = lambda c: lambda x: x >= c
lt = lambda c: lambda x: x < c
lte = lambda c: lambda x: x <= c

### filters ###
has_plan = has_field('plans')
has_rules = has_field('rules')
has_keypairs = has_field('keypairs')
has_backends = has_field('backends')
has_role = has_field('role')
has_customer_id = has_field('customerId')
is_admin = has_field_test('role', eq('Admin'))
has_mon = has_machine_with_field('hasMonitoring')
has_curr_plan_trial = has_curr_plan_with_field_test('isTrial', eq(True))
has_curr_plan_basic = has_curr_plan_with_field_test('title', eq('Basic'))
has_curr_plan_startup = has_curr_plan_with_field_test('title', eq('Startup'))
has_curr_plan_enterprise = has_curr_plan_with_field_test('title', eq('Enterprise'))
has_curr_plan_promo = has_curr_plan_with_field_test('title', eq('PROMO'))
curr_plan_expired = has_curr_plan_with_field_test('expiration', lte(time()))
curr_plan_has_expiration = has_curr_plan_with_field_test('expiration', bool)
curr_plan_expiration_is_string = has_curr_plan_with_field_test('expiration', lambda exp: type(exp) in [str,unicode])

FILTERS = {
        'has_feedback': has_field('feedback'),
        'has_plan': has_plan,
        'has_rules': has_rules,
        'has_keypairs': has_keypairs,
        'has_backends': has_backends,
        'has_role': has_role,
        'has_customer_id': has_customer_id,
        'is_admin': is_admin,
        'has_mon': has_mon,
        'has_curr_plan_trial': has_curr_plan_trial,
        'has_curr_plan_basic': has_curr_plan_basic,
        'has_curr_plan_startup': has_curr_plan_startup,
        'has_curr_plan_enterprise': has_curr_plan_enterprise,
        'has_curr_plan_promo': has_curr_plan_promo,
        'curr_plan_expired': curr_plan_expired,
        'curr_plan_has_expiration': curr_plan_has_expiration,
        'curr_plan_expiration_is_string': curr_plan_expiration_is_string,
        'all': lambda user: True,
        }

##### End filters section #####


##### Start actions section #####

def _get_db(mongo_uri):
    # Initialize mongo connection
    print "Connecting to mongo '%s'" % mongo_uri
    conn = MongoClient(mongo_uri)
    if not conn:
        log.error("Can't connect to mongodb.")
        raise Exception("Can't connect to mongodb.")
    db = conn['mist']
    return db

def print_users(users, mongo_uri=None):
    print "%d users found." % len(users)
    print '-'*25
    for user in users:
        print user.get('email')


def print_users_tab(users, mongo_uri=None):
    print "%d users found." % len(users)
    print '-'*25
    for user in users:
        email = user.get('email', '')
        if user.get('name'):
            name_parts = user.get('name', '').split()
            if name_parts:
                first_name = name_parts[0]
            if len(name_parts) > 1:
                last_name = name_parts[1]
        else:
            first_name = user.get('first_name', '')
            last_name = user.get('last_name', '')
        print "%s\t%s\t%s" % (email, first_name, last_name)

def set_trial(users, mongo_uri):
    db = _get_db(mongo_uri)
    t = time()
    new_plan = {'started': t,
                'title': 'Startup',
                'machine_limit': 20,
                'expiration': t + 60*60*24*7,
                'isTrial': True }

    for user in users:
        print "User: %s <%s>" % (user.get('name'), user.get('email'))
        print "    Plans (before): %s" % user.get('plans')
        if not user.get('plans'):
            user['plans'] = []
        user['plans'].append(new_plan)
        print "    Plans (after): %s" % user.get('plans')
        c = raw_input("Save edits to user in db? [Y/n]")
        if c in ['y', 'Y', '']:
            db.users.save(user, safe=True)
            print "    ... saved to db."
        else:
            print "    ... NOT saved to db."
    return users


def migrate_trial(users, mongo_uri):
    db = _get_db(mongo_uri)
    for user in users:
        print "User: %s <%s>" % (user.get('name'), user.get('email'))
        plans = user.get('plans', [])
        plans_before = deepcopy(plans)
        for plan in plans:
            if plan.get('isTrial'):
                del plan['isTrial']
                plan['promo_code'] = 'TRIAL'
        if plans != plans_before:
            print "    Plans (before): %s" % plans_before
            print "    Plans (after): %s" % plans
            c = raw_input("Save edits to user in db? [Y/n]")
            if c in ['y', 'Y', '']:
                db.users.save(user, safe=True)
                print "    ... saved to db."
            else:
                print "    ... NOT saved to db."
        if not plans and 'TRIAL' not in user.get('promo_codes', []):
            if not user.get('promo_codes'):
                user['promo_codes'] = []
            user['promo_codes'].append('TRIAL')
            c = raw_input("Assigning TRIAL promo. Save edits to user in db? [Y/n]")
            if c in ['y', 'Y', '']:
                db.users.save(user, safe=True)
                print "    ... saved to db."
            else:
                print "    ... NOT saved to db."
    return users


def migrate_trial_back(users, mongo_uri):
    db = _get_db(mongo_uri)
    trial_plan = {
        'started': time(),
        'title': 'Startup',
        'machine_limit': 20,
        'expiration': time()+60*60*24*15,
        'isTrial': True
    }
    for user in users:
        print "User: %s <%s>" % (user.get('name'), user.get('email'))
        plans = user.get('plans', [])
        
        plans_before = deepcopy(plans)
        # change trial from promo_code to flag in plan for all plans in user
        for plan in plans:
            if plan.get('promo_code') == 'TRIAL':
                del plan['promo_code']
                plan['isTrial'] = True
        if plans != plans_before:
            print "    Plans (before): %s" % plans_before
            print "    Plans (after): %s" % plans
            c = raw_input("Save edits to user in db? [Y/n]")
            if c in ['y', 'Y', '']:
                db.users.save(user, safe=True)
                print "    ... saved to db."
            else:
                print "    ... NOT saved to db."
        
        # remove TRIAL from assigned promo_codes
        if 'TRIAL' in user.get('promo_codes', []):
            print " * removing TRIAL from user promo_codes"
            user['promo_codes'].remove('TRIAL')
            if plans:
                print " WARNING: user had TRIAL promo but also has plans %s" % plans
                while True:
                    c = raw_input("Give trial? [y/n]")
                    if c in ['y', 'Y']:
                        plans.append(trial_plan)
                        user['plans'] = plans
                        db.users.save(user, safe=True)
                        print "    ... saved to db."
                    elif c in ['n', 'N']:
                        print "    ... NOT saved to db."
                    else:
                        continue
                    break
            else:
                print " * activating trial plan"
                user['plans'] = plans
                plans.append(trial_plan)
                c = raw_input("Save edits to user in db? [Y/n]")
                if c in ['y', 'Y', '']:
                    db.users.save(user, safe=True)
                    print "    ... saved to db."
                else:
                    print "    ... NOT saved to db."

        print
    return users


def trial_to_old(users, mongo_uri):
    db = _get_db(mongo_uri)
    trial_plan = {
        'started': time(),
        'title': 'Startup',
        'machine_limit': 20,
        'expiration': time()+60*60*24*15,
        'isTrial': True
    }
    for user in users:
        plans = user.get('plans')
        if not plans:
            print "User: %s <%s> - Activating trial" % (user.get('name'), user.get('email'))
            user['plans'] = []
            user['plans'].append(trial_plan)
            db.users.save(user, safe=True)
        print
    return users


def set_exp_float(users, mongo_uri):
    db = _get_db(mongo_uri)
    for user in users:
        print "User: %s <%s>" % (user.get('name'), user.get('email'))
        print "    Plans (before): %s" % user.get('plans')
        if not user.get('plans'):
            continue
        user['plans'][-1]['expiration'] = float(user['plans'][-1].get('expiration', 0))
        print "    Plans (after): %s" % user.get('plans')
        c = raw_input("Save edits to user in db? [Y/n]")
        if c in ['y', 'Y', '']:
            db.users.save(user, safe=True)
            print "    ... saved to db."
        else:
            print "    ... NOT saved to db."
    return users

def _send_email(subject, sender, recipients, body):
    mailer = Mailer.from_settings(MAILER_SETTINGS)
    extra_headers = {'Date': formatdate(),}
    message = Message(subject=subject,
                      sender=sender,
                      recipients=recipients,
                      extra_headers=extra_headers,
                      body=body)
    try:
        mailer.send_immediately(message, fail_silently=False)
    except Exception as e:
        print "An error occured while trying to send an email: %s" % e

def _send_expires_in(users, when_str):
    sender = EMAIL_FROM
    subject = MAIL_TRIAL_EXPIRES_SUBJECT

    for user in users:
        recipient = user['email']
        name = user.get('name') or user.get('first_name') or 'there'
        subject = MAIL_TRIAL_EXPIRES_SUBJECT % {'when': when_str}
        body = MAIL_TRIAL_EXPIRES_BODY % {'when': when_str, 'who': name}
        _send_email(subject, sender, [recipient,], body)

def send_expires_in_5(users, mongo_uri=None):
    return _send_expires_in(users, 'in 5 days')

def send_expires_in_1(users, mongo_uri=None):
    return _send_expires_in(users, 'tomorrow')

def send_expires_in_0(users, mongo_uri=None):
    return _send_expires_in(users, 'today')

def disable_monitoring(users, mongo_uri):
    db = _get_db(mongo_uri)
    for user in users:
        backends = user.get('backends', {})
        for backend_id in backends:
            backend = backends[backend_id]
            machines = backend.get('machines', {})
            for machine_id in machines:
                machine = machines[machine_id]
                if machine.get('hasMonitoring'):
                    print "Disabling monitoring(%s, %s, %s)" % (user.get('email'), backend_id, machine_id)
                    core_disable_monitoring(user, backend_id, machine_id, SECRET, MONGO_URI)
                    db.users.save(user, safe=True)
    return users

def assign_promo(users, mongo_uri, code):
    db = _get_db(mongo_uri)
    promo = db.promo_codes.find_one({'title': code})
    if not promo:
        raise Exception("promo_code_not_found")
    promo_users = promo.setdefault('users', [])

    for user in users:
        user_promos = user.setdefault('promo_codes', [])
        user_promos.append(code)
        promo_users.append(user.get('email', ''))
        db.users.save(user, safe=True)
    db.promo_codes.save(promo, safe=True)


def assign_CYBERMONDAY2013(users, mongo_uri):
    assign_promo(users, mongo_uri, 'CYBERMONDAY2013')


ACTIONS = {
        'print_users': print_users,
        'set_trial': set_trial,
        'send_expires_in_5': send_expires_in_5,
        'send_expires_in_1': send_expires_in_1,
        'send_expires_in_0': send_expires_in_5,
        'disable_monitoring': disable_monitoring,
        'set_exp_float': set_exp_float,
        'migrate_trial': migrate_trial,
        'migrate_trial_back': migrate_trial_back,
        'trial_to_old': trial_to_old,
        'print_users_tab': print_users_tab,
        'assign_CYBERMONDAY2013': assign_CYBERMONDAY2013,
}

##### End actions section #####
