import math
import os
import subprocess
import tempfile
import itertools 
import urlparse
import json
from email.utils import formatdate
import requests
import collections
import memcache
import stripe
from bson import json_util

from time import time, sleep
import datetime
import calendar
from hashlib import sha256
from random import getrandbits, random
from logging import getLogger

from pyramid.view import view_config
from pyramid.httpexceptions import HTTPFound
from pyramid.response import Response
from pyramid.renderers import render_to_response

from pyramid_mailer import get_mailer
from pyramid_mailer.message import Message

from pymongo import MongoClient

from libcloud.compute.providers import get_driver
from libcloud.compute.base import Node

from fabric.api import env, run, sudo

from mist.io.helpers import run_command
from mist.io.helpers import connect
from mist.io.helpers import generate_backend_id
from mist.io.helpers import generate_keypair, get_private_key, get_keypair, validate_key_pair
from mist.io.config import SUPPORTED_PROVIDERS

from mist.core.helpers import set_default_key
from mist.io.views import associate_key, disassociate_key

from mist.core.helpers import encrypt
from mist.core.helpers import decrypt
from mist.core.helpers import clear_cache
from mist.core.helpers import log_event
from mist.core.helpers import zendesk_sso

log = getLogger('mist.core')


PLANS = [
        {'title': 'Enterprise',
         'description': '100 monitored servers',
         'price': '$1599/month',
         'machine_limit': 100
        },

        {'title': 'Startup',
         'description': '20 monitored servers',
         'price': '$149/month',
         'machine_limit': 20         
        },

        {'title': 'Basic',
         'description': '5 monitored servers',
         'price': '$39/month',
         'machine_limit': 5         
        }
]

def send_email(request, subject, sender, recipients, body):
    ""
    extra_headers = {'Date': formatdate(),
                    }
    message = Message(subject=subject,
                              sender=sender,
                              recipients=recipients,
                              extra_headers=extra_headers,
                              body=body)
    try:
        request.registry['mailer'].send_immediately(message, fail_silently=False)
        return 0
    except:
        return 1


def authenticate(email, hash, timestamp, mongo_uri):
    # sleep randomly up to 99ms to protect against timing attacks
    sleep(random()/10)
    connection = MongoClient(mongo_uri)
    users = connection['mist'].users
    user = users.find_one({'email': email})
    if user and user.get('status') == 'confirmed'\
      and hash == sha256(email+':'+timestamp+':'+user.get('password')).hexdigest():
        return user
    return False


@view_config(route_name="check_auth", request_method='POST', renderer="json")
def check_auth(request):
    email = request.params.get('email', '').lower()
    password = request.params.get('password', '')
    timestamp = request.params.get('timestamp', '')
    hash_key = request.params.get('hash_key', '')

    connection = MongoClient(request.registry.settings['mongo_uri'])
    users = connection['mist'].users
    user = users.find_one({'email': email})

    if not (user and user.get('status') == 'confirmed'\
      and password == user.get('password')):
        return Response('Unauthorized', 401)

    else:
        try:
            auth_key = encrypt("%s:%s:%s" % (email, hash_key, timestamp), request.registry.settings['secret'])
        except:
            auth_key = ''

        ret = {
           'auth_key': auth_key,
           'current_plan': user_current_plan(user),
           'user_details': { 'name': str(user.get('name', '')),  'company_name': str(user.get('company_name', '')), 'country': str(user.get('country', '')), 'number_of_servers': str(user.get('number_of_servers', '')), 'number_of_people': str(user.get('number_of_people', '')) },
  
        }
        return ret

@view_config(route_name='tos', renderer='templates/tos.pt')
def tos(request):
    js_log_level = request.registry.settings['js_log_level']
    js_build = request.registry.settings['js_build']
    return {'js_build' : js_build,
            'js_log_level': js_log_level}


@view_config(route_name='privacy', renderer='templates/privacy.pt')
def privacy(request):
    js_log_level = request.registry.settings['js_log_level']
    js_build = request.registry.settings['js_build']
    return {'js_build' : js_build,
            'js_log_level': js_log_level}


@view_config(route_name='manage', renderer='templates/manage.pt')
def manage(request):
    session = request.environ['beaker.session']
    email = session.get('email',None)
    if not email:
        return Response('Unauthorized', 401)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)

    role = user.get('role', None)
    if role != 'Admin':
        return Response('Unauthorized', 401)

    js_log_level = request.registry.settings['js_log_level']
    js_build = request.registry.settings['js_build']
    return {'js_build' : js_build,
            'js_log_level': js_log_level}

@view_config(route_name='feedback', renderer='templates/account.pt')
@view_config(route_name='account', renderer='templates/account.pt')
def account(request):
    session = request.environ['beaker.session']
    email = session.get('email',None)
    if request.path.split('/')[-1] == 'feedback':
        if not email:
            return HTTPFound('/login/account/feedback', 302)
        else:
            return HTTPFound('/account#feedback', 302)
    else:
        if not email:
            return HTTPFound('/login/account', 302)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)

    js_log_level = request.registry.settings['js_log_level']
    stripe_public_api_key = request.registry.settings['stripe_public_api_key']
    js_build = request.registry.settings['js_build']
    return {'email': user.get('email'),
            'company_name': user.get('company_name', ''),
            'name': user.get('name', ''),
            'country': user.get('country', ''),
            'number_of_servers': user.get('number_of_servers', ''),
            'number_of_people': user.get('number_of_people', ''),       
            'current_plan': user_current_plan(user),
            'user_plans': user_plans(user),
            'plans': PLANS,
            'card': user.get('card', ''),
            'stripe_public_api_key': stripe_public_api_key,
            'js_build' : js_build,
            'js_log_level': js_log_level}

@view_config(route_name='card', request_method='POST', renderer='json')
def add_card(request, renderer='json'):
    session = request.environ['beaker.session']
    email = session.get('email',None)
    if not email:
        return Response('Unauthorized', 401)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)

    params = request.json_body
    stripe.api_key = request.registry.settings['stripe_secret_api_key']
    customerId = user.get('customerId','')

    if customerId:
        customer = stripe.Customer.retrieve(customerId)
        customer.card = params.get('token')
        customer.save()
        card_last4 = customer['cards']['data'][0]['last4']
        user['card'] = card_last4
        log.debug("will now save (add card)")
        users.save(user, safe=True)
        return card_last4
    else:
        return Response('Error updating your card. Contact help desk', 400)


@view_config(route_name='purchase', request_method='POST', renderer='json')
def purchase_plan(request, renderer='json'):
    session = request.environ['beaker.session']
    email = session.get('email',None)
    if not email:
        return Response('Unauthorized', 401)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)

    params = request.json_body
    stripe.api_key = request.registry.settings['stripe_secret_api_key']

    '''Check id user exists, otherwise create user'''
    customerId = user.get('customerId','')
    plan=params.get('plan', '')

    if plan not in [p.get('title') for p in PLANS]:
        return Response('Plan does not exist', 400) 

    for p in PLANS:
        if p.get('title') == plan:
            PLAN = p

    user_plans = user.get('plans', [])

    if customerId:
        '''retrieve user and update plan'''
        customer = stripe.Customer.retrieve(customerId)
        customer.update_subscription(
            plan=plan,
            card = params.get('token')
        )
    else:
        '''create user'''
        customer = stripe.Customer.create(
            description = session['email'],
            email = session['email'],
            card = params.get('token'),
            plan = plan
        )
        user['customerId'] = customer.id

    user['card'] = customer['cards']['data'][0]['last4']

    new_plan = {'started': time(), 'title': plan, 'machine_limit': PLAN.get('machine_limit'), 'expiration': add_months(1) }
    user_plans.append(new_plan)
    user['plans'] = user_plans
    log.debug("will now save (purchase plan)")
    users.save(user, safe=True)
    return new_plan

@view_config(route_name='account', request_method='POST', renderer='json')
def update_user_settings(request, renderer='json'):
    """User related actions
       Edit name, company name. 
       Update password
    """
    mongo_uri = request.registry.settings['mongo_uri']
    connection = MongoClient(mongo_uri)
    db = connection['mist']
    users = db.users
    session = request.environ['beaker.session']
    email = session.get('email', None)
    try:
        params = request.json_body
    except:
        params = request.params
    if email:
        user = users.find_one({'email': session['email']})
    else:
        auth_key = params.get('auth_key', '')
        try:
            (email, hash, timestamp) = decrypt(auth_key, request.registry.settings['secret']).split(':')
        except TypeError:
            return Response('Unauthorized', 401)
        user = authenticate(email, hash, timestamp, mongo_uri)

    if not user:
        return Response('Unauthorized', 401)

    stripe.api_key = request.registry.settings['stripe_secret_api_key']

    action = params.get('action', '')
    if action not in ['get_trial', 'update_details', 'update_password', 'cancel_plan']:
        return Response('Unauthorized', 401)

    if action == 'get_trial':
        plan = params.get('plan', None)

        if plan not in [p.get('title') for p in PLANS]:
            return Response('Plan does not exist', 400) 

        for p in PLANS:
            if p.get('title') == plan:
                PLAN = p
        user_plans = user.get('plans', [])

        if not plan:
            return Response('No plan selected', 400)
        if plan not in [p.get('title') for p in PLANS]:
            return Response('Plan does not exist', 400)

        if not len(user_plans):
            new_plan = {'started': time(), 'title': plan, 'machine_limit': PLAN.get('machine_limit'), 'expiration': add_months(1) }
            user_plans.append(new_plan)
            user['plans'] = user_plans
            user['name'] = params.get('name', '')
            user['company_name'] = params.get('company_name', '')
            user['country'] = params.get('country', '')
            user['number_of_servers'] = params.get('number_of_servers', '')      
            user['number_of_people'] = params.get('number_of_people', '')                                                                              
            log.debug("will now save (plans)")
            users.save(user, safe=True)
            return new_plan
        else:
            return Response('You are not eligible for a free trial: Please purchase a plan', 400)

    if action == 'cancel_plan':
        user_plans = user.get('plans', [])
        customerId = user.get('customerId','')
        if customerId:
            try:
                cu = stripe.Customer.retrieve(customerId)
                cu.cancel_subscription()
            except:
                pass
        user_plans[-1]['expiration'] = time()
        user['plans'] = user_plans
        log.debug("will now save (plans)")
        users.save(user, safe=True)

    if action == 'update_details':
        user['name'] = params.get('name', '')
        user['company_name'] = params.get('company_name', '')
        user['country'] = params.get('country', '')
        user['number_of_servers'] = params.get('number_of_servers', '')
        user['number_of_people'] = params.get('number_of_people', '')
        user['features_liked'] = params.get('features_liked', '')
        user['features_improve'] = params.get('features_improve', '')
        user['features_implement'] = params.get('features_implement', '')

        log.debug("will now save (plans)")
        users.save(user, safe=True)

    if action == 'update_password':
        current_password = params.get('current_password', '')
        password = params.get('password', '')
        if not current_password or user['password'] != sha256(current_password).hexdigest():
            return Response('Wrong current password', 401)
        if not password:
            return Response('Password can not be blank', 400)
        else:
            user['password'] = sha256(params.get('password', '')).hexdigest()
            log.debug("will now save (plans)")
            users.save(user, safe=True)

    return {}


def user_current_plan(user):
    """Returns the current user plan
       Returns None if no plan, if the plan has expired return plan with has_expired True
       user['plans'] = [
            {'started': '1377254983.631501', 'title': 'Basic', 'expiration': '1377254983.731501'},
            {'started': '1377254993', 'title': 'Startup'}
       ]
    """

    plans = user.get('plans', [])

    customerId = user.get('customerId','')
    if plans:
        #get the latest plan, check if it has expired and return
        current_plan = plans[-1]
        expiration = float(current_plan.get('expiration', 0))
        if not expiration or expiration < time():
            current_plan['has_expired'] = 'True'
        if current_plan['title'] == 'Startup' and not customerId:
            current_plan['isTrial'] = 'True'
        #return str rather than unicode strings, for the sake of js
        return dict(map(dict_convert, current_plan.iteritems()))
    return {}

def user_plans(user):
    """Returns all user plans, existing and expired, for accounting on the accounts page
    """
    plans = user.get('plans', [])
    user_plans = []
    for p in plans:
        title = p.get('title')
        if p.get('started', 0):
            action = 'started'
            action_time = datetime.date.fromtimestamp(float(p.get('started'))).isoformat()
            plan = {'Action': action, 'title': title, 'time': action_time}
            user_plans.append(dict(map(dict_convert, plan.iteritems())))
            #return str rather than unicode strings, for the sake of js  
        if p.get('expiration', 0):
            if p.get('expiration') < time():
                action = 'expired'        
            else:
                action = 'will expire'                               
            action_time = datetime.date.fromtimestamp(float(p.get('expiration'))).isoformat()
            plan = {'Action': action, 'title': title, 'time': action_time}
            user_plans.append(dict(map(dict_convert, plan.iteritems())))
    return user_plans          


def dict_convert(data):    
    "convert unicode values/keys to str"
    if isinstance(data, basestring):
        return str(data)
    elif isinstance(data, collections.Mapping):
        return dict(map(dict_convert, data.iteritems()))
    elif isinstance(data, collections.Iterable):
        return type(data)(map(dict_convert, data))
    else:
        return data
    
@view_config(route_name='invitation', request_method='POST', renderer='json')
def invite(request):
    session = request.environ['beaker.session']
    email = session.get('email', None)
    if not email:
        return Response('Unauthorized', 401)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)

    role = user.get('role', None)
    if role != 'Admin':
        return Response('Unauthorized', 401)


    emails = request.json_body.get('emails', '').split('\n')

    #SOS: This needs a \n separated list with email, in order to work!
    subject = request.registry.settings['invitation_email_subject']
    sender = request.registry.settings['email_from']

    for email in emails:
        #TODO: regex check this is email indeed
        email = email.replace(' ','')
        if not email:
            continue
        user = users.find_one({'email': email})
        activation_key = hex(getrandbits(255))[2:-1]
        if user:
            #status can be pending, confirmed
            status = user.get('status', None)
            password = user.get('password', None)
            invited = user.get('invitation_date', False)
            last_login = user.get('last_login', False)
            if last_login:
                log.warn('user %s already logged in. Skipping invitation' % email)
                continue
            if invited: #FIXME: what to do about already invited users?
                log.warn('invitation email already sent for user %s. Skipping' % email)
                continue

            user['invitation_date'] = time()
            user['activation_key'] = activation_key
            log.debug("will now save (plans)")
            users.save(user, safe=True)

        else:
            log.debug("will now save (plans)")
            users.save({'email': email,
                        'backends': {},
                        'keypairs': {},
                        'role': '',
                        'activation_key': activation_key,
                        'registration_date': time(),
                        'invitation_date': time(),
                        'status': 'pending'}, safe=True)

        body = request.registry.settings['invitation_email_body']
        our_url = request['HTTP_REFERER'].replace('manage','')
        body = body % (email, our_url, activation_key, our_url)
        send_email(request, subject, sender, [email], body)

    return {}


@view_config(route_name='users', renderer='json')
def users(request):
    session = request.environ['beaker.session']
    email = session.get('email',None)
    if not email:
        return Response('Unauthorized', 401)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)

    role = user.get('role', None)
    if role != 'Admin':
        return Response('Unauthorized', 401)

    ret = []
    for user in users.find({}).sort('activation_date',-1):
        backends = user.get('backends', {})
        backend_ret = []
        for backend_id in backends:
            backend = backends[backend_id]
            backend_ret.append({'id': backend_id,
                        'title': backend.get('title', backend_id),
                        'provider': backend['provider'],
                        'poll_interval': backend.get('poll_interval', 10000),
                        'state': 'wait',
                        # for Provider.RACKSPACE_FIRST_GEN
                        'region': backend.get('region', None),
                        # for Provider.RACKSPACE (the new Nova provider)
                        'datacenter': backend.get('datacenter', None),
                        'enabled': backend.get('enabled', True),
                        'machine_count': backend.get('machine_count', None),
                         })

        ret.append({'_id': str(user['_id']),
                    'email': user.get('email', None),
                    'password': user.get('password', None),
                    'total_machine_count': user.get('total_machine_count', None),
                    'activation_date': user.get('activation_date', None),
                    'registration_date': user.get('registration_date', None),
                    'invitation_date': user.get('invitation_date', None),
                    'invitation_accepted': user.get('invitation_accepted', None),
                    'activation_key': user.get('activation_key', None),
                    'last_login': user.get('last_login', None),
                    'plan': user_current_plan(user),
                    'plans': user_plans(user),
                    'status': user.get('status', None),                    
                    'role': user.get('role', None),
                    'backends': backend_ret,
                    'keypairs': len(user.get('keypairs', {}))
                   })

    return ret


@view_config(route_name='metrics', renderer='json')
def metrics(request):
    session = request.environ['beaker.session']
    email = session.get('email',None)
    if not email:
        return Response('Unauthorized', 401)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)

    role = user.get('role', None)
    if role != 'Admin':
        return Response('Unauthorized', 401)

    ret = []

    ret.append({'all users': users.count()})
    confirmed_users = users.find({'status': 'confirmed'})
    confirmed_users = [user for user in confirmed_users if user.get('password', None)]
    weektime = 60*60*24*7
    active_users = [user for user in confirmed_users if time() - weektime < user.get('last_login', 0)]

    keypairs = 0
    backends = 0
    number_of_machines = 0
    for user in confirmed_users:
        keypairs += len(user.get('keypairs', {}))
        backends += len(user.get('backends', {}))
        user_backends = user.get('backends', {})
        for user_backend in user_backends:
            number_of_machines += user_backends[user_backend].get('number_of_machines', 0)

    #TODO: make queries in mongo where possible (map-reduce)
    ret.append({'confirmed users': len(confirmed_users)})
    ret.append({'active users': len(active_users)})
    ret.append({'backends': backends})
    ret.append({'keypairs': keypairs})
    ret.append({'machines': number_of_machines})
    ret.append({'monitored machines': 'TODO'}) #query mongo for number of monitored machines
    ret.append({'users with monitored machines': 'TODO'}) #query mongo for users with monitored machines

    logging = db.logging

    logging.save({'time': time(),
                    'metrics': ret,
                 })

    return ret


@view_config(route_name='user_actions', request_method='DELETE', renderer='json')
def delete_user(request, renderer='json'):
    "delete a user, only for admins"
    session = request.environ['beaker.session']
    email = session.get('email',None)
    if not email:
        return Response('Unauthorized', 401)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)

    role = user.get('role', None)
    if role != 'Admin':
        return Response('Unauthorized', 401)

    #find user to delete
    delete_user = users.find_one({'email': request.matchdict['user']})
    if not delete_user:
        return Response('NotFound', 404)

    try:
        users.remove({'email': request.matchdict['user']})
    except:
        pass
        #TODO: what happened here


    return Response('OK', 200)


@view_config(route_name='user_actions', request_method='POST', renderer='json')
def update_user(request, renderer='json'):
    """Perform user related actions, only for admins.
       Currently supports change status, from pending to confirmed and vice versa,
       grant/prohibit admin role
    """
    session = request.environ['beaker.session']
    email = session.get('email',None)
    if not email:
        return Response('Unauthorized', 401)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)

    role = user.get('role', None)
    if role != 'Admin':
        return Response('Unauthorized', 401)

    #find user to update
    update_user = users.find_one({'email': request.matchdict['user']})
    if not update_user:
        return Response('NotFound', 404)

    params = request.params
    action = params.get('action', '')               
    change_status = params.get('change_status', '')
    grant_admin = params.get('grant_admin', '')

    #assign promo code
    if action == 'assign_promo_code':
        promo_code = params.get('promo_code', '')
        if not promo_code:
            return Response('No Promo code', 400) 
            
        promo_codes = db.promo_codes
        promo_code_dict = promo_codes.find_one({'promo_code': promo_code})
                    
        if not promo_code_dict:
            return Response('Invalid promo code', 400)        

        if int(promo_code_dict.get('users', 0)) <= 0:
            return Response('Promo code has already been used!', 400)                

        expiration = int(promo_code_dict.get('expiration', 0))
        if time() > expiration:
            return Response('Promo code has expired!', 400)       
                       
        duration = int(promo_code_dict.get('duration'))
        machine_limit = int(promo_code_dict.get('machine_limit'))

        promo_code_plan = {'started': time(), 'title': 'PROMO', \
                'expiration': add_months(duration) , 'promo_code': promo_code, 'machine_limit': machine_limit}

        #save promo code users on the promo code
        promo_code_dict['users'] = int(promo_code_dict['users']) -1
        promo_codes.save(promo_code_dict, safe=True)
        
        update_user_plans = update_user.get('plans', [])
        update_user_plans.append(promo_code_plan)
        update_user['plans'] = update_user_plans
        log.debug("will now save (promo)")
        users.save(update_user, safe=True)
        ret =  {'plan': promo_code_plan, 'plans': user_plans(update_user)}            
        return ret
                       
    #change status
    if change_status and change_status in ['pending', 'confirmed']:
        if update_user.get('status', '') == 'pending':
            update_user['activation_date'] = time()
        update_user['status'] = change_status
        log.debug("will now save (status)")
        users.save(update_user)

    #make or revent admin role
    if grant_admin and grant_admin in ["0","1"]:
        if grant_admin == "1":
            update_user['role'] = 'Admin'
        elif grant_admin == "0":
            update_user['role'] = ''
        log.debug("will now save (make or revert)")
        users.save(update_user)

    return Response('OK', 200)


@view_config(route_name='promo_code', request_method='POST', renderer='json')
def add_promo_code(request):
    "add promo code, for admins through the manage interface"
    session = request.environ['beaker.session']
    email = session.get('email', None)
    if not email:
        return Response('Unauthorized', 401)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)

    role = user.get('role', None)
    if role != 'Admin':
        return Response('Unauthorized', 401)

    params = request.json_body       
    try:
        promo_code = params.get('promo_code', '')
        machine_limit = int(params.get('machine_limit', 1))
        expiration = int(params.get('expiration', 1))
        duration = int(params.get('duration', 1))
        number_of_users = int(params.get('users', 1))
    except:
        return Response('Make sure the parameters are valid', 503)
        
    promo_code_dict = {'promo_code': promo_code, 'title': 'PROMO', 'machine_limit': machine_limit, \
        'expiration': add_months(expiration), 'duration': duration, 'users': number_of_users
    }

    promo_codes = db.promo_codes
    promo_codes.save(promo_code_dict, safe=True)

    ret = {'_id': str(promo_code_dict['_id']),
            'promo_code': promo_code,
            'machine_limit': machine_limit,
            'expiration': datetime.date.fromtimestamp(float(add_months(expiration))).isoformat(),                    
            'duration': duration,
            'users': number_of_users                                                         
    }
    return ret

@view_config(route_name='promo_code', request_method='GET', renderer='json')
def promo_codes(request):
    "return all promo codes, used in the admin's manage"
    session = request.environ['beaker.session']
    email = session.get('email',None)
    if not email:
        return Response('Unauthorized', 401)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)

    role = user.get('role', None)
    if role != 'Admin':
        return Response('Unauthorized', 401)

    promo_codes = db.promo_codes
    ret = []
    for promo_code in promo_codes.find({}):
        ret.append({'_id': str(promo_code['_id']),
                    'promo_code': promo_code.get('promo_code', ''),
                    'machine_limit': promo_code.get('machine_limit', ''),                    
                    'expiration': datetime.date.fromtimestamp(float(promo_code.get('expiration', '0'))).isoformat(),                    
                    'duration': promo_code.get('duration', ''),
                    'users': promo_code.get('users', '')                                                            
                   })
    return ret

@view_config(route_name='home', renderer='templates/home.pt')
def home(request):
    session = request.environ['beaker.session']

    # Check to see if a value is in the session
    logged_in = 'email' in session

    if not logged_in:
        return {'project' : 'mist.core'}
    
    email = session['email']
    connection = MongoClient(request.registry.settings['mongo_uri'])
    users = connection['mist'].users
    user = users.find_one({'email': session['email']})
    
    if not user:
        return {'project' : 'mist.core'}

    session['backends'] = user['backends']
    session['keypairs'] = user['keypairs']
    session['current_plan'] = user_current_plan(user)
    session.save()

    core_uri = request.registry.settings['core_uri']
    auth = request.registry.settings.get('auth', 0)
    js_build = request.registry.settings['js_build']
    js_log_level = request.registry.settings['js_log_level']

    log.warn('rendering mist.io home.pt template')
    
    return render_to_response('../../mist.io/src/mist/io/templates/home.pt',
                              {'project': 'mist.io',
                               'session': True,
                               'email': email,
                               'supported_providers': SUPPORTED_PROVIDERS,
                               'core_uri': core_uri,
                               'auth': auth,
                               'js_build': js_build,
                               'js_log_level': js_log_level},
                              request = request)


@view_config(route_name='backends', request_method='GET', renderer='json')
def list_backends(request):
    """Gets the available backends.

    .. note:: Currently, this is only used by the backend controller in js.

    """
    session = request.environ['beaker.session']
    email = session['email']
    connection = MongoClient(request.registry.settings['mongo_uri'])
    users = connection['mist'].users
    user = users.find_one({'email': session['email']})
    
    if not user:
        return Response('Unauthorized', 401)
    
    backends = user['backends']
    
    ret = []
    for backend_id in backends:
        backend = backends[backend_id]
        ret.append({'id': backend_id,
                    'apikey': backend.get('apikey', None),
                    'title': backend.get('title', backend['provider']),
                    'provider': backend['provider'],
                    'poll_interval': backend.get('poll_interval', 10000),
                    'state': 'wait',
                    # for Provider.RACKSPACE_FIRST_GEN
                    'region': backend.get('region', None),
                    # for Provider.RACKSPACE (the new Nova provider)
                    'datacenter': backend.get('datacenter', None),
                    'enabled': backend.get('enabled', True),
                     })

    return ret

@view_config(route_name='login', request_method='POST', renderer='json')
@view_config(route_name='login_service', request_method='POST', renderer='json')
@view_config(route_name='login_feedback', request_method='POST', renderer='json')
def login(request):
    session = request.environ['beaker.session']
    email = request.params.get('email', '').lower()
    password = sha256(request.params.get('password', '')).hexdigest()

    connection = MongoClient(request.registry.settings['mongo_uri'])
    users = connection['mist'].users
    user = users.find_one({'email': email})

    if not (user and user.get('status') == 'confirmed'\
      and password == user.get('password')):
        session['statusmessage'] = 'Unauthorized'
        return Response('Unauthorized', 401)

    if request.registry.settings['invite_only'] and not \
        user.get('invitation_date', False) and user.get('role','') != 'Admin':
        session['statusmessage'] = 'Wait for an invitation :)'
        return Response('Unauthorized', 401)

    # fix keypairs keyerror
    if user.get('keypairs', False) == False:
        user['keypairs'] = {}

    session['email'] = email
    session['backends'] = user['backends']
    session['keypairs'] = user['keypairs']
    session['current_plan'] = user_current_plan(user)
    session.save()

    user['last_login'] = time()
    log.debug("will now save (login)")
    users.save(user, safe=True)

    log_event(request, action='login')

    # Notify when someone logs in
    if request.registry.settings['notification_level'] > 0:
        subject = 'Someone logged in!'
        sender = request.registry.settings['email_from']
        body = 'Someone has just logged in using our credentials. Is it you?'
        message = Message(subject=subject,
                          sender=sender,
                          recipients=["we@mist.io"],
                          body=body)
        #request.registry['mailer'].send_immediately(message,
        #                                            fail_silently=True)

    service = request.matchdict.get('service') or request.params.get('service') or ''
    return_to = request.params.get('return_to', '')
    redirect = ''
    if service.lower() == 'zendesk':
        redirect = zendesk_sso(user, return_to)
    elif service.lower() == 'account':
        redirect = '/account'
    if return_to == '/account#feedback':
        redirect = return_to
    return {'auth': True, 'redirect': redirect}

@view_config(route_name='login', request_method='GET')
@view_config(route_name='login_service', request_method='GET')
@view_config(route_name='login_feedback', request_method='GET')
def login_get(request):
    service = request.matchdict.get('service', '')
    return_to = request.params.get('return_to', '')
    session = request.environ['beaker.session']
    if not 'email' in session:
        if request.path.split('/')[-1] == 'feedback':
            return_to = '/account#feedback'
        return render_to_response('templates/home.pt', 
            {'login': True, 'service':service, 'return_to':return_to}, 
            request = request)
    connection = MongoClient(request.registry.settings['mongo_uri'])
    users = connection['mist'].users
    user = users.find_one({'email': session['email']})
    if service.lower() == 'zendesk':
        return HTTPFound(zendesk_sso(user, return_to), 302)
    if request.path.split('/')[-1] == 'feedback':
        return HTTPFound('/account#feedback', 302)
    return HTTPFound('/', 302)
        
@view_config(route_name='logout')
def logout(request):
    session = request.environ['beaker.session']
    log_event(request, action='logout')
    session.delete()
    return HTTPFound('/', 302)


@view_config(route_name='register', request_method='POST')
def register(request):
    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']    
    email = request.params.get('email', '').lower()
    promo_code = request.params.get('promo_code', '')
    banned = request.registry.settings['banned_email_providers']
    if email.split('@')[1] in banned:
        return Response('Email provider is banned', 400)

    if promo_code:
        promo_codes = db.promo_codes
        promo_code_dict = promo_codes.find_one({'promo_code': promo_code})
        if not promo_code_dict:
            return Response('Invalid promo code', 400)        

        if int(promo_code_dict.get('users', 0)) <= 0:
            return Response('Promo code has already been used!', 400)                

        expiration = int(promo_code_dict.get('expiration', 0))
        if time() > expiration:
            return Response('Promo code has expired!', 400)                


    users = db.users
    user = users.find_one({'email': email})
    activation_key = hex(getrandbits(255))[2:-1]
    if not user:
        log.debug("will now save (register)")
        users.save({'email': email,
                    'backends': {},
                    'keypairs': {},
                    'activation_key': activation_key,
                    'registration_date': time(),
                    'status': 'pending'})
        if promo_code:     
            duration = int(promo_code_dict.get('duration', 1))
            machine_limit = int(promo_code_dict.get('machine_limit', 1))                

            promo_code_plan = {'started': time(), 'title': 'PROMO', \
                    'expiration': add_months(duration) , 'promo_code': promo_code, 'machine_limit': machine_limit}

            user = users.find_one({'activation_key': activation_key})                   
            user['plans'] = [promo_code_plan]
            log.debug("will now save (register)")
            users.save(user, safe=True)

            #save promo code users on the promo code
            promo_code_dict['users'] = int(promo_code_dict['users']) -1
            promo_codes.save(promo_code_dict, safe=True)

                    
    elif user['status'] == 'pending':
        activation_key = user['activation_key']
    else:
        activation_key = None

    ip_addr = request.get('HTTP_X_REAL_IP', None ) or \
        request.get('HTTP_X_FORWARDED_FOR', None ) or \
        request.get('REMOTE_ADDR','0.0.0.0')
    subject = request.registry.settings['confirmation_email_subject']
    sender = request.registry.settings['email_from']
    extra_headers = {'Date': formatdate()}

    if activation_key:
        body = request.registry.settings['confirmation_email_body']
        user = users.find_one({'activation_key': activation_key})
        user['status'] = 'pending'
        user['invitation_date'] = time()
        log.debug("will now save (register)")
        users.save(user, safe=True)
        message = Message(subject=subject,
              sender=sender,
              extra_headers=extra_headers,
              recipients=[email],
              body=body % (email, request['HTTP_REFERER'], activation_key, ip_addr, request['HTTP_REFERER']))
        
        try:
            request.registry['mailer'].send_immediately(message, fail_silently=False)
        except:
            log.error('Failed to send registration mail to %s' % email)
            return Response('Service Unavailable', 503)

        return Response('OK', 200)

    return Response('Found', 302)


@view_config(route_name='confirm', request_method='GET')
def confirm(request):
    key = request.params.get('key', '')
    if key:
        connection = MongoClient(request.registry.settings['mongo_uri'])
        users = connection['mist'].users
        user = users.find_one({'activation_key': key})

        if not user:
            return HTTPFound('/#badkey', 301)

        # user should be either in pending state, or confirmed and invited but not accepted the invitation
        if user.get('status') == 'pending' or \
            (user.get('invitation_date', False) and \
             not user.get('invitation_accepted', False)) \
            or user.get('invitation_accepted', False) and not user.get('password', None):

            user['status'] = 'confirmed'
            user['activation_date'] = time()

            if request.registry.settings['invite_only'] and not user.get('invitation_date', False):
                ret = HTTPFound('/#thankyou', 301)
            else:
                token = hex(getrandbits(255))[2:-1]
                key = encrypt("%s:%s" % (token, user['email']), request.registry.settings['secret'])
                user['password_set_token'] = token
                user['password_set_token_created'] = time()
                user['invitation_accepted'] = time()
                user['last_login'] = time()                
                ret = HTTPFound('/set_password?key=%s' % key, 301)

            log.debug("will now save (register)")
            users.save(user, safe=True)

            body = """one step closer to world domination!\n%s/%s confirmed""" \
                    % (users.find({'status':'confirmed'}).count(),
                       users.find().count())

            sender = request.registry.settings['email_from']
            extra_headers = {'Date': formatdate()}
            message = Message(subject='[mist.io] new user: %s' % user['email'],
                              sender=sender,
                              extra_headers=extra_headers,
                              recipients=["we@mist.io"],
                              body=body)
            try:
                request.registry['mailer'].send_immediately(message, fail_silently=False)
            except:
                log.error('Failed to send email to we@mist.io about %s' % user)

            return ret
        else :
            return HTTPFound('/#alreadyconfirmed', 301)


@view_config(route_name='forgot_password', request_method='POST')
def forgot_password(request):
    "User visits password forgot form and submits his email"
    email = request.params.get('email', '')

    if not email:
        return Response('Bad Request', 400)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    users = connection['mist'].users
    user = users.find_one({'email': email})

    if not user:
        return Response('Bad Request', 400)

    status = user.get('status', None)
    if status != 'confirmed':
        return Response('Method Not Allowed', 405)

    token = hex(getrandbits(255))[2:-1]
    key = encrypt("%s:%s" % (token, email), request.registry.settings['secret'])
    user['password_reset_token'] = token
    user['password_reset_token_created'] = time()
    ip_addr = request.get('HTTP_X_REAL_IP', None ) or \
        request.get('HTTP_X_FORWARDED_FOR', None ) or \
        request.get('REMOTE_ADDR','0.0.0.0')

    user['password_reset_token_ip_addr'] = ip_addr
    log.debug("will now save (forgot)")
    users.save(user, safe=True)

    subject = request.registry.settings['reset_password_email_subject']
    sender = request.registry.settings['email_from']
    body = request.registry.settings['reset_password_email_body']
    body=body % (email, request['HTTP_REFERER'], key, ip_addr, request['HTTP_REFERER'])
    send_email(request, subject, sender, [email], body)

    return Response('OK', 200)


@view_config(route_name='reset_password', request_method='GET', renderer='templates/home.pt')
def reset_password_get(request):
    "User visits password reset page"
    key = request.params.get('key', '')

    (token, email) = decrypt(key, request.registry.settings['secret']).split(':')

    if not email:
        return Response('Bad Request', 400)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    users = connection['mist'].users
    user = users.find_one({'email': email})

    if not user:
        return Response('Bad Request', 400)

    status = user.get('status', None)
    token_created = user.get('password_reset_token_created', 0)

    if status != 'confirmed':
        # this shouldn't ever happen, but still...
        return Response('Method not Allowed', 405)

    if token != user.get('password_reset_token', None):
        return Response('Bad Request', 400)

    try:
        if time() - request.registry.settings['reset_password_expiration_time'] > token_created:
            return Response('Gone', 410)
    except:
        return Response('Bad Request', 400)

    return {'pw_reset': True}


@view_config(route_name='reset_password', request_method='POST')
def reset_password_post(request):
    "User visits password reset form and submits new password"
    key = request.params.get('key', '')

    (token, email) = decrypt(key, request.registry.settings['secret']).split(':')

    if not email:
        return Response('Bad Request', 400)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    users = connection['mist'].users
    user = users.find_one({'email': email})

    if not user:
        return Response('Bad Request', 400)

    status = user.get('status', None)
    token_created = user.get('password_reset_token_created', 0)

    if status != 'confirmed':
        # this shouldn't ever happen, but still...
        return Response('Method not Allowed', 405)

    if token != user.get('password_reset_token', None):
        return Response('Bad Request', 400)

    try:
        if time() - request.registry.settings['reset_password_expiration_time'] > token_created:
            return Response('Gone', 410)
    except:
        return Response('Bad Request', 400)

    #change password
    password = request.params.get('password', '')
    password_confirm = request.params.get('password_confirm', '')

    if not password or password != password_confirm:
        return Response('Bad Request', 400)

    user['password'] = sha256(password).hexdigest()
    user['password_reset_token_created'] = 0
    log.debug("will now save (change pw)")
    users.save(user, safe=True)
    return Response('OK', 200)


@view_config(route_name='set_password', request_method='GET', renderer='templates/home.pt')
def set_password_get(request):
    "User visits confirm link and gets to the password set page"

    key = request.params.get('key', '')

    (token, email) = decrypt(key, request.registry.settings['secret']).split(':')

    if not email:
        return Response('Bad Request', 400)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    users = connection['mist'].users
    user = users.find_one({'email': email})

    if not user:
        return Response('Bad Request', 400)

    status = user.get('status', None)
    token_created = user.get('password_set_token_created', 0)

    if status != 'confirmed':
        # this shouldn't ever happen, but still...
        return Response('Method not Allowed', 405)

    if token != user.get('password_set_token', None):
        return Response('Bad Request', 400)

    try:
        if time() - request.registry.settings['reset_password_expiration_time'] > token_created:
            return Response('Gone', 410)
    except:
        return Response('Bad Request', 400)

    return {'pw_set': True}


@view_config(route_name='set_password', request_method='POST')
def set_password_post(request):
    "User visits password set form and submits password"
    key = request.params.get('key', '')

    (token, email) = decrypt(key, request.registry.settings['secret']).split(':')

    if not email:
        return Response('Bad Request', 400)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    users = connection['mist'].users
    user = users.find_one({'email': email})

    if not user:
        return Response('Bad Request', 400)

    status = user.get('status', None)
    token_created = user.get('password_set_token_created', 0)

    if status != 'confirmed':
        # this shouldn't ever happen, but still...
        return Response('Method not Allowed', 405)

    if token != user.get('password_set_token', None):
        return Response('Bad Request', 400)

    try:
        if time() - request.registry.settings['reset_password_expiration_time'] > token_created:
            return Response('Gone', 410)
    except:
        return Response('Bad Request', 400)

    #set password
    password = request.params.get('password', '')
    password_confirm = request.params.get('password_confirm', '')

    if not password or password != password_confirm:
        return Response('Bad Request', 400)

    user['password'] = sha256(password).hexdigest()
    user['password_set_token_created'] = 0
    # fix keypairs keyerror
    if user.get('keypairs', False) == False:
        user['keypairs'] = {}

    log.debug("will now save (pw)")
    users.save(user, safe=True)

    session = request.environ['beaker.session']
    session['email'] = email
    session['backends'] = user['backends']
    session['keypairs'] = user.get('keypairs', {})
    session.save()

    return Response('OK', 200)


@view_config(route_name='backends', request_method='POST', renderer='json')
def add_backend(request, renderer='json'):
    """Adds a new backend.
    
    """
    try:
        backends = request.environ['beaker.session']['backends']
    except:
        backends = request.registry.settings['backends']
        
    session = request.environ['beaker.session']
    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})

    if not user:
        return Response('Unauthorized', 401)

    params = request.json_body
    title = params.get('title', '0')
    provider = params.get('provider', '0')
    apikey = params.get('apikey', '')
    apisecret = params.get('apisecret', '')
    apiurl = params.get('apiurl', '')
    tenant_name = params.get('tenant_name', '')
    
    if apisecret == 'getsecretfromdb':
        for backend_id in backends:
            backend = backends[backend_id]
            if backend.get('apikey', None) == apikey:
                apisecret = backend.get('apisecret', None)
                
    region = ''
    if not provider.__class__ is int and ':' in provider:
        region = provider.split(':')[1]
        provider = provider.split(':')[0]

    if not provider or not apikey or not apisecret:
        return Response('Invalid backend data', 400)

    #The rationale behind this sha is that we need to make sure that no user
    #will create a duplicate account with a different e-mail using the same
    #provider credentials.
    backend_id = generate_backend_id(provider, region, apikey)
    
    if backend_id in backends:
        return Response('Backend exists', 409)
    
    backend = {'title': title,
               'provider': provider,
               'apikey': apikey,
               'apisecret': apisecret,
               'apiurl': apiurl,
               'tenant_name': tenant_name,
               'region': region,
               'poll_interval': request.registry.settings['default_poll_interval'],
               'enabled': True,
              }

    user['backends'][backend_id] = backend
    log.debug("will now save (add backend)")
    users.save(user, safe=True)

    session['backends'] = user['backends']
    session.save()
    ret = {'index'        : len(user['backends']) - 1,
           'id'           : backend_id,
           'title'        : backend['title'],
           'provider'     : backend['provider'],
           'apikey'       : apikey,
           'poll_interval': backend['poll_interval'],
           'status'       : 'off',
           'enabled'      : True,
          }

    log_event(request, action='addBackend', backendId=backend_id)
    return ret


@view_config(route_name='backend_action', request_method='DELETE', renderer='json')
def delete_backend(request, renderer='json'):
    session = request.environ['beaker.session']
    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)

    backend_id = request.matchdict['backend']
    backends = user.get('backends', None)

    if not backends or not backend_id:
        return Response('Bad Request', 400)

    if backend_id in backends:
        del backends[backend_id]

    session['backends'] = user['backends']
    session.save()

    log.debug("will now save (delete backend)")
    users.save(user, safe=True)

    log_event(request, action='delBackend', backendId=request.matchdict['backend'])
    return Response('OK', 200)


@view_config(route_name='backend_action', request_method='POST', request_param="action=toggle", renderer='json')
def toggle_backend(request):
    session = request.environ['beaker.session']
    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)
    
    backend_id = request.matchdict['backend']
    backends = user.get('backends', None)

    if not backends or not backend_id:
        return Response('Bad Request', 400)

    if not backend_id in backends:
        log.error('backend_id: %s' % backend_id)
        return Response('Bad Request', 400)
    
    state = backends[backend_id]['enabled']
    user['backends'][backend_id]['enabled'] = not state
    session['backends'][backend_id]['enabled'] = not state
    
    session.save()
    users.save(user, safe=True)
    
    return {'state': not state,}


#@view_config(route_name='backends', request_method='GET', renderer='json')
#def list_backends(request):
#    """Gets the available backends.
#
#    .. note:: Currently, this is only used by the backends controller in js.
#    """
#    from mist.io.views import list_backends
#    return list_backends(request)


@view_config(route_name='keys', request_method='GET', renderer='json')
def list_keys(request):
    """List keys.

    It is the same as the respective mist.io view. Need to import it from
    there because mist.core handles this route now, but the code is exactly
    the same.

    """
    from mist.io.views import list_keys as list_keys_io

    ret = list_keys_io(request)

    return ret


@view_config(route_name='keys', request_method='PUT', renderer='json')
def add_key(request):
    """Creates or edits a keypair.

    It overrides the respective mist.io view. The only diffrence is that it
    gets data from the database and updates both the session and the database.

    """
    session = request.environ['beaker.session']
    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    
    if not user:
        return Response('Unauthorized', 401)
    
    params = request.json_body
    key_id = params.get('name', '')
    
    if not key_id:
        ret = Response('Key name not provided', 400)
    
    keypairs = user['keypairs']
    
    if key_id in keypairs:
        return Response('Key "%s" already exists' % key_id, 400)
    
    key = {'public' : params.get('pub', ''),
            'private' : params.get('priv', ''),
             'default' : not len(keypairs),
              'machines': []}
        
    if key['public'] and key['private']:
        if not validate_key_pair(key['public'], key['private']):
            return Response('Key pair is not valid', 409)

    keypairs[key_id] = key
    
    users.save(user, safe=True)
    session['keypairs'] = user['keypairs']
    session.save()

    return {'name': key_id,
             'pub': key['public'],
              'priv': key['private'],
               'default_key': key['default'],
                'machines': []}


@view_config(route_name='key_action', request_method='DELETE', renderer='json')
def delete_key(request):
    """Deletes a keypair.

    It overrides the respective mist.io view. The only diffrence is that it
    gets data from the database and updates both the session and the database.

    If the default key gets deleted, it sets the next one as default, provided
    that at least another key exists. It returns the list of all keys after
    the deletion, excluding the private keys.

    """
    session = request.environ['beaker.session']
    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)

    key_id = request.matchdict.get('key', '')
    
    if not key_id:
        return Response('Key name not provided', 400)
    
    key = user['keypairs'].pop(key_id)

    if key.get('default', False):
        if len(user['keypairs']):
            new_default_key = user['keypairs'].keys()[0]
            user['keypairs'][new_default_key]['default'] = True

    users.save(user, safe=True)
    session['keypairs'] = user['keypairs']
    session.save()

    return [{'name': key,
              'machines': user['keypairs'][key].get('machines', []),
               'pub': user['keypairs'][key]['public'],
                'priv': user['keypairs'][key]['private'] and True,
                 'default_key': user['keypairs'][key].get('default', False)}
             for key in user['keypairs'].keys()]


@view_config(route_name='key_action', request_method='PUT', renderer='json')
def edit_key(request):
    """Creates or edits a keypair.

    It overrides the respective mist.io view. The only diffrence is that it
    gets data from the database and updates both the session and the database.

    """
    session = request.environ['beaker.session']
    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)
    
    params = request.json_body
    key_id = params.get('name', '')
    old_id = params.get('oldname', '')
    
    if not old_id:
        ret = Response('Old key name not provided', 400)
    
    if not key_id:
        ret = Response('New key name not provided', 400)
    
    keypairs = user['keypairs']

    key = {'public' : params.get('pub', ''),
            'private' : params.get('priv', ''),
             'default' : user['keypairs'][old_id].get('default', False),
              'machines' : user['keypairs'][old_id].get('machines', [])}

    if old_id != key_id:
        if key_id in user['keypairs']:
            return Response('Key "%s" already exists' % key_id, 400)
        user['keypairs'].pop(old_id)
    
    if key['public'] and key['private']:
        if not validate_key_pair(key['public'], key['private']):
            return Response('Key pair is not valid', 400)
    
    user['keypairs'][key_id] = key
    users.save(user, safe=True)

    session['keypairs'] = user['keypairs']
    session.save()

    return {'name': key_id,
             'pub': key['public'],
              'priv': key['private'],
               'default': key['default'],
                'machines': key['machines']}


@view_config(route_name='key_action', request_method='POST', renderer='json')
def set_default_key_request(request):
    return set_default_key(request)


@view_config(route_name='key_action', request_method='GET', renderer='json')
def get_private_key_request(request):
    return get_private_key(request)


@view_config(route_name='key_generate', request_method='GET', renderer='json')
def generate_keypair_request(request):
    return generate_keypair()


@view_config(route_name='key_association', request_method='PUT', renderer='json')
def associate_key_request(request):
    return associate_key(request,
                          request.matchdict['key'],
                           request.matchdict['backend'],
                            request.matchdict['machine'])


@view_config(route_name='key_association', request_method='DELETE', renderer='json')
def disassociate_key_request(request):
    return disassociate_key(request,
                             request.matchdict['key'],
                              request.matchdict['backend'],
                               request.matchdict['machine'])


@view_config(route_name='alerts', request_method='GET', renderer='json')
def list_alerts(request, renderer='json'):
    """View alert history"""
    #TODO: populate this
    ret = {}
    return ret


@view_config(route_name='alerts', request_method='POST', renderer='json')
def send_alert(request, renderer='json'):
    """Forwards an alert event"""
    #TODO: populate this
    ret = {}
    return ret


@view_config(route_name='alert_settings', request_method='GET', renderer='json')
def list_alert_settings(request, renderer='json'):
    """List all the alert rules"""
    #TODO: populate this
    ret = {}
    return ret


@view_config(route_name='alert_settings', request_method='POST', renderer='json')
def update_alert(request, renderer='json'):
    """Update/set and alert rule"""
    #TODO: populate this
    ret = {}
    return ret


@view_config(route_name='monitoring', request_method='GET', renderer='json')
def check_monitoring(request):
    """Check which machines have monitoring enabled"""
    session = request.environ['beaker.session']
    mongo_uri = request.registry.settings['mongo_uri']
    connection = MongoClient(mongo_uri)
    db = connection['mist']
    users = db.users

    if session.get('email'):
        user = users.find_one({'email': session['email']})
        auth_key = False
    else:
        params = request.params
        user = authenticate(params['email'], params['hash'], params['timestamp'], mongo_uri)
        auth_key = encrypt("%s:%s:%s" % (params['email'], params['hash'], params['timestamp']), request.registry.settings['secret'])

    if not user:
        return Response('NotFound', 404)
        
    rules = user.get('rules', {})
    for r in rules:
        metric = rules[r]['metric']
        if metric == 'network-tx':
            max_value = 12500
        elif metric == 'disk-write':
            max_value = 30000
        else:
            max_value = 100
        rules[r]['max_value'] = max_value

    ret = {
           'current_plan': user_current_plan(user),
           'auth_key': auth_key,
           'machines': [],           
           'rules': rules,
           'user_details': { 'name': str(user.get('name', '')),  'company_name': str(user.get('company_name', '')), 'country': str(user.get('country', '')), 'number_of_servers': str(user.get('number_of_servers', '')), 'number_of_people': str(user.get('number_of_people', '')) },           
          }

    for backend_id in user['backends']:
        machines = user['backends'][backend_id].get('machines',{})
        log.debug("backend_id, machines %s %s" % (backend_id, machines))
        for machine_id in machines:
            log.debug("machine id= %s, hasmonitoring = %s" % (machine_id, machines[machine_id].get('hasMonitoring', False)))
            if machines[machine_id].get('hasMonitoring', False):
                ret['machines'].append([backend_id, machine_id])
    return ret


@view_config(route_name='loadavg', request_method='GET', renderer='json')
def get_loadavg(request, action=None):
    """Get the loadavg png
    """
    start = request.params.get('start', None)
    step = request.params.get('step', None)
    mongo_uri = request.registry.settings['mongo_uri']
    session = request.environ['beaker.session']

    connection = MongoClient(mongo_uri)
    db = connection['mist']
    users = db.users

    if session.get('email'):
        email = session['email']
        user = users.find_one({'email': email})
    else:
        auth_key = request.params.get('auth_key')
        try:
            (email, hash, timestamp) = decrypt(auth_key, request.registry.settings['secret']).split(':')
        except TypeError:
            log.warn('Unauthorized access to get_stats without session and auth_key %s' % auth_key)
            return Response('Unauthorized', 401)
        user = authenticate(email, hash, timestamp, mongo_uri)

    if not user:
        log.warn('Unauthorized access to get_stats by %s' % email)
        return Response('Unauthorized', 401)

    backend_id = request.matchdict['backend']
    machine_id = request.matchdict['machine']
    backend = user['backends'].get(backend_id, None)
    if not backend:
        return Response('No such backend id %s' % backend_id, 503)

    machines = user['backends'][backend_id].get('machines',{})


    machine = machines.get(machine_id, None)
    if not machine:
        return Response('NotFound', 404)

    uri = None
    if machine.get('monitor_server', None):
        uuid = machine['uuid']
        uri = '%s/machines/%s/loadavg?' % (machine['monitor_server']['uri'], uuid)
        if start:
            uri = '%s&start=%d' % (uri, int(start))
        if step:
            uri = '%s&step=%d' % (uri, int(step))

    timedout = 0
    for i in range(0,1):
        try:
            r = requests.get(uri, timeout=8)
            headers = {'Content-type': 'image/png', 'Accept': '*/*'}
            ret = requests.get('%s' % r.json(), headers=headers)
            response = Response(ret.content, request=request, content_type='image/png')
            return response
        except Exception, e:
            timedout = timedout + 1
            log.warn('Cannot get loadavg from %s: %s, timeout = %d' % (uri, e, timedout))

    return Response('Service Unavailable', 503)


@view_config(route_name='update_monitoring', request_method='POST', renderer='json')
def update_monitoring(request, action=None, email=None, backend_id=None, machine_id=None):
    """Enable/disable monitoring for this machine.
    """
    session = request.environ['beaker.session']
    mongo_uri = request.registry.settings['mongo_uri']
    connection = MongoClient(mongo_uri)
    db = connection['mist']
    users = db.users

    # get user
    if session.get('email'):
        user = users.find_one({'email': session['email']})
    elif email: #triggered by destroy_action()
        user = users.find_one({'email': email})
    else:
        params = request.params
        user = authenticate(params['email'], params['hash'], params['timestamp'], mongo_uri)

    if not user:
        return Response('NotFound', 404)

    # check if the request is valid
    try:
        if not backend_id:
            backend_id = request.matchdict['backend']
        if not machine_id:
            machine_id = request.matchdict['machine']
        log.debug("update_monitoring: backend id =%s" % backend_id)
        log.debug("update_monitoring: machine id =%s" % machine_id)
        #FIXME: try to store useful info for alerting the user afterwards!
        if not action:
            try:
                action = request.json_body['action']
                #name = request.json_body['name']
                #public_ips = request.json_body['public_ips']
                #dns_name = request.json_body['dns_name']
            except:
                action = request.params['action']
                #name = request.params['name']
                #public_ips = request.params['public_ips']
                #dns_name = request.params['dns_name']
        else:
            log.debug("Got triggered by destroy machine")

        backend = user['backends'].get(backend_id, None)
        if not backend:
            backend = {}
            backend['provider'] = request.params['backend_provider']
            backend['region'] = request.params['backend_region']
            backend['apikey'] = request.params['backend_apikey']
            backend['apisecret'] = request.params['backend_apisecret']

        # make sure we got a valid backend id
        assert backend_id == generate_backend_id(backend['provider'], backend['region'], backend['apikey'])
        user['backends'][backend_id] = backend
        if not session.get('backends', None):
            session['backends'] = {}
        session['backends'][backend_id] = backend
        session.save()
    except:
        return Response('Bad Request', 400)

    if action == 'enable':
        log.debug("Enabling monitoring for user=%s, backend=%s, machine=%s"  % (user.get('email', None), backend_id, machine_id))
        ret = enable_monitoring(request, users, user, backend_id, machine_id, backend,
                                 request.registry.settings['secret'], mongo_uri)
    else:
        log.debug("Disabling monitoring for user=%s, backend=%s, machine=%s"  % (user.get('email', None), backend_id, machine_id))
        ret = disable_monitoring(request, users, user, backend_id, machine_id,
                                  request.registry.settings['secret'], mongo_uri)
    # Will revert to this when we are able to test it correctly
    #users.save(user, safe=True)
    
    return ret


def enable_monitoring(request, users, user, backend_id, machine_id, backend, secret, mongo_uri):   
    session = request.environ['beaker.session']
    #get user plan    
    plan = user_current_plan(user)
    if not plan:
        return Response('Please upgrade to a plan to enable monitoring', 402)        
    if plan.get('has_expired', False):
        return Response('Plan has expired!Please upgrade to enable monitoring', 402)                    


    plan_monitored_machines = plan.get('machine_limit', 0)
    # create backend if it does not exist (inside mist.io open source)                
    if not user['backends'].get(backend_id):
        user['backends'][backend_id] = backend

    monitored_machines = 0
    backends = user['backends']
    # check if there is a machines dict and if the machine is already in it
    log.debug("Backend id = %s" % backend_id)
    if not user['backends'][backend_id].has_key('machines'):
        log.debug("adding the machines dict to backend")
        user['backends'][backend_id]['machines'] = {}

    machines = user['backends'][backend_id]['machines']
    if not machines.get(machine_id):
        log.debug("adding the machine id %s dict to backend" % machine_id)
        machines[machine_id] = {}
    else:
        if machines.get(machine_id, None) and machines[machine_id].get('hasMonitoring', False):
            return Response('Monitoring is already enabled for this machine. Please refresh your browser', 402)
                    
    for b in backends:
        spec_backend = user['backends'][b]
        if not spec_backend.get('machines'):
            continue
        machines = user['backends'][b]['machines']
        for m in machines:
            if machines[m].get('hasMonitoring', False):
                monitored_machines+=1
        log.debug("counting monitored machines %d for backend %s" % (monitored_machines, b))

    if monitored_machines >= plan_monitored_machines and user['email'] not in ['mist.io@mist.io']:
        log.error('User %s tried to enable monitoring for machine %s but there are already %d machines with monitoring enabled in his account' %
             (user['email'], m, monitored_machines))
        return Response('Monitoring is limited to %s machines for your plan. Please upgrade your plan.' % plan_monitored_machines, 402)
    #FIXME: redirect to plans page?
    
    #machine_uuid = encrypt("%s:%s:%s" % (user['email'], backend_id, machine_id),
    #                       secret)
    machine_uuid = hex(getrandbits(128))[2:-1]
    user['backends'][backend_id]['machines'][machine_id]['uuid'] = machine_uuid
    collectd_password = hex(getrandbits(64))[2:-1]
    monitor_server = choose_monitor_server(mongo_uri)
    monitor_url = urlparse.urlparse(monitor_server['uri']).hostname
    payload = {'uuid': machine_uuid, 'passwd': collectd_password, 'monitor_server': monitor_url}

    #FIXME: try to store useful info for alerting the user afterwards!
    try:
        name = request.json_body['name']
        public_ips = request.json_body['public_ips']
        dns_name = request.json_body['dns_name']
    except:
        name = request.params['name']
        public_ips = request.params['public_ips']
        dns_name = request.params['dns_name']

    try:
        req = requests.put(monitor_server['uri'] + "/machines", params=payload)
        if req.status_code not in [200, 409]:
            return Response('Service Unavailable', 503)
    except:
        return Response('Service Unavailable', 503)

    # we need to reset the machines dict to the specific backend, because we
    # looped previously to count all monitoring machines... 
    # took 2-3 days to find what was wrong :S
    user['backends'][backend_id]['machines'][machine_id] = {
        'hasMonitoring': True,
        'monitor_server': monitor_server,
        'collectd_password': collectd_password,
        'uuid': machine_uuid,
        'dns_name': dns_name,
        'public_ips': public_ips,
        'name': name,
        }

    # update the user to uuid mapping collection
    # FIXME: pretty ugly
    email = user.get('email', None)
    if not email:
        log.error("Cannot get user's email from dict")

    connection = MongoClient(mongo_uri)
    db = connection['mist']
    user2uuid = db.user2uuid
    user2uuid_entry = user2uuid.find_one({'email': email})
    if not user2uuid_entry:
        machine_list = [machine_uuid]
        user2uuid_entry = {'email': email, 'machine_list': machine_list}
    else:
        user2uuid_entry['machine_list'].append(machine_uuid)

    user2uuid.save(user2uuid_entry, safe=True)
    log.debug("will now save (enable)")
    # update session!
    # we shouldn't save here, but at update_monitoring
    session['backends'] = user['backends']
    session.save()
    users.save(user, safe=True)
    log_event(request, action='enableMon', backendId=backend_id, machineId=machine_id, payload=payload)

    ret = push_dummy_rule(users, user, machine_id, backend_id, machine_uuid, collectd_password, monitor_server.get('uri', None))
    if ret != 0:
        log.error("Cannot post dummy rule to mist.monitor")

    log.debug("enable user backends = %s" % user.get('backends', None))

    return payload


def disable_monitoring(request, users, user, backend_id, machine_id, secret, mongo_uri):
    session = request.environ['beaker.session']
    # tell monitor server to no longer monitor this uuid
    try:
        machines = user['backends'][backend_id]['machines']
        #machine_uuid = encrypt("%s:%s:%s" % (user['email'], backend_id,
        #                                     machine_id), secret)
        machine_uuid = machines[machine_id]['uuid']
        if machines[machine_id].get('hasMonitoring', False):
            monitor_server = machines[machine_id]['monitor_server']
            req = requests.delete(monitor_server['uri']+'/machines/%s' % machine_uuid)
            if req.status_code != 200:
                return Response('Service Unavailable', 503)
    except:
        return Response('Service Unavailable', 503)

    machines[machine_id] = {
        'hasMonitoring': False,
        }
    # delete all machine rules
    rules = user.get('rules', {})
    rules_to_delete = []
    for rkey in rules:
        rule = rules[rkey]
        rule_uuid = rule.get('uuid', None)
        if machine_uuid == rule_uuid:
            log.debug(" Removing rule %s as uuids match" % rkey)
            rules_to_delete.append(rkey)

    email = user.get('email', None)
    if not email:
        log.error("Cannot get user's email from dict")

    for rule_id_to_del in rules_to_delete:
        _delete_rule(request, rule_id=rule_id_to_del, email=email)
        del rules[rule_id_to_del]

    # update the user to uuid mapping collection
    # FIXME: pretty ugly

    connection = MongoClient(mongo_uri)
    db = connection['mist']
    user2uuid = db.user2uuid
    user2uuid_entry = user2uuid.find_one({'email': email})
    if not user2uuid_entry:
        log.error("Cannot find entry for user %s" % email)
    else:
        user2uuid_entry['machine_list'].remove(machine_uuid)

    user2uuid.save(user2uuid_entry, safe=True)

    log.debug("will now save (disable)")
    # update session!
    # we shouldn't save here, but at update_monitoring
    session['backends'] = user['backends']
    session.save()
    users.save(user, safe=True)
    log_event(request, action='disableMon', backendId=backend_id, machineId=machine_id)

    return {}


def choose_monitor_server(mongo_uri):
    """Returns the server responsible for monitoring the specified machine.

    Do some nifty balancing and return the IP of the relevant monitor server.

    TODO: Replace dummy code
    """
    connection = MongoClient(mongo_uri)
    monitors = connection['mist'].monitors

    monitor = monitors.find({'status': 'active'})
    min = monitor[0]
    for i in monitor:
        if i['users'] < min['users']:
            min = i

    return min


def count_monitor_active_users(mongo_uri, uri):
    """Counts active machines monitored by the specific mist.monitor"""
    connection = MongoClient(mongo_uri)
    monitors = connection['mist'].monitors

    monitor = monitors.find_one({'uri': uri})
    active_users = monitor['users']

    return active_users


def update_monitor_active_users(mongo_uri, uri):
    """Counts active machines monitored by the specific mist.monitor"""
    connection = MongoClient(mongo_uri)
    monitors = connection['mist'].monitors

    monitor = monitors.find_one({'uri': uri})
    active_users = monitor['users']
    r = requests.get(uri+"/machines")
    if r.status_code == 200:
        monitor['users'] = len(r.json)
        monitors.save(monitor, safe=True)
        ret = True
    else:
        ret = False
        log.error("Could not count users at mist.monitor: " + uri)

    return ret


def get_hostname_from_uri(uri):
    """Parses URI to get the hostname"""
    ret = urlparse.urlunparse(urlparse.urlparse(uri)[:2] + ("",) * 4).split("//")[1].split(":")[0]

    return ret


@view_config(route_name='stats', request_method='GET', renderer='jsonp')
def get_stats(request):
    """Get all stats for this machine, the client will draw them"""
    start = request.params.get('start', None)
    stop = request.params.get('stop', None)
    step = request.params.get('step', None)
    expression =  request.params.get('expression', None)
    reg_settings = request.registry.settings
    mongo_uri = request.registry.settings['mongo_uri']
    session = request.environ['beaker.session']

    connection = MongoClient(mongo_uri)
    db = connection['mist']
    users = db.users

    if session.get('email'):
        email = session['email']
        user = users.find_one({'email': email})
    else:
        auth_key = request.params.get('auth_key')
        try:
            (email, hash, timestamp) = decrypt(auth_key, request.registry.settings['secret']).split(':')
        except TypeError:
            log.warn('Unauthorized access to get_stats without session and auth_key %s' % auth_key)
            return Response('Unauthorized', 401)
        user = authenticate(email, hash, timestamp, mongo_uri)

    if not user:
        log.warn('Unauthorized access to get_stats by %s' % email)
        return Response('NotFound', 404)

    backend_id = request.matchdict['backend']
    machine_id = request.matchdict['machine']

    machines = user['backends'][backend_id].get('machines',[])

    #log.error('backend id, machine id, machines: %s %s %s' % (backend_id, machine_id, machines))

    machine = None
    for m in machines:
        if m == machine_id:
            machine = machines[m]
            break

    secret = request.registry.settings['secret']
    #machine['uuid'] = encrypt("%s:%s:%s" % (user['email'], backend_id, machine_id), secret)
    uri = None
    if machine and machine.get('monitor_server', None):
        uuid = machine['uuid']
        uri = machine['monitor_server']['uri'] + '/machines/' + uuid + '/stats?'
    else:
        log.error("Cannot find machine, or monitor_server (%s)" % machine)
        return Response('No stats available', 404)

    ret = {}
    if uri:
        if expression: uri+='expression=%s&' % expression
        if start: uri+='start=%s&' % start
        if stop: uri+='stop=%s&' % stop
        if step: uri+='step=%s' % step

        try:
            r = requests.get(uri, timeout=8)
            ret = r.json()
            return ret
        except Exception, e:
            log.warn('Cannot get stats from %s: %s' % (uri, e))

    return Response('Service Unavailable', 503)



@view_config(route_name='machine_metadata', request_method='DELETE',
             renderer='json')
def delete_machine_metadata(request):
    from mist.io.views import delete_machine_metadata as delete_machine_metadata_io
    session = request.environ['beaker.session']
    key = str("%s/backends/%s/machines" % (session['email'], request.matchdict['backend']))
    memcached_host = request.registry.settings['memcached_host']
    res = delete_machine_metadata_io(request)
    clear_cache(memcached_host, key)
    return res


@view_config(route_name='machine_metadata', request_method='POST',
             renderer='json')
def set_machine_metadata(request):
    "need to clear cache after we set the metadata"
    from mist.io.views import set_machine_metadata as set_machine_metadata
    session = request.environ['beaker.session']
    key = str("%s/backends/%s/machines" % (session['email'], request.matchdict['backend']))
    memcached_host = request.registry.settings['memcached_host']
    res = set_machine_metadata(request)
    clear_cache(memcached_host, key)
    return res


@view_config(route_name='machine', request_method='POST',
             request_param='action=reboot', renderer='json')
def reboot_machine(request, backendId=False, machineId=False, email=None):
    """Reboots a machine on a certain backend."""

    from mist.io.views import reboot_machine
    ret = reboot_machine(request, backend_id=backendId, machine_id=machineId)

    if not machineId:
        machineId = request.matchdict['machine']
    if not backendId:
        backendId = request.matchdict['backend']
    log_event(request, action='reboot', backendId=backendId, machineId=machineId)
    return ret


@view_config(route_name='machine', request_method='POST',
             request_param='action=start', renderer='json')
def start_machine(request):
    from mist.io.views import start_machine
    ret = start_machine(request)

    machineId = request.matchdict['machine']
    backendId = request.matchdict['backend']
    log_event(request, action='start', backendId=backendId, machineId=machineId)
    return ret


@view_config(route_name='machine', request_method='POST',
             request_param='action=destroy', renderer='json')
def destroy_machine(request, backendId=False, machineId=False, email=None):
    from mist.io.views import destroy_machine
    ret = destroy_machine(request, backend_id = backendId, machine_id = machineId)

    if not machineId:
        machineId = request.matchdict['machine']
    if not backendId:
        backendId = request.matchdict['backend']
    log_event(request, action='destroy', backendId=backendId, machineId=machineId)

    # disable monitoring for this machine, since we destroy it
    update_monitoring(request, action='disable', email=email, backend_id=backendId, machine_id=machineId)

    return ret


@view_config(route_name='machine', request_method='POST',
             request_param='action=stop', renderer='json')
def stop_machine(request):
    from mist.io.views import stop_machine
    ret = stop_machine(request)

    machineId = request.matchdict['machine']
    backendId = request.matchdict['backend']
    log_event(request, action='stop', backendId=backendId, machineId=machineId)
    return ret


@view_config(route_name='machines', request_method='POST', renderer='json')
def create_machine(request):
    from mist.io.views import create_machine
    ret = create_machine(request)

    log_event(request, action='create', retVal=ret)
    return ret


@view_config(route_name='machines', request_method='GET', renderer='json')
def list_machines(request):
    from mist.io.views import list_machines
    ret = list_machines(request)

    session = request.environ['beaker.session']
    backend_id = request.matchdict['backend']

    if ret.__class__ is list:
        cache = memcache.Client(request.registry.settings['memcached_host'])
        jobs = cache.get('metric_jobs') or []
        jobs.append(['update_machine_count', session['email'], backend_id, len(ret)])
        cache.cas('metric_jobs', jobs)


    return ret

def add_dummy_rule(backend_id, machine_id):
    """Creates a dummy rule to periodically 
       check if we get data from the VM
    """

    metric = 'load'
    operator = 'gt'
    value = 100
    action = 'alert'
    command = None
    time_to_wait = 30

    rule = {'rule_id': 'mist-check-%s' % machine_id,
            'backend': backend_id,
            'machine': machine_id,
            'metric' : metric,
            'operator': operator,
            'value'  : value,
            'action': action,
            'time_to_wait': time_to_wait,
            'command': command,}       

    #users.save(user, safe=True)

    return rule


def push_dummy_rule(users, user, machine_id, backend_id, machine_uuid, machine_password, monitor_uri):
    """Pushes the a dummy rule to mist.monitor
    """

    rule = add_dummy_rule(backend_id, machine_id)

    payload = rule
    if not payload:
        log.error("Rule does not exist")
        return 1
    payload['rule_action'] = 'add'
    payload['email'] = user.get('email', None)
    payload['uuid'] = machine_uuid
    payload['backend_id'] = backend_id
    payload['machine_id'] = machine_id
    payload['machine_password'] = machine_password
    payload['rule_id'] = rule.get('rule_id', None)
    json_data = json.dumps(payload)
    headers = {'Content-type': 'application/json', 'Accept': 'text/plain'}
    monitor_post_uri = "%s/machines/%s/rules" % (monitor_uri, machine_uuid)
    req = requests.put(monitor_post_uri, headers=headers, data=json_data)

    return 0



def _update_rule(request, session, mongo_uri, email=None):
    """Creates or updates a rule.
    """
    connection = MongoClient(mongo_uri)
    db = connection['mist']
    users = db.users
    
    # get user
    if session.get('email'):
        user = users.find_one({'email': session['email']})
        params = request.json_body
    elif email: #triggered by enable_monitoring()
        user = users.find_one({'email': email})
    else:
        params = request.params
        user = authenticate(params['email'], params['hash'], params['timestamp'], mongo_uri)
            
    if not user:
        return Response('Unauthorized', 401)

    if not user.get('rules'):
        user['rules'] = {}
        user['rule_counter'] = 0


    rule_id = params.get('id', None)
    metric = params.get('metric', None)
    operator = params.get('operator', None)
    value = params.get('value', None)
    action = params.get('action', None)
    command = params.get('command', None)
    time_to_wait = params.get('time_to_wait', 60)

    if metric == 'network-tx':
        max_value = 12500
    elif metric == 'disk-write':
        max_value = 30000
    else:
        max_value = 100

    if not rule_id: # add new rule
        rule_id = 'rule%d' % user['rule_counter']   
        rule = {'backend': params.get('backendId', None),
                'machine': params.get('machineId', None),
                'metric' : metric,
                'operator': operator,
                'value'  : value,
                'action': action,
                'time_to_wait': time_to_wait,
                'max_value': max_value,
                'command': command,}       
        user['rules'][rule_id] = rule
        user['rule_counter'] += 1    
    else: #update existing rule
        if metric:
            user['rules'][rule_id]['metric'] = metric
        if operator:
            user['rules'][rule_id]['operator'] = operator
        if value:
            user['rules'][rule_id]['value'] = value
        if action:
            user['rules'][rule_id]['action'] = action
        if command:
            user['rules'][rule_id]['command'] = command

    rule = user['rules'][rule_id]

    try:
        backend_id = params.get('backendId', None) or rule.get('backend', None)
        machine_id = params.get('machineId', None) or rule.get('machine', None)
        machines = user['backends'][backend_id]['machines']
        machine_uuid = machines[machine_id]['uuid']
        machine_password = machines[machine_id]['collectd_password']
        monitor_uri = machines[machine_id]['monitor_server']['uri']
    except:
        log.error("cannot get machine_uuid")
        return Response('Bad Request', 400)

    
    payload = rule
    payload['rule_action'] = 'add'
    payload['email'] = user.get('email', None)
    payload['uuid'] = machine_uuid
    payload['machine_password'] = machine_password
    payload['rule_id'] = rule_id
    json_data = json.dumps(payload)
    headers = {'Content-type': 'application/json', 'Accept': 'text/plain'}
    monitor_post_uri = "%s/machines/%s/rules" % (monitor_uri, machine_uuid)
    log.error(payload)
    req = requests.put(monitor_post_uri, headers=headers, data=json_data)

    log.debug("will now save (rules)")
    users.save(user, safe=True)   
    ret = {'id': rule_id, 'max_value': max_value}
    return ret


@view_config(route_name='rules', request_method='POST', renderer='json')
def update_rule(request):
    """Creates or updates a rule.
    """
    session = request.environ['beaker.session']
    mongo_uri = request.registry.settings['mongo_uri']

    ret = _update_rule(request, session, mongo_uri)

    return ret


def _delete_rule(request, rule_id=None, email=None):
    """Deletes a rule.
    """
    session = request.environ['beaker.session']
    mongo_uri = request.registry.settings['mongo_uri']
    connection = MongoClient(mongo_uri)
    db = connection['mist']
    users = db.users
    
    # get user
    if session.get('email'):
        user = users.find_one({'email': session['email']})
    elif email: #triggered by destroy_action()
        user = users.find_one({'email': email})
    else:
        params = request.params
        user = authenticate(params['email'], params['hash'], params['timestamp'], mongo_uri)
            
    if not user:
        log.error("No such user %s" % session['email'])
        return 1

    if not rule_id:
        rule_id = request.matchdict['rule']
    else:
        log.error("Getting triggered locally, rule_id = %s", rule_id)

    rules = user.get('rules', None)
    if not rules:
        log.error("No rules dict for user %s" % session['email'])
        return 1

    rule = rules.get(rule_id, None)
    if not rule:
        log.error("No such rule for user %s" % session['email'])
        return 1

    try:
        backend_id = rule.get('backend', None)
        machine_id = rule.get('machine', None)
        machines = user['backends'][backend_id]['machines']
        machine_uuid = machines[machine_id]['uuid']
        monitor_uri = machines[machine_id]['monitor_server']['uri']
    except:
        log.error("cannot get machine_uuid")
        return Response('Bad Request', 400)

    
    payload = rule
    payload['rule_action'] = 'remove'
    payload['rule_id'] = rule_id
    payload['uuid'] = machine_uuid
    json_data = json.dumps(payload)
    headers = {'Content-type': 'application/json', 'Accept': 'text/plain'}
    monitor_post_uri = "%s/machines/%s/rules" % (monitor_uri, machine_uuid)
    req = requests.put(monitor_post_uri, headers=headers, data=json_data)
    
    try:
        del user['rules'][rule_id]
        # we need this because if we delete a rule via disable monitoring
        # and re-enable it without logging out and in again, the rule exists
        # in the session but no it mongo :S
        user['rule_counter'] -= 1
        session['rules'] = user['rules']
        session.save()
        log.debug("will now save (delete rules)")
        users.save(user, safe=True)
    except:
        return 1
    
    return 0

@view_config(route_name='rule', request_method='DELETE')
def delete_rule(request):
    """Deletes a rule.
    """

    try:
        rule_id = request.matchdict['rule']
    except:
        return Response('Bad Request', 400)
    
    ret = _delete_rule(request, rule_id)

    if ret != 0:
        return Response('Internal Server Error', 500)
    
    return Response('OK', 200)


def uuid_to_user(db, uuid):
    """
    read request, now query user2uuid map to get the user's email
    """

    user2uuid = db.user2uuid
    user2uuid_entry = user2uuid.find_one({'machine_list': {'$in': [uuid]}})
    if not user2uuid_entry:
        log.error("Cannot find uuid %s in user2uuid map" % uuid)
        return None

    email = user2uuid_entry.get('email', None)

    return email

alert_mail_template = """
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

"""

def alert_action(request, params, action, metric, dns_name, name, public_ips, email, template=None):
    """
    """

    trigger = params.get('trigger', -2) 
    description = params.get('description', None) 
    timestamp = params.get('timestamp', None) 
    time_to_wait = params.get('time_to_wait', None) 
    if trigger == 1:
        state = "WARNING"
    elif trigger == 0:
        state = "OK"
    else:
        log.error("Trigger is %d" % trigger)
    value = params.get('value', None) 
    if public_ips:
        if len(public_ips) > 1:
            ips = ', '.join(public_ips)
        else:
            ips = public_ips[0]

    sender = 'alert@mist.io'
    if dns_name != 'n/a':
        hostname = dns_name
    else:
        hostname = None
    if public_ips:
        if len(public_ips) > 1:
            ips = ', '.join(public_ips)
        else:
            ips = public_ips[0]
    rule_id = params.get("rule_id", None)
    rule = params.get("rule", None)
    #log.error(rule)
    if not rule:
        rule = "No data"
    elif rule == "No data for alert":
        rule = "Monitoring stats unavailable"
        metric = "Monitoring data"
        value = "unavailable"
    else:
        rule = "%s %s for %s seconds" % (metric, rule, time_to_wait)

    subject = '[mist.io] *** %s *** from %s: %s' % (state, name, metric)
    
    local_time = datetime.datetime.now().strftime('%a, %d %b %Y %H:%M:%S')
    local_time = "%s PDT (UTC-7)" % local_time
    secs = int(time() - timestamp)
    if secs == 1:
        secs_ago = "%d second ago" % secs
    else:
        secs_ago = "%d seconds ago" % secs
    if metric == 'cpu':
        formatted_value = '%s%%' % int(value * 100)
    elif metric == 'ram':
        formatted_value = '%s%%' % int(value)
    elif metric == 'network-tx' or metric == 'disk-write':
        formatted_value = '%s KB/s' % int(value / 1000)
    else:
        formatted_value = '%s' % value
    if not hostname:
        hostname = "%s" % ips
    else:
        hostname = "%s (%s)" % (hostname, ips)
    if not template:
        template = alert_mail_template
    body = template % (name, hostname, rule, state, action, local_time, state, metric, formatted_value, secs_ago)

    return send_email(request, subject, sender, [email], body)


def run_cmd(host, ssh_user, key_path, command):
   """
   """

   outputPrefix = u'[%s] out:' % host

   # run the command as a seperate process using fab
   cmd = ['./bin/fab','-H', host , '-u', ssh_user, '-k', '-i', key_path, '--no-pty', '--', command]
   proc = subprocess.Popen(cmd, bufsize=0, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
   ret = {'returncode': -1, 'stdout': [], 'stderr': []}
   stdout = [] 
   stderr = [] 
   while True:
       # get commands output, line by line
       line_out = proc.stdout.readline()
       line_err = proc.stderr.readline()
       if line_out == '' and proc.poll() != None:
           break
       if line_out != '':
           if outputPrefix.encode('utf-8','ignore') in line_out: # remove logging decorators
               stdout.append(line_out[len(outputPrefix):])
               stdout.append(line_err)
       
   ret['returncode'] = proc.returncode
   ret['stdout'] = filter(lambda a: a != '', stdout)
   ret['stdout'] = filter(lambda a: ' stdin: is not a tty\n' not in a, ret['stdout'])
   ret['stderr'] = stderr

   return ret


def cmd_action(request, params, user, machine_id, backend_id, command, metric, dns_name, name, public_ips, email):
    """
    """

    trigger = params.get('trigger', -3)
    notified = params.get('notified', -3)
    keypairs = user.get('keypairs', None)
    if not keypairs:
        log.error("Cannot find keypairs for user")
  
    if not machine_id or not backend_id:
        log.error("Cannot find machine")
  
    if trigger == 1 and notified == 1:
        # FIXME: get a list of associated keypairs with this machine
        keypair = get_keypair(keypairs, backend_id, machine_id)
        
        private_key = keypair.get('private', "")
        (tmp_key, key_path) = tempfile.mkstemp()
        key_fd = os.fdopen(tmp_key, 'w+b')
        key_fd.write(private_key)
        key_fd.close()
    
        key_paths = []
        key_paths.append(key_path)
        
        # FIXME: get the ssh_user, or a list of relevant login users 
        ssh_users = ['ec2-user', 'ubuntu', 'root']
    
        # FIXME: get the real address :S
        if public_ips:
            #if len(public_ips) > 1:
            #    ips = ', '.join(public_ips)
            #else:
            #    ips = public_ips[0]
            ips = public_ips[0]
    
        for key_path,ssh_user in itertools.product(key_paths, ssh_users):
            ret = run_cmd(ips, ssh_user, key_path, command)
            returncode = ret.get('returncode', -3)
            if 'lease login as the' in ret.get('stdout', []):
                continue
            if not returncode:
                break

        action_string = "%s -- %s\nOutput: %s" % ("command", command, "\n".join(ret.get('stdout', None)))
    elif trigger == 1 and notified > 1:
        action_string = "%s -- %s -- Reminder %d\n" % ("command", command, notified - 1)
    else:
        action_string = "%s -- %s\n" % ("command", command)

    alert_action(request, params, action_string, metric, dns_name, name, public_ips, email)
    
    return 0


def reboot_action(request, backends, backend_id, machine_id, email):
    """
    """
    params = request.json_body
    trigger = params.get('trigger', -3)

    if trigger == 1:
        #dirty patch request, to reuse helpers.connect
        request.environ['beaker.session']['backends'] = backends
    
        reboot_machine(request, backend_id, machine_id, email=email)

    return 0


def destroy_action(request, backends, backend_id, machine_id, email):
    """
    """
    params = request.json_body
    trigger = params.get('trigger', -3)

    if trigger == 1:
        #dirty patch request, to reuse helpers.connect
        request.environ['beaker.session']['backends'] = backends
    
        destroy_machine(request, backend_id, machine_id, email=email)

    return 0


def nodata_action(request, metric, dns_name, name, public_ips, email, backends, backendId, machineId):
    """
    """
    params = request.json_body
    trigger = params.get('trigger', -3)
    notified = params.get('notified', -3)
    reminder_list = params.get('reminder_list', [])
    REMINDER_THRESHOLD = 9

    # FIXME: we use 9 for the time being. 9 means the 9th value of the 
    # reminder list, present in mist.monitor/rules.py
    # We could consider something like len(reminder_list) or a value passed
    # by mist.alert/mist.monitor. We should also notify the user with a 
    # different email template.
    if trigger == 1 and (notified == len(reminder_list) or notified == REMINDER_THRESHOLD):
        request.environ['beaker.session']['backends'] = backends
        update_monitoring(request, action='disable', email=email, backend_id=backendId, machine_id=machineId)
        alert_action(request, params, "Disable monitoring", "Monitoring stats", dns_name, name, public_ips, email)
    else:
        alert_action(request, params, "Alert", "Monitoring stats", dns_name, name, public_ips, email)

    #return 
    return Response('OK', 200)

@view_config(route_name='rules', request_method='PUT')
def rule_triggered(request):
    """Triggers action based on a rule.
    """
    session = request.environ['beaker.session']
    mongo_uri = request.registry.settings['mongo_uri']
    connection = MongoClient(mongo_uri)
    db = connection['mist']
    users = db.users

    try:
        params = request.json_body
        machine_uuid = params.get('machine_uuid', None)
        rule_id = params.get('rule_id', None)
    except:
        log.error("bad json %s" % request)
        return Response('Bad Request', 400)

    email = uuid_to_user(db, machine_uuid)

    # get user
    if email:
        user = users.find_one({'email': email})
            
    if not user:
        log.error("No such User")
        return Response('No such user', 401)

    if not rule_id:
        log.error("empty rule_id")
        return Response('Bad request', 400)

    # Try to find the rule in the user's mongodb object
    rule = user['rules'].get(rule_id, None)
    if not rule: 
        # if it's not successful, it means we're talking
        # about our dummy rules to check for monitoring stats
        log.info("Cannot find rule_id %s in user's dict" % rule_id)
        log.info("This means it's an automated rule")
        metric = params.get('metric', None)
        backend_id = params.get('backend', None)
        machine_id = params.get('machine', None)
    else:
        # else, we're OK, we get stuff from the mongodb object
        metric = rule.get('metric', None)
        backend_id = rule.get('backend', None)
        machine_id = rule.get('machine', None)
    
    if not metric or not backend_id or not machine_id:
        # somehting is wrong, eiter request.json or the rule object are corrupt
        log.error("Cannot get info from rule/parameters")
        log.error("metric, backend, machine = %s, %s, %s" % (metric, backend_id, machine_id))
        return Response('Internal Server Error', 500)

    backends = user['backends']
    backend = backends.get(backend_id, None)
    if not backend:
        log.error('Cannot find backend with id %s' % backend_id)
        return Response('Internal Server Error', 500)

    machine = backend['machines'].get(machine_id, None)
    if not machine:
        log.error('Cannot find machine with id %s' % machine_id)
        return Response('Internal Server Error', 500)

    # Making sure we get triggered by mist.alert. If we don't auth 
    # we'll have malicious users triggering arbitrary rules :S
    # FIXME: do proper auth, don't just compare the plaintext password :S
    machine_password = params.get('machine_password', None)
    if machine_password != machine['collectd_password']:
        return Response('Unauthorized', 401);

    # get data for the alert mail
    dns_name = machine.get('dns_name', None)
    name = machine.get('name', None)
    public_ips = machine.get('public_ips', None)
    description = params.get('description', None)

    if not dns_name or not public_ips or not name:
        log.debug("dns_name, name, public_ips %s %s %s" % (dns_name, name, public_ips))
        # Can't activate alert without this info
        return Response('Internal Server Error', 500)
    
    if not rule:
        # If we cannot find the rule object in the database,
        # and we are here, we have to check if its really a 
        # no data alert.
        log.info("Cannot get action from rule, maybe its a no data alert")
        if 'NO DATA' in description:
            log.info("Handle no data case")
            return nodata_action(request, metric, dns_name, name, public_ips, email, backends, backend_id, machine_id)
        else:
            log.info("No, something is wrong :S")
            return Response('Internal Server Error', 500)
    else:
        action = rule.get('action', None)
        log.info("our rule action is : %s" % action)

    if 'NO DATA' in description:
        log.error("Handle no data case, for user-added rules")
        return nodata_action(request, metric, dns_name, name, public_ips, email, backends, backend_id, machine_id)

    notified = params.get('notified', None)
    trigger = params.get('trigger', -2)
    if action == 'alert':
        if notified == 0 and trigger == 1:
            # FIXME: we get here to say OK, but we havent notified for a warning :S
            # BUG BUG BUG BUG
            log.error("Hit on a bug due to alert/rules inconsistency")
        alert_action(request, params, action, metric, dns_name, name, public_ips, email)
    elif action == 'command':
            command = rule.get('command', None)
            log.debug("Will now execute command %s for user %s in machine %s" % (command, email, name))
            ret = cmd_action(request, params, user, machine_id, backend_id, command, metric, dns_name, name, public_ips, email)
            if ret == 1:
                return Response('Backend not found', 404)
    elif action == 'reboot':
            log.debug("REBOOT machine %s (%s) for user %s " % (name, machine_uuid, email))
            if int(notified) == 1 or trigger != 1:
                ret = reboot_action(request, backends, backend_id, machine_id, email)
                if ret == 1:
                    log.error("cannot REBOOT machine %s (%s) for user %s, backend not found" % (name, machine_uuid, email))
                    return Response('Backend not found', 404)
                action_string = "%s" % action
            else:
                action_string = "%s -- Reminder %d" % (action, notified - 1)
            alert_action(request, params, action_string, metric, dns_name, name, public_ips, email)
    elif action == 'destroy':
            log.debug("DESTROY machine %s (%s) for user %s " % (name, machine_uuid, email))
            if int(notified) == 1 or trigger != 1 :
                ret = destroy_action(request, backends, backend_id, machine_id, email)
                if ret == 1:
                    return Response('Backend not found', 404)
                else:
                    action_string = "%s" % action
                    alert_action(request, params, action_string, metric, dns_name, name, public_ips, email)
            else:
                log.warning("We still get triggered to destroy, notified = %d" % notified)
    else:
        log.error("Unknown action %s for machine %s and user %s" % (action, name, email))
        return Response('Bad Request', 400)

    return Response('OK', 200)
    
    
def add_months(months):
     "add a month from today and return time in epoch seconds"
     sourcedate = datetime.datetime.now()
     month = sourcedate.month - 1 + int(months)
     year = sourcedate.year + month / 12
     month = month % 12 + 1
     day = min(sourcedate.day,calendar.monthrange(year,month)[1])
     return datetime.date(year,month,day).strftime("%s")      
