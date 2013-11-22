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
from pyramid.renderers import get_renderer

from pyramid_mailer import get_mailer
from pyramid_mailer.message import Message

from pymongo import MongoClient

from libcloud.compute.providers import get_driver
from libcloud.compute.base import Node

from fabric.api import env, run, sudo

from mist.io.helpers import run_command
from mist.io.helpers import connect
from mist.io.helpers import generate_backend_id
from mist.io.helpers import generate_keypair, get_private_key, get_keypair, validate_keypair, generate_public_key, get_public_key
from mist.io.config import SUPPORTED_PROVIDERS, EC2_IMAGES, EC2_PROVIDERS

from mist.core.helpers import set_default_key
from mist.io.views import associate_key, disassociate_key

from mist.core.helpers import encrypt
from mist.core.helpers import decrypt
from mist.core.helpers import clear_cache
from mist.core.helpers import log_event
from mist.core.helpers import zendesk_sso, assign_promo
from mist.core.helpers import get_user, create_ext_auth_key
from mist.core.helpers import describe_promo, get_promo

log = getLogger('mist.core')

PLANS = [
        {'title': 'Enterprise',
         'description': '100 monitored servers',
         'price': 'Contact us',
         'machine_limit': ''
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


@view_config(route_name="check_auth", request_method='POST', renderer="json")
def check_auth(request):
    """Used by io to authenticate to core (when running separately.
    Io sends user's email and hashed password. We return an auth_key
    that will be used to authenticate any further communications.
    
    """
    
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
        feedback = user.get('feedback', {})
        return {
            'auth_key': create_ext_auth_key(user),
            'current_plan': user_current_plan(user),
            'user_details': {
                'name': str(user.get('first_name', '') + ' ' + user.get('last_name', '')), 
                'company_name': str(feedback.get('company_name', '')), 
                'country': str(feedback.get('country', '')), 
                'number_of_servers': str(feedback.get('number_of_servers', '')), 
                'number_of_people': str(feedback.get('number_of_people', '')) 
            }
        }


@view_config(route_name='manage', renderer='templates/manage.pt')
def manage(request):
    with get_user(request, readonly=True) as user:
        if not user or user.get('role') != 'Admin':
            return Response('Unauthorized', 401)

    js_log_level = request.registry.settings['js_log_level']
    js_build = request.registry.settings['js_build']
    return {'js_build' : js_build, 'js_log_level': js_log_level}


@view_config(route_name='feedback', renderer='templates/account.pt')
@view_config(route_name='account', renderer='templates/account.pt')
def account(request):
    with get_user(request, readonly=True) as user:
        if request.path.split('/')[-1] == 'feedback':
            if not user:
                return HTTPFound('/login/feedback', 302)
            else:
                return HTTPFound('/account#feedback', 302)
        else:
            if not user:
                return HTTPFound('/login/account', 302)

        js_log_level = request.registry.settings['js_log_level']
        stripe_public_api_key = request.registry.settings['stripe_public_api_key']
        js_build = request.registry.settings['js_build']

        # Backwards compatibility code
        first_name = user.get('first_name', '')
        last_name = user.get('last_name', '')
        if not first_name:
            old_name = user.get('name', '').split()
            if len(old_name) > 1:
                first_name = old_name[0]
                last_name = old_name[1]
            elif old_name:
                first_name = old_name[0]
            with get_user(request) as user:
                user['first_name'] = first_name
                user['last_name'] = last_name
                if user.get('name'):
                    del user['name']
        
        connection = MongoClient(request.registry.settings['mongo_uri'])
        db = connection['mist']
        
        user_promos = user.get('promo_codes', {})
        promo_codes = [dict_convert(promo_code)
                       for promo_code in db.promo_codes.find({}) if promo_code['title'] in user_promos]
        
        for promo_code in promo_codes:
            promo_code['description'] = describe_promo(promo_code)
            del promo_code['_id']
            del promo_code['users']
            promo_code['send_to_purchase'] = int(promo_code.get('send_to_purchase', False))
        
        current_plan = user_current_plan(user)
        if current_plan:
            current_plan['promo_code'] = dict_convert(db.promo_codes.find_one({'title': current_plan.get('promo_code', '')}))
            if not current_plan['promo_code']:
                del current_plan['promo_code']
        
        current_promo_code = current_plan.get('promo_code', {})
        if current_promo_code:
            current_promo_code['description'] = describe_promo(current_promo_code)
            del current_promo_code['_id']
            del current_promo_code['users']
            current_promo_code['send_to_purchase'] = int(current_promo_code.get('send_to_purchase', False))
        
        feedback = user.get('feedback', {})
        return {'email': user.get('email'),
                'company_name': feedback.get('company_name', ''),
                'first_name': first_name,
                'last_name': last_name,
                'country': feedback.get('country', ''),
                'number_of_servers': feedback.get('number_of_servers', ''),
                'number_of_people': feedback.get('number_of_people', ''),       
                'current_plan': current_plan,
                'user_plans': user_plans(user),
                'plans': PLANS,
                'promo_codes': promo_codes,
                'card': user.get('card', ''),
                'stripe_public_api_key': stripe_public_api_key,
                'mon_machines': get_mon_count(user),
                'js_build' : js_build,
                'js_log_level': js_log_level}


@view_config(route_name='card', request_method='POST', renderer='json')
def add_card(request, renderer='json'):
    with get_user(request) as user:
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
            return card_last4
        else:
            return Response('Error updating your card. Contact help desk', 400)


def get_mon_count(user):
    mon_machines = 0
    for b_id in user.get('backends', {}):
        backend = user['backends'][b_id]
        for m_id in backend.get('machines', {}):
            machine = backend['machines'][m_id]
            if machine.get('hasMonitoring'):
                mon_machines += 1
    return mon_machines


@view_config(route_name='purchase', request_method='POST', renderer='json')
def purchase_plan(request, renderer='json'):

    params = request.json_body
    plan=params.get('plan', '')
    promo_code_title = params.get('promo_code', '')
    # if the promo used is not already assigned, assign it:
    with get_user(request, readonly=True) as user:
        if promo_code_title and promo_code_title not in user.get('promo_codes', []):
            if user.get('plans'):
                return Response("Cannot use promo you have not been previously assigned.", 400)
            try:
                assign_promo(request, promo_code_title=promo_code_title)
            except Exception as e:
                return Response(str(e), 400)

    log.error("purchase plan")
    with get_user(request) as user:
        if not user:
            return Response('Unauthorized', 401)

        if plan not in [p.get('title') for p in PLANS]:
            return Response('Plan does not exist', 400)
        if plan == 'Enterprise':
            return Response("Contact us", 400)
        for p in PLANS:
            if p.get('title') == plan:
                PLAN = p
        log.error("plan '%s', promo '%s'", plan, promo_code_title)
        nostripe = False
        promo_code = {}
        if promo_code_title:
            if promo_code_title not in user.get('promo_codes', []):
                return Response("user doesn't have this promo_code", 400)
            connection = MongoClient(request.registry.settings['mongo_uri'])
            db = connection['mist']
            promo_codes = db.promo_codes
            promo_code = db.promo_codes.find_one({'title': promo_code_title})
            if not promo_code:
                return Response("internal server error", 500)
            if not promo_code['stripe_coupon_id']:
                nostripe = True

        log.error("nostripe %s", nostripe)

        limit = PLAN['machine_limit']
        mon_machines = get_mon_count(user)

        if mon_machines > limit:
            error_message = 'You have %d monnitored machines, but the new plan allows only %d' % (mon_machines, limit)
            return Response(error_message, 400)

        user_plans = user.get('plans', [])

        if not nostripe:
            card = params.get('token','')
            stripe.api_key = request.registry.settings['stripe_secret_api_key']
            #Check id user exists, otherwise create user
            customerId = user.get('customerId','')
            if not customerId:
                log.error("creating user in stripe")
                #create user
                customer = stripe.Customer.create(
                    description = user['email'],
                    email = user['email'],
                )
                customerId = customer.id
                user['customerId'] = customerId
            #retrieve user and update plan
            log.error("updating subscription information on stripe")
            subscription = {'plan': plan}
            if card:
                subscription['card'] = card
            if promo_code:
                subscription['coupon'] = promo_code.get('stripe_coupon_id', '')
            customer = stripe.Customer.retrieve(customerId)
            log.error("%s", customer)

            log.error("subscription: %s", subscription)
            customer.update_subscription(**subscription)

            customer = stripe.Customer.retrieve(customerId)
            log.error("%s", customer)

            user['card'] = customer['cards']['data'][0]['last4']

        if user_plans:
            user_plans[-1]['expiration'] = time()
        #expire previous plan, if it exists
        new_plan = {'started': time(), 'title': plan, 'machine_limit': PLAN.get('machine_limit'), 'promo_code': promo_code.get('title', ''), 'expiration': 0}
        if nostripe:
            new_plan['expiration'] = time() + promo_code['duration'] * 24 * 3600
        if promo_code:
            user['promo_codes'].remove(promo_code['title'])
        user_plans.append(new_plan)
        user['plans'] = user_plans
        log.debug("will now save (purchase plan)")
        return new_plan


@view_config(route_name='stripe', request_method='POST')
def receive_stripe_webhooks(request):
    "Receives stripe webhooks and performs actions"
    params = request.json_body
    hook_type = params.get('type')

    if hook_type in ['customer.subscription.deleted']:
        try:
            hook_created = params.get('created')
            hook_email = params['data']['object'].get('email', '')
            if hook_email:
                email = hook_email
            else:
                hook_customer = params['data']['object']['customer']
                mongo_uri = request.registry.settings['mongo_uri']
                connection = MongoClient(mongo_uri)
                users = connection['mist'].users
                user = users.find_one({'customerId': hook_customer})
                email = user.get('email')
            with get_user(request, email=email) as user:
                if not user:
                    action = 'stripeFailed%s' % hook_type
                    log_event(mongo_uri, email, action=action, payload=params)
                    return Response(200, 'OK')
                else:
                    if hook_type == "customer.subscription.deleted":
                        #stripe has tried 3 times to update subscription and has failed
                        user_plans = user.get('plans')
                        user_plans[-1]['expiration'] = time()
                        user['plans'] = user_plans
            log_event(mongo_uri, email, action='stripedeleteSubscription', hook_email=user['email'])
            with get_user(request, email=email) as user:
                disable_monitoring_all(request, email)	
        except Exception as e:
            action = 'stripeFailed%s' % hook_type
            log_event(mongo_uri, email='', action=action)
            log.error('Stripe -webhook exception: %s', e)

    return Response("OK", 200)
    

@view_config(route_name='account', request_method='POST', renderer='json')
def update_user_settings(request, renderer='json'):
    """User related actions
       Edit name, company name. 
       Update password
    """
    with get_user(request, ext_auth=True) as user:
        if not user:
            return Response('Unauthorized', 401)

        stripe.api_key = request.registry.settings['stripe_secret_api_key']

        try:
            params = request.json_body
        except:
            params = request.params
        action = params.get('action', '')
        if action not in ['get_trial', 'update_details', 'update_password', 'cancel_plan']:
            log.error("Update_user_settings bad action='%s'" % action)
            log.error("params = %s" % params)
            return Response("Bad request", 400)

        if user.get('feedback') is None:
            user['feedback'] = {}
        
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
                new_plan = {'started': time(), 'title': plan,
                            'machine_limit': PLAN.get('machine_limit'),
                            'expiration': time()+60*60*24*15, 'isTrial': True }
                user_plans.append(new_plan)                
                user['plans'] = user_plans
                user['first_name'] = params.get('first_name', '')
                user['last_name'] = params.get('last_name', '')
                user['feedback']['company_name'] = params.get('company_name', '')
                user['feedback']['country'] = params.get('country', '')
                user['feedback']['number_of_servers'] = params.get('number_of_servers', '')      
                user['feedback']['number_of_people'] = params.get('number_of_people', '')
                log.debug("will now save (plans)")
                return new_plan
            else:
                return Response('You are not eligible for a free trial: Please purchase a plan', 400)

        if action == 'cancel_plan':
            user_plans = user.get('plans', [])
            customerId = user.get('customerId','')
            if customerId:
                try:
                    cu = stripe.Customer.retrieve(customerId)
                    cancel = cu.cancel_subscription(at_period_end=True)
                    user_plans[-1]['expiration'] = cancel.get(
                                 'current_period_end', add_months(1))
                    #plan will be canceled then 
                except:
                    pass
            user['plans'] = user_plans
            log.debug("will now save (plans)")
            return user_plans[-1]

        if action == 'update_details':
            user['first_name'] = params.get('first_name', '')
            user['last_name'] = params.get('last_name', '')
            user['feedback']['company_name'] = params.get('company_name', '')
            user['feedback']['country'] = params.get('country', '')
            user['feedback']['number_of_servers'] = params.get('number_of_servers', '')
            user['feedback']['number_of_people'] = params.get('number_of_people', '')
            user['feedback']['hosted'] = params.get('hosted', '')
            user['feedback']['discover'] = params.get('discover', '')
            user['feedback']['satisfied'] = params.get('satisfied', '')
            user['feedback']['alternatives'] = params.get('alternatives', '')
            user['feedback']['improve'] = params.get('improve', '')
            user['feedback']['follow_up'] = params.get('follow_up', '')
            if params.get('feedback'):
                user['feedback']['submitted'] = True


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
        if current_plan.get('isTrial', False):
            current_plan['isTrial'] = 'True'
        expiration = float(current_plan.get('expiration', 0))
        if expiration and expiration < time():
            current_plan['has_expired'] = 'True'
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
        expiration = float(p.get('expiration', 0))
        if p.get('started', 0):
            action = 'started'
            action_time = datetime.date.fromtimestamp(float(p.get('started'))).isoformat()
            plan = {'Action': action, 'title': title, 'time': action_time}
            user_plans.append(dict(map(dict_convert, plan.iteritems())))
            #return str rather than unicode strings, for the sake of js  
        if expiration:
            if expiration < time():
                action = 'expired'
            else:
                action = 'will expire'
            action_time = datetime.date.fromtimestamp(float(expiration)).isoformat()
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
    with get_user(request, readonly=True) as user:
        if not user or user.get('role') != 'Admin':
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
        with get_user(request, email=email) as user:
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

            else:
                log.debug("will now save (plans)")
                user['email'] = email
                user['backends'] = {}
                user['keypairs'] = {}
                user['role'] = ''
                user['activation_key'] = activation_key
                user['registration_date'] = time()
                user['invitation_date'] = time()
                user['status'] = 'pending'

            body = request.registry.settings['invitation_email_body']
            our_url = request['HTTP_REFERER'].replace('manage','')
            body = body % (email, our_url, activation_key, our_url)
            send_email(request, subject, sender, [email], body)

    return {}


@view_config(route_name='users', renderer='json')
def users(request):
    with get_user(request, readonly=True) as user:
        if not user or user.get('role') != 'Admin':
            return Response('Unauthorized', 401)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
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
                    'first_name': user.get('first_name', None),
                    'last_name': user.get('last_name', None),
                    'feedback': user.get('feedback', []),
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
    with get_user(request, readonly=True) as user:
        if not user or user.get('role') != 'Admin':
            return Response('Unauthorized', 401)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users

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
    with get_user(request, readonly=True) as user:
        if not user or user.get('role') != 'Admin':
            return Response('Unauthorized', 401)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users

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
    with get_user(request, readonly=True) as user:
        if not user or user.get('role') != 'Admin':
            return Response('Unauthorized', 401)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']

    params = request.params
    action = params.get('action', '')               
    change_status = params.get('change_status', '')
    grant_admin = params.get('grant_admin', '')
    promo_code = params.get('promo_code', '')

    if action == 'assign_promo_code':
        try:
            assign_promo(request, email=request.matchdict['user'],
                         promo_code_title=promo_code, force=False)
                         # change force to true if you want to assign the promo
                         # even if it has previously been assisgned to the user
        except Exception as e:
            return Response(str(e), 400)
        else:
            return Response("OK", 200)

    #find user to update
    with get_user(request, email=request.matchdict['user']) as update_user:
        if not update_user:
            return Response('NotFound', 404)

        #change status
        if change_status and change_status in ['pending', 'confirmed']:
            if update_user.get('status', '') == 'pending':
                update_user['activation_date'] = time()
            update_user['status'] = change_status
            log.debug("will now save (status)")

        #make or revent admin role
        if grant_admin and grant_admin in ["0","1"]:
            if grant_admin == "1":
                update_user['role'] = 'Admin'
            elif grant_admin == "0":
                update_user['role'] = ''
            log.debug("will now save (make or revert)")

        return Response('OK', 200)


@view_config(route_name='promo_codes', request_method='POST', renderer='json')
def add_promo_code(request):
    "add promo code, for admins through the manage interface"
    with get_user(request, readonly=True) as user:
        if not user or user.get('role') != 'Admin':
            return Response('Unauthorized', 401)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users

    params = request.json_body
    try:
        plans = params['plans']
        title = params['title'].replace(' ', '')
        max_users = int(params['max_users'])
        discount = int(params['discount'])
        duration = int(params['duration']) or 30
        expiration_year = int(params['expiration']['year'])
        expiration_month = int(params['expiration']['month'])
        expiration_day = int(params['expiration']['day'])
        use_stripe = bool(params.get('stripe_coupon', ''))
        send_to_purchase = bool(params.get('send_to_purchase'))
    except:
        return Response('Make sure the parameters are valid', 503)

    if not use_stripe and discount != 100:
        return Response("Can only create non-stripe promo for 100% discount.", 400)

    if use_stripe:
        # since stripe charges monthly, stripe coupons durations is rounded up
        # to months
        duration = int(math.ceil(float(duration)/31) * 30)

    promo_codes = db.promo_codes
    promo_code = db.promo_codes.find_one({'title': title})
    if promo_code:
        return Response("Promo code with same name exists", 400)

    promo_code = {
        'plans': plans,
        'title': title,
        'users': [],
        'max_users': max_users,
        'discount': discount,
        'duration': duration,
        'expiration': float(datetime.date(expiration_year, expiration_month, expiration_day).strftime("%s")),
        'url_token' : hex(getrandbits(64))[2:-1],
        'stripe_coupon_id': title if use_stripe else '',
        'send_to_purchase': send_to_purchase
    }

    if use_stripe:
        stripe.api_key = request.registry.settings['stripe_secret_api_key']
        coupon = {
            'id': promo_code['title'],
            'duration': 'repeating',
            'duration_in_months': promo_code['duration'] / 30,
            'percent_off': promo_code['discount'],
  #          'redeem_by': int(promo_code['expiration']),
        }
        if promo_code['max_users']:
            coupon['max_redemptions'] = promo_code['max_users']
        ret = stripe.Coupon.create(**coupon)
        log.error('stripe create coupon %s', ret)

    promo_codes.save(promo_code, safe=True)

    return {
        'plans': promo_code['plans'],
        'title': promo_code['title'],
        'users': promo_code['users'],
        'maxUsers': promo_code['max_users'],
        'discount': promo_code['discount'],
        'duration': promo_code['duration'],
        'expiration': promo_code['expiration'],
        'urlToken' : promo_code['url_token'],
        'description': describe_promo(promo_code),
        'stripeCouponId': promo_code['stripe_coupon_id'],
        'sendToPurchase': promo_code['send_to_purchase']
    }


@view_config(route_name='promo_codes', request_method='GET', renderer='json')
def promo_codes(request):
    "return all promo codes, used in the admin's manage"
    with get_user(request, readonly=True) as user:
        if not user or user.get('role') != 'Admin':
            return Response('Unauthorized', 401)

    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    promo_codes = db.promo_codes
    ret = []
    for promo_code in promo_codes.find({}):
        try:
            ret.append({
                'plans': promo_code['plans'],
                'title': promo_code['title'],
                'maxUsers': promo_code['max_users'],
                'users': promo_code['users'],
                'discount': promo_code['discount'],
                'duration': promo_code['duration'],
                'expiration': datetime.date.fromtimestamp(promo_code['expiration']).isoformat(),
                'urlToken' : promo_code['url_token'],
                'description': describe_promo(promo_code),
                'stripeCouponId': promo_code['stripe_coupon_id'],
                'sendToPurchase': promo_code.get('send_to_purchase', False)
            })
        except:
            # TODO: We're dealing with an old promo here, delete it somehow
            pass
    
    return ret


@view_config(route_name='promo_code', request_method='GET', renderer='json')
def promo_code(request):
    """Get promo by title or token"""
    code = request.matchdict['promo_code']
    promo = get_promo(request, code)
    if not promo:
        promo = get_promo(request, '', code)
    if not promo:
        return Response('Promo code not found', 404)
    return {
        'plans': promo['plans'],
        'title': promo['title'],
        'discount': promo['discount'],
        'duration': promo['duration'],
        'expiration': datetime.date.fromtimestamp(promo['expiration']).isoformat(),
        'urlToken' : promo['url_token'],
        'description': describe_promo(promo),
        'sendToPurchase': promo.get('send_to_purchase', False)
    }


def splash_layout():
    renderer = get_renderer("templates/splash.pt")
    layout = renderer.implementation().macros['splash']
    return layout

@view_config(route_name='about', renderer='templates/about.pt')
def about(request):
    privacy_policy = request.registry.settings['privacy_policy']
    tos = request.registry.settings['tos']      
    return {'layout' : splash_layout(),
            'privacy_policy': privacy_policy,
            'tos': tos,}


@view_config(route_name='pricing', renderer='templates/pricing.pt')
def pricing(request):
    privacy_policy = request.registry.settings['privacy_policy']
    tos = request.registry.settings['tos']      
    return {'layout' : splash_layout(),
            'privacy_policy': privacy_policy,
            'tos': tos,}

@view_config(route_name='plans', renderer='json')
def list_plans(request):
    ret = []
    startup = {
        'title': 'Startup',
        'price': 149,
        'machines_limit': 20,
        'rules_limit': 10,
        'data_retention': 1,
        'data_retention_unit': "month"
    }

    basic = {
        'title': "Basic",
        'price': 39,
        'machines_limit': 5,
        'rules_limit': 5,
        'data_retention': 1,
        'data_retention_unit': "week"
    }

    ret.append(basic)
    ret.append(startup)

    return ret

@view_config(route_name='home', renderer='templates/home.pt')
def home(request):
    with get_user(request) as user:
        if not user:
            privacy_policy = request.registry.settings['privacy_policy']
            tos = request.registry.settings['tos']
            token = request.params.get('p', '')
            return {'layout' : splash_layout(),
                    'privacy_policy': privacy_policy,
                    'tos': tos,
                    'token': token,
                    #~ 'signup': bool(token),  # this pops up the reg form
                    }

        core_uri = request.registry.settings['core_uri']
        auth = request.registry.settings.get('auth', 0)
        js_build = request.registry.settings['js_build']
        js_log_level = request.registry.settings['js_log_level']
        google_analytics_id = request.registry.settings['google_analytics_id']

        log.warn('rendering mist.io home.pt template')
        
        return render_to_response('../../mist.io/src/mist/io/templates/home.pt',
                                  {'project': 'mist.io',
                                   'session': True,
                                   'email': user['email'],
                                   'supported_providers': SUPPORTED_PROVIDERS,
                                   'core_uri': core_uri,
                                   'auth': auth,
                                   'js_build': js_build,
                                   'js_log_level': js_log_level,
                                   'google_analytics_id': google_analytics_id,
                                   },
                                  request = request)

@view_config(route_name='login', request_method='POST', renderer='json')
@view_config(route_name='login_service', request_method='POST', renderer='json')
def login(request):
    session = request.environ['beaker.session']
    email = request.params.get('email', '').lower()
    password = sha256(request.params.get('password', '')).hexdigest()

    with get_user(request, email=email, refresh=True) as user:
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
        session.save()
        
        user['last_login'] = time()

    log_event(request.registry.settings['mongo_uri'], email, action='login')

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
    privacy_policy = request.registry.settings['privacy_policy']
    tos = request.registry.settings['tos']      
    redirect = ''
    if service.lower() == 'zendesk':
        redirect = zendesk_sso(user, return_to)
    elif service.lower() == 'account':
        redirect = '/account'
    elif service.lower() == 'feedback':
        redirect = '/feedback'
    return {'auth': True, 
            'redirect': redirect,
            }



@view_config(route_name='login', request_method='GET')
@view_config(route_name='login_service', request_method='GET')
def login_get(request):
    service = request.matchdict.get('service', '')
    return_to = request.params.get('return_to', '')
    privacy_policy = request.registry.settings['privacy_policy']
    tos = request.registry.settings['tos']      
    with get_user(request, readonly=True) as user:
        if not user:
            return render_to_response('templates/home.pt', 
                                      {'login': True, 
                                       'service':service, 
                                       'return_to':return_to,
                                       'layout' : splash_layout(),
                                       'privacy_policy': privacy_policy,
                                       'tos': tos,
                                       }, 
                                      request = request)
        if service.lower() == 'zendesk':
            return HTTPFound(zendesk_sso(user, return_to), 302)
        return HTTPFound('/', 302)


@view_config(route_name='logout')
def logout(request):
    session = request.environ['beaker.session']
    if 'su' in session:
        log.warn("Su logout")
        del session['su']
        session.save()
    else:
        log_event(request.registry.settings['mongo_uri'], session.get('email'), action='logout')
        session.delete()
    return HTTPFound('/', 302)


@view_config(route_name='register', request_method='POST')
def register(request):
    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']    
    email = request.params.get('email', '').lower()
    promo_code = request.params.get('promo_code', '')
    token = request.params.get('token', '')
    name = request.params.get('name', '')
    company_name = request.params.get('company_name', '')
    number_of_servers = request.params.get('number_of_servers', '')
    banned = request.registry.settings['banned_email_providers']
    if email.split('@')[1] in banned:
        return Response('Email provider is banned', 400)

    users = db.users
    user = users.find_one({'email': email})
    activation_key = hex(getrandbits(255))[2:-1]
    
    name = name.split()
    if len(name) > 1:
        first_name = name[0]
        last_name = name[1]
    elif name:
        first_name = name[0]
        last_name = ''
    
    if not user:
        log.debug("will now save (register)")
        feedback = {'company_name': company_name,
                    'number_of_servers': number_of_servers}
        user = {'email': email,
                'first_name': first_name,
                'last_name': last_name,
                'backends': {},
                'keypairs': {},
                'activation_key': activation_key,
                'registration_date': time(),
                'status': 'pending',
                'feedback': feedback,
                'promo_codes': []}
        users.save(user)

        no_trial = False
        if promo_code or token:
            p = get_promo(request, promo_code, token) or {}
            if p.get('send_to_purchase'):
                no_trial = True

        if not no_trial:
            # give trial, unless registering with send_to_purchase promo
            try:
                assign_promo(request, email=email, promo_code_title="TRIAL")
            except Exception as e:
                log.critical("Couldn't assign TRIAL to %s: %r", email, e)

        # give promo
        if promo_code or token:
            try:
                assign_promo(request, email=email, promo_code_title=promo_code,
                             promo_code_token=token)
            except Exception as e:
                log.error("Couldn't assign %s promo to %s: %r. "
                             "Registration failed.",
                             promo_code or token, email, e)
                #~ return Response("invalid promo code, registration failed", 400)
    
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
        uri = request.host_url + "/"
        user['status'] = 'pending'
        user['invitation_date'] = time()
        log.debug("will now save (register)")
        users.save(user, safe=True)
        message = Message(subject=subject,
                          sender=sender,
                          extra_headers=extra_headers,
                          recipients=[email],
                          body=body % (email, uri, activation_key, ip_addr, uri))
        
        try:
            log.error("sending email to user")
            request.registry['mailer'].send_immediately(message, fail_silently=False)
        except:
            log.error('Failed to send registration mail to %s' % email)
            return Response('Service Unavailable', 503)

        return Response('OK', 200)

    return Response('Found', 302)


#~ @view_config(route_name='register', request_method='GET')
#~ def register_get(request):
    #~ privacy_policy = request.registry.settings['privacy_policy']
    #~ tos = request.registry.settings['tos']
    #~ token = request.params.get('token', '')
    #~ with get_user(request, readonly=True) as user:
        #~ if not user:
            #~ return render_to_response('templates/home.pt', 
                                      #~ {'signup': True, 
                                       #~ 'layout' : splash_layout(),
                                       #~ 'privacy_policy': privacy_policy,
                                       #~ 'tos': tos,
                                       #~ 'token': token,
                                       #~ }, 
                                      #~ request = request)
        #~ else:
            #~ return home(request)


@view_config(route_name='confirm', request_method='GET')
def confirm(request):
    key = request.params.get('key', '')
    if not key:
        return Response("key missing")
    connection = MongoClient(request.registry.settings['mongo_uri'])
    users = connection['mist'].users
    user = users.find_one({'activation_key': key})
    if not user:
        return HTTPFound('/#badkey', 301)
    with get_user(request, email=user['email']) as user:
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

    with get_user(request, email=email) as user:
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

    subject = request.registry.settings['reset_password_email_subject']
    sender = request.registry.settings['email_from']
    body = request.registry.settings['reset_password_email_body']
    body=body % (email, 'https://mist.io/', key, ip_addr, request['HTTP_REFERER'])
    send_email(request, subject, sender, [email], body)

    return Response('OK', 200)


@view_config(route_name='reset_password', request_method='GET', renderer='templates/home.pt')
def reset_password_get(request):
    "User visits password reset page"
    key = request.params.get('key', '')

    (token, email) = decrypt(key, request.registry.settings['secret']).split(':')

    with get_user(request, email=email, readonly=True) as user:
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

    privacy_policy = request.registry.settings['privacy_policy']
    tos = request.registry.settings['tos']  
    return {'layout' : splash_layout(),
            'privacy_policy': privacy_policy,
            'tos': tos,
            'pw_reset': True}


@view_config(route_name='reset_password', request_method='POST')
def reset_password_post(request):
    "User visits password reset form and submits new password"
    key = request.params.get('key', '')

    (token, email) = decrypt(key, request.registry.settings['secret']).split(':')

    with get_user(request, email=email) as user:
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
        return Response('OK', 200)


@view_config(route_name='set_password', request_method='GET', renderer='templates/home.pt')
def set_password_get(request):

    "User visits confirm link and gets to the password set page"

    key = request.params.get('key', '')

    (token, email) = decrypt(key, request.registry.settings['secret']).split(':')
    with get_user(request, email=email, readonly=True) as user:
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

    privacy_policy = request.registry.settings['privacy_policy']
    tos = request.registry.settings['tos']  
    return {'layout' : splash_layout(),
            'privacy_policy': privacy_policy,
            'tos': tos,
            'pw_set': True}


@view_config(route_name='set_password', request_method='POST', renderer='json')
def set_password_post(request):
    "User visits password set form and submits password"
    key = request.params.get('key', '')
    session = request.environ['beaker.session']
    (token, email) = decrypt(key, request.registry.settings['secret']).split(':')

    with get_user(request, email=email) as user:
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

        session['email'] = email
        session.save()

    if user.get('promo_codes', []):
        promo = get_promo(request, user['promo_codes'][-1])
        return {'sendToPurchase': promo.get('send_to_purchase', False)}
    return {}

@view_config(route_name='backends', request_method='POST', renderer='json')
def add_backend(request, renderer='json'):
    """Adds a new backend.
    """
    from mist.io.views import add_backend as add_backend_io
    return add_backend_io(request)

@view_config(route_name='backend_action', request_method='DELETE', renderer='json')
def delete_backend(request, renderer='json'):
    from mist.io.views import delete_backend as delete_backend_io
    ret = delete_backend_io(request)
    if ret.status_code == 200:
        with get_user(request, readonly=True) as user:
            email = user.get('email')
        log_event(request.registry.settings['mongo_uri'], email, action='delBackend', backendId=request.matchdict['backend'])
    return ret

@view_config(route_name='backend_action', request_method='POST', renderer='json')
def toggle_backend(request):
    from mist.io.views import toggle_backend as toggle_backend_io
    return toggle_backend_io(request)

@view_config(route_name='backends', request_method='GET', renderer='json')
def list_backends(request):

    from mist.io.views import list_backends as list_backends_io
    return list_backends_io(request)


@view_config(route_name='keys', request_method='GET', renderer='json')
def list_keys(request):
    """List keys.

    It is the same as the respective mist.io view. Need to import it from
    there because mist.core handles this route now, but the code is exactly
    the same.

    """
    from mist.io.views import list_keys as list_keys_io
    return list_keys_io(request)

@view_config(route_name='keys', request_method='PUT', renderer='json')
def add_key(request):
    """Creates or edits a keypair.

    It overrides the respective mist.io view. The only diffrence is that it
    gets data from the database and updates both the session and the database.

    """
    from mist.io.views import add_key as add_key_io
    return add_key_io(request)

@view_config(route_name='key_action', request_method='DELETE', renderer='json')
def delete_key(request):
    """Deletes a keypair.

    It overrides the respective mist.io view. The only diffrence is that it
    gets data from the database and updates both the session and the database.

    If the default key gets deleted, it sets the next one as default, provided
    that at least another key exists. It returns the list of all keys after
    the deletion, excluding the private keys.

    """
    from mist.io.views import delete_key as delete_key_io
    return delete_key_io(request)

@view_config(route_name='key_action', request_method='PUT', renderer='json')
def edit_key(request):
    """Creates or edits a keypair.

    It overrides the respective mist.io view. The only diffrence is that it
    gets data from the database and updates both the session and the database.

    """
    from mist.io.views import edit_key as edit_key_io
    return edit_key_io(request)

@view_config(route_name='key_action', request_method='POST', renderer='json')
def set_default_key_request(request):
    return set_default_key(request)

@view_config(route_name='key_action', request_method='GET', request_param='action=private', renderer='json')
def get_private_key_request(request):
    return get_private_key(request)

@view_config(route_name='key_action', request_method='GET', request_param='action=public', renderer='json')
def get_public_key_request(request):
    return get_public_key(request)

@view_config(route_name='keys', request_method='POST', renderer='json')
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
    with get_user(request, readonly=True, ext_auth=True) as user:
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

        feedback = user.get('feedback', {})
        ret = {
               'current_plan': user_current_plan(user),
               'auth_key': create_ext_auth_key(user),
               'machines': [],           
               'rules': rules,
               'user_details': {
                    'name': str(user.get('first_name', '') + ' ' + user.get('last_name', '')), 
                    'company_name': str(feedback.get('company_name', '')),
                    'country': str(feedback.get('country', '')),
                    'number_of_servers': str(feedback.get('number_of_servers', '')),
                    'number_of_people': str(feedback.get('number_of_people', '')) },           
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
    
    with get_user(request, readonly=True, ext_auth=True) as user:
        if not user:
            log.warn('Unauthorized access to get_stats by %s' % user.get('email', ''))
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
    mongo_uri = request.registry.settings['mongo_uri']

    with get_user(request, email=email, ext_auth=True) as user:
        if not user:
            return Response('Unauthorized', 401)
        log.debug("Entered update_monitoring, user authenticated")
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
        except:
            return Response('Bad Request', 400)

        if action == 'enable':
            log.debug("Enabling monitoring for user=%s, backend=%s, machine=%s"  % (user.get('email', None), backend_id, machine_id))
            ret = enable_monitoring(request, user, backend_id, machine_id, backend,
                                     request.registry.settings['secret'], mongo_uri)
        else:
            log.debug("Disabling monitoring for user=%s, backend=%s, machine=%s"  % (user.get('email', None), backend_id, machine_id))
            ret = disable_monitoring(user, backend_id, machine_id,
                                      request.registry.settings['secret'], mongo_uri)
        
        return ret


def enable_monitoring(request, user, backend_id, machine_id, backend, secret, mongo_uri):   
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
    log_event(request.registry.settings['mongo_uri'], email, action='enableMon', backendId=backend_id, machineId=machine_id, payload=payload)

    ret = push_dummy_rule(users, user, machine_id, backend_id, machine_uuid, collectd_password, monitor_server.get('uri', None))
    if ret != 0:
        log.error("Cannot post dummy rule to mist.monitor")

    log.debug("enable user backends = %s" % user.get('backends', None))

    return payload


def disable_monitoring(user, backend_id, machine_id, secret, mongo_uri):

    ok = False
    if backend_id in user.get('backends'):
        backend = user['backends'][backend_id]
        if 'machines' in backend:
            machines = backend['machines']
            if machine_id in machines:
                machine = machines[machine_id]
                if 'uuid' in machine:
                    machine_uuid = machine['uuid']
                    if machine.get('hasMonitoring'):
                        ok = True
    if not ok:
        return Response("Doesn't have monitoring enabled")

    # delete all machine rules
    rules = user.get('rules', {})
    rules_to_delete = []
    for rkey in rules:
        rule = rules[rkey]
        rule_uuid = rule.get('uuid', None)
        if machine_uuid == rule_uuid:
            log.debug(" Removing rule %s as uuids match" % rkey)
            rules_to_delete.append(rkey)
            log.error("Deleting rules %s" % rules_to_delete)
    for rule_id_to_del in rules_to_delete:
        _delete_rule(user, rule_id=rule_id_to_del)

    # tell monitor server to no longer monitor this uuid
    try:
            monitor_server = machine['monitor_server']
            req = requests.delete(monitor_server['uri']+'/machines/%s' % machine_uuid)
            if req.status_code != 200:
                log.error("Monitor Server bad response in disable_monitoring")
                return Response('Service Unavailable', 503)
            log.error("Monitor server good response in disable_monitoring")
    except:
        log.error("Exception while asking monitor server in disable_monitoring")
        return Response('Service Unavailable', 503)

    machines[machine_id] = {
        'hasMonitoring': False,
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
        log.error("Cannot find entry for user %s" % email)
    else:
        user2uuid_entry['machine_list'].remove(machine_uuid)

    user2uuid.save(user2uuid_entry, safe=True)
    log_event(mongo_uri, email, action='disableMon', backendId=backend_id, machineId=machine_id)

    return {}

def disable_monitoring_all(request, email):
    secret = request.registry.settings['secret']
    mongo_uri = request.registry.settings['mongo_uri']
    with get_user(request, email=email, readonly=True) as user:
        backends = user.get('backends', {})
        for backend_id in backends:
            backend = backends[backend_id]
            machines = backend.get('machines', {})
            for machine_id in machines:
                machine = machines[machine_id]
                if machine.get('hasMonitoring'):
                    with get_user(request, email=email) as user:
                        disable_monitoring(user,
                                           backend_id, 
                                           machine_id, 
                                           secret, 
                                           mongo_uri)

def choose_monitor_server(mongo_uri):
    """Returns the server responsible for monitoring the specified machine.

    Do some nifty balancing and return the IP of the relevant monitor server.

    TODO: Replace dummy code
    """
    connection = MongoClient(mongo_uri)
    monitors = connection['mist'].monitors

    monitor = monitors.find({'status': 'active'})
    log.debug("mongo_uri = '%s', monitor = '%s' = count=%d" % (mongo_uri,monitor,monitor.count()))
    min = monitor[0]
    for i in monitor:
        if i['users'] < min['users']:
            min = i

    if min.get('_id', None):
        del min['_id']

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

    with get_user(request, readonly=True, ext_auth=True) as user:

        if not user:
            log.warn('Unauthorized access to get_stats by %s' % user['email'])
            return Response('NotFound', 404)

        backend_id = request.matchdict['backend']
        machine_id = request.matchdict['machine']

        machines = user['backends'][backend_id].get('machines',[])

        log.debug('backend id, machine id, machines: %s %s %s' % (backend_id, machine_id, machines))

        machine = None
        for m in machines:
            if m == machine_id:
                machine = machines[m]
                break

        #secret = request.registry.settings['secret']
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
    with get_user(request, readonly=True) as user:
        email = user.get('email')
    log_event(request.registry.settings['mongo_uri'], email, action='reboot', backendId=backendId, machineId=machineId)
    return ret


@view_config(route_name='machine', request_method='POST',
             request_param='action=start', renderer='json')
def start_machine(request):
    from mist.io.views import start_machine
    ret = start_machine(request)

    machineId = request.matchdict['machine']
    backendId = request.matchdict['backend']
    with get_user(request, readonly=True) as user:
        email = user.get('email')
    log_event(request.registry.settings['mongo_uri'], email, action='start', backendId=backendId, machineId=machineId)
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
    with get_user(request, readonly=True) as user:
        email = user.get('email')
    log_event(request.registry.settings['mongo_uri'], email, action='destroy', backendId=backendId, machineId=machineId)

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
    with get_user(request, readonly=True) as user:
        email = user.get('email')
    log_event(request.registry.settings['mongo_uri'], email, action='stop', backendId=backendId, machineId=machineId)
    return ret


@view_config(route_name='machines', request_method='POST', renderer='json')
def create_machine(request):
    from mist.io.views import create_machine
    ret = create_machine(request)
    with get_user(request, readonly=True) as user:
        email = user.get('email')
    log_event(request.registry.settings['mongo_uri'], email, action='create', retVal=ret)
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

@view_config(route_name='rules', request_method='POST', renderer='json')
def update_rule(request):
    """Creates or updates a rule.
    """
    with get_user(request, ext_auth=True ) as user:
        if not user:
            return Response('Unauthorized', 401)
        try:
            params = request.json_body
        except:
            params = request.params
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

        #~ if rule_id and not user['rules'].get(rule_id):
            #~ #log.error("Something terrible has happened, rules in user are %s,  rules in session are %s" % (user.get('rules'), request.environ['beaker.session']['user'].get('rules')))
            #~ log.error("Something terrible has happened, rules in user are %s,  rules in session are %s" % (user.get('rules', {}).keys(), request.environ['beaker.session']['user'].get('rules', {}).keys()))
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
            log.debug("rules_counter = %d" % user.get('rule_counter', 0))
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
            backend_id = params.get('backendId') or rule.get('backend')
            machine_id = params.get('machineId') or rule.get('machine')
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
        log.debug(payload)
        req = requests.put(monitor_post_uri, headers=headers, data=json_data)

        log.debug("I'm in update_rule and will save the rules dict: %s" % user['rules'].keys())
        ret = {'id': rule_id, 'max_value': max_value}
        return ret

def _delete_rule(user, rule_id):
    """Deletes a rule.

    """
    if not user:
        return Response('Unauthorized', 401)

    rules = user.get('rules', None)
    if not rules:
        log.error("No rules dict for user %s" % user['email'])
        return 1

    rule = rules.get(rule_id, None)
    if not rule:
        log.error("No such rule for user %s" % user['email'])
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
    
    with get_user(request, ext_auth=True) as user:
        if not user:
            return Response('Unauthorized', 401)
        ret = _delete_rule(user, rule_id)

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

%s
"""


def alert_action(request, params, action, metric, dns_name, name, public_ips, email, machine_id, template=None):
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
        log.debug("Trigger is %d" % trigger)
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
    secs = abs(int(time() - timestamp))
    m, s = divmod(secs, 60)
    h, m = divmod(m, 60)
    time_ago = ""
    if h > 0:
        time_ago += "%dh" % h
    if m > 0:
        if h > 0:
            time_ago += ", "
        time_ago += "%dm" % m
    #else:
    #    time_ago += "and %dm " % m
    if h > 0 or m > 0 and s > 0:
        time_ago += " and "
    if s > 0:
        time_ago += "%ds ago" % s

    #Not sure if we need this, leaving it commented out
    #if h == 0 and m == 0 and s == 0:
    #    time_ago += "just now"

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
    if machine_id:
        core_uri = params.get('core_uri', 'https://mist.io')
        core_uri = core_uri.replace(':443', '')
        machine_link = "%s/#/machines/%s" % (core_uri, machine_id)
    else:
        log.error("machine id is %s" % machine_id)
    if not template:
        template = alert_mail_template
    body = template % (name, hostname, rule, state, action, local_time, state, metric, formatted_value, time_ago, machine_link)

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

    alert_action(request, params, action_string, metric, dns_name, name, public_ips, email, machine_id)
    
    return 0


def reboot_action(request, backends, backend_id, machine_id, email):
    """
    """
    params = request.json_body
    trigger = params.get('trigger', -3)

    if trigger == 1:
        #FIXME: don't know what this is for. D.R.
        #dirty patch request, to reuse helpers.connect
        #~ request.environ['beaker.session']['backends'] = backends
        request.environ['beaker.session']['email'] = email
        reboot_machine(request, backend_id, machine_id, email=email)
    return 0


def destroy_action(request, backends, backend_id, machine_id, email):
    """
    """
    params = request.json_body
    trigger = params.get('trigger', -3)

    if trigger == 1:
        #FIXME: don't know what this is for. D.R.
        #dirty patch request, to reuse helpers.connect
        #~ request.environ['beaker.session']['backends'] = backends
        request.environ['beaker.session']['email'] = email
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
        alert_action(request, params, "Disable monitoring", "Monitoring stats", dns_name, name, public_ips, email, machine_id)
    else:
        alert_action(request, params, "Alert", "Monitoring stats", dns_name, name, public_ips, email, machine_id)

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
        log.debug("Handle no data case, for user-added rules")
        return nodata_action(request, metric, dns_name, name, public_ips, email, backends, backend_id, machine_id)

    notified = params.get('notified', None)
    trigger = params.get('trigger', -2)
    if action == 'alert':
        if notified == 0 and trigger == 1:
            # FIXME: we get here to say OK, but we havent notified for a warning :S
            # BUG BUG BUG BUG
            log.error("Hit on a bug due to alert/rules inconsistency")
        alert_action(request, params, action, metric, dns_name, name, public_ips, email, machine_id)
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
            alert_action(request, params, action_string, metric, dns_name, name, public_ips, email, machine_id)
    elif action == 'destroy':
            log.debug("DESTROY machine %s (%s) for user %s " % (name, machine_uuid, email))
            if int(notified) == 1 or trigger != 1 :
                ret = destroy_action(request, backends, backend_id, machine_id, email)
                if ret == 1:
                    return Response('Backend not found', 404)
                else:
                    action_string = "%s" % action
                    alert_action(request, params, action_string, metric, dns_name, name, public_ips, email, machine_id)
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
     return float(datetime.date(year,month,day).strftime("%s"))

@view_config(route_name='memcache', request_method='GET', renderer='json')
def memcache_view(request):
    """ 
    Special view to debug our caching mechanism
    """

    return Response('Comment out to enable', 401)

    with get_user(request, readonly=True) as user:
        if not user or user.get('role') != 'Admin':
            return Response('Unauthorized', 401)
    
        key = str(request.matchdict['key'])
        user_key = str("%s:%s" % (user['email'], 'user'))
        cache_host = request.registry.settings['memcached_host']
        cache = memcache.Client(cache_host)
        value = cache.get(key)
        user_value = cache.get(user_key)
        for b in user_value.get('backends', {}):
            for m in user_value['backends'][b].get('machines', {}):
                if user_value['backends'][b]['machines'][m].get('monitor_server'):
                    del user_value['backends'][b]['machines'][m]['monitor_server']['_id']

        #response = "cache['%s'] = <br />%s <br /><br /><hr />cache['%s'] = <br />%s" % (key, value, user_key, user_value)
        if user_value.get('_id'):
            del user_value['_id'] #= dict(user_value['_id'])
        if value and value.get('_id'):
            del value['_id'] #= dict(value['_id'])

    return {key:value, user_key: user_value}

@view_config(route_name='images', request_method='POST', renderer='json')
def list_specific_images(request):
    return list_images(request)

@view_config(route_name='images', request_method='GET', renderer='json')
def list_images(request):
    from mist.io.views import list_images as list_images_io
    return list_images_io(request)

@view_config(route_name='image', request_method='POST', renderer='json')
def star_image(request):
    """Toggle image as starred."""
    from mist.io.views import star_image as star_image_io
    return star_image_io(request)


@view_config(route_name='su', request_method='GET')
def su(request):
    # check requesting user
    with get_user(request, readonly=True) as user:
        if not user or user.get('role') != 'Admin':
            return Response('Unauthorized', 401)

    # check requested user
    session = request.environ['beaker.session']
    params = request.params
    email = params.get('email')
    if not email:
        return Response("Bad request", 400)
    with get_user(request, email=email, readonly=True) as user:
        if not user:
            return Response('Not Found')

    # set su flag
    session['su'] = email
    session.save()
    log.warn('Su login')
    return HTTPFound('/')
