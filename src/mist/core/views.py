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

from time import time
import datetime
import calendar
from hashlib import sha256
from random import getrandbits
from logging import getLogger

from pyramid.view import view_config
from pyramid.httpexceptions import HTTPFound
from pyramid.response import Response
from pyramid.renderers import render_to_response
from pyramid.renderers import get_renderer

from pyramid_mailer.message import Message
from pymongo import MongoClient


#~ from mist.io.helpers import generate_backend_id
#~ from mist.io.helpers import get_keypair
from mist.io.config import SUPPORTED_PROVIDERS
from mist.io.views import associate_key, disassociate_key



#~ from mist.core.helpers import set_default_key

from mist.core.helpers import encrypt
from mist.core.helpers import decrypt
from mist.core.helpers import clear_cache
from mist.core.helpers import log_event
from mist.core.helpers import zendesk_sso
from mist.core.helpers import get_user, create_ext_auth_key

log = getLogger(__name__)

OK = Response("OK", 200)

from mist.core.helpers import user_from_request, user_from_email, user_from_field
from mist.core.helpers import params_from_request, ip_from_request
from mist.core.helpers import send_email, curr_plan_as_dict

from mist.io.exceptions import *
from mist.core.exceptions import *

from mist.core import config
import mist.io.methods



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

    user = user_from_email(email)
    if not (user.status == 'confirmed' and user.password == password):
        raise UserUnauthorizedError(email)

    feedback = user.get('feedback', {})
    return {
        'auth_key': create_ext_auth_key(user),
        'current_plan': curr_plan_as_dict(user),
        'user_details': {
            'name': user.first_name + ' ' + user.last_name,
            'company_name': user.feedback.company_name,
            'country': user.feedback.country,
            'number_of_servers': user.feedback.number_of_server,
            'number_of_people': user.feedback.number_of_people
        }
    }


@view_config(route_name='manage', renderer='templates/manage.pt')
def manage(request):
    """Manage app main view."""
    user = user_from_request(request, admin=True, redirect=True)
    return {'js_build' : config.JS_BUILD, 'js_log_level': config.JS_LOG_LEVEL}


@view_config(route_name='feedback', renderer='templates/account.pt')
@view_config(route_name='account', renderer='templates/account.pt')
def account(request):
    """Account view."""
    user = user_from_request(request, redirect=True)
    if request.path.split('/')[-1] == 'feedback':
        return HTTPFound('/account#feedback')
    return {
        'email': user.email,
        'company_name': user.feedback.company_name,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'country': user.feedback.country,
        'number_of_servers': user.feedback.number_of_servers,
        'number_of_people': user.feedback.number_of_people,
        'current_plan': curr_plan_as_dict(user),
        'user_plans': user_plans(user),
        'plans': config.PLANS,
        'card': user.card,
        'stripe_public_api_key': config.STRIPE_PUBLIC_APIKEY,
        'mon_machines': get_mon_count(user),
        'js_build' : config.JS_BUILD,
        'js_log_level': config.JS_LOG_LEVEL
    }


@view_config(route_name='card', request_method='POST', renderer='json')
def add_card(request):
    """Add a credit card to a user's account in stripe."""
    user = user_from_request(request)
    params = params_from_request(request)
    card = params.get('token', '')
    if not card:
        raise RequiredParameterMissingError('token')
    mist.core.methods.add_card(user, card)
    return user.card


@view_config(route_name='purchase', request_method='POST', renderer='json')
def purchase_plan(request):
    """Subscribe to a plan via stripe."""
    user = user_from_request(request)
    params = params_from_request(request)
    plan_title = params.get('plan')
    card = params.get('token')
    if not plan_title:
        raise RequiredParameterMissingError('plan')
    mist.core.methods.purchase_plan(user, plan_title, card)
    return OK


@view_config(route_name='stripe', request_method='POST')
def receive_stripe_webhooks(request):
    """Receive stripe webhooks and performs actions.

    Currently we only treat subscription cancelation notifications.

    """
    params = params_from_request(request)
    hook_type = params.get('type')
    if hook_type not in ['customer.subscription.deleted']:
        # we don't treat this hook
        return OK
    try:
        hook_created = params.get('created')
        hook_email = params['data']['object'].get('email', '')
        if hook_email:
            email = hook_email
            user = user_from_email(request, email)
            if not user:
                msg = "Couldn't find user with email='%s'" % email
                log.error(msg)
                raise NotFoundError(msg)
        else:
            hook_customer = params['data']['object']['customer']
            user = user_from_field(request, 'customerId', hook_customer)
            if not user:
                msg = "Couldn't find user with customerId='%s'" % hook_customer
                log.error(msg)
                raise NotFoundError(msg)
        if hook_type == "customer.subscription.deleted":
            # stripe has tried 3 times to update subscription and has failed
            with user.lock_n_load():
                user.plans[-1].expiration = time()
                user.save()
        log_event(user.email, action=hook_type)
        disable_monitoring_all(user)
    except Exception as e:
        action = 'stripeFailed%s' % hook_type
        log_event(email='', action=action)
        log.error('Stripe -webhook exception: %s', e)
    return OK


@view_config(route_name='account', request_method='POST', renderer='json')
def update_user_settings(request):
    """User related actions
       Edit name, company name.
       Update password
    """

    user = user_from_request(request)
    params = params_from_request(request)
    stripe.api_key = config.STRIPE_SECRET_APIKEY

    action = params.get('action')
    actions = ['update_details', 'update_password', 'cancel_plan']
    if action not in actions:
        log.error("Update_user_settings bad action='%s'", action)
        raise BadRequestError('action')

    if action == 'cancel_plan':
        mist.core.methods.cancel_plan(user)
        return user.plans[-1] # FIXME

    if action == 'update_details':
        with user.lock_n_load():
            user.first_name = params.get('first_name', '')
            user.last_name = params.get('last_name', '')
            user.feedback.company_name = params.get('company_name', '')
            user.feedback.country = params.get('country', '')
            user.feedback.number_of_servers = params.get('number_of_servers', '')
            user.feedback.number_of_people = params.get('number_of_people', '')
            user.feedback.hosted = params.get('hosted', '')
            user.feedback.discover = params.get('discover', '')
            user.feedback.satisfied = params.get('satisfied', '')
            user.feedback.alternatives = params.get('alternatives', '')
            user.feedback.improve = params.get('improve', '')
            user.feedback.follow_up = params.get('follow_up', '')
            if params.get('feedback'):
                user.feedback.submitted = True
            user.save()
        return OK

    if action == 'update_password':
        current_password = params.get('current_password', '')
        password = params.get('password', '')
        if not current_password or \
                user.password != sha256(current_password).hexdigest():
            raise UnauthorizedError("Wrong current password.")
        if not password:
            raise RequiredParameterMissingError("Password can not be blank")
        else:
            with user.lock_n_load():
                user.password = sha256(params['password']).hexdigest()
                user.save()
        return OK


@view_config(route_name='users', renderer='json')
def users(request):
    """Return all users. (used in manage app, available only to admins."""
    with get_user(request, readonly=True) as user:
        if not user or user.get('role') != 'Admin':
            return Response('Unauthorized', 401)

    connection = MongoClient(config.MONGO_URI)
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
                    'plan': curr_plan_as_dict(user),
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

    connection = MongoClient(config.MONGO_URI)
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


@view_config(route_name='user_actions', request_method='DELETE',
             renderer='json')
def delete_user(request, renderer='json'):
    "Delete a user, only for admins, accessible from manage app."
    user = user_from_request(request, admin=True)
    email = request.matchdict['user']
    user = user_from_email(email)
    with user.lock_n_load():
        user.delete()
    return OK


@view_config(route_name='user_actions', request_method='POST', renderer='json')
def update_user(request, renderer='json'):
    """Perform user related actions, only for admins.
       Currently supports change status, from pending to confirmed and vice versa,
       grant/prohibit admin role
    """
    with get_user(request, readonly=True) as user:
        if not user or user.get('role') != 'Admin':
            return Response('Unauthorized', 401)

    connection = MongoClient(config.MONGO_URI)
    db = connection['mist']
    users = db.users

    #find user to update
    with get_user(request, email=request.matchdict['user']) as update_user:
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
            ret =  {'plan': promo_code_plan, 'plans': user_plans(update_user)}
            return ret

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


def splash_layout():
    """Really unsure about how this works."""
    renderer = get_renderer("templates/splash.pt")
    layout = renderer.implementation().macros['splash']
    return layout


@view_config(route_name='about', renderer='templates/about.pt')
def about(request):
    return {'layout' : splash_layout(),
            'privacy_policy': config.PRIVACY_POLICY,
            'tos': config.TOS}


@view_config(route_name='pricing', renderer='templates/pricing.pt')
def pricing(request):
    """User visits pricing page."""
    return {'layout' : splash_layout(),
            'privacy_policy': config.PRIVACY_POLICY,
            'tos': config.TOS}


@view_config(route_name='home', renderer='templates/home.pt')
def home(request):
    """User visits home page.

    Redirect to mist app if logged in, splash page otherwise.

    """
    try:
        user = user_from_request(request)
    except UserUnauthorizedError:
        return {'layout' : splash_layout(),
                'privacy_policy': config.PRIVACY_POLICY,
                'tos': config.TOS}

    return render_to_response(
        '../../mist.io/src/mist/io/templates/home.pt',
        {
            'project': 'mist.io',
            'session': True,
            'email': user.email,
            'supported_providers': config.SUPPORTED_PROVIDERS,
            'core_uri': config.CORE_URI,
            'auth': config.AUTH,
            'js_build': config.JS_BUILD,
            'js_log_level': config.JS_LOG_LEVEL,
            'google_analytics_id': config.GOOGLE_ANALYTICS_ID
        },
        request=request
    )


@view_config(route_name='login', request_method='POST', renderer='json')
@view_config(route_name='login_service', request_method='POST', renderer='json')
def login(request):
    """User posts authentication credentials (email, password).

    If there is a 'return_to' parameter the user will be redirected to this
    local url upon successfull authentication.

    There is also an optional 'service' parameter, mainly meant to be used for
    SSO. Currently the only valid value for 'service' is 'zendesk'.

    """
    session = request.environ['beaker.session']
    params = params_from_request(request)
    email = params.get('email')
    password = params.get('password')
    if not email:
        raise RequiredParameterMissingError('email')
    if not password:
        raise RequiredParameterMissingError('password')
    email = email.lower()
    password = sha256(password).hexdigest()

    user = user_from_email(email)
    if not user.status == 'confirmed' or password != user.password:
        raise UserUnauthorizedError()
    session['email'] = user.email
    session.save()
    with user.lock_n_load():
        user.last_login = time()
        user.save()
    log_event(user.email, action='login')

    service = request.matchdict.get('service') or params.get('service') or ''
    return_to = request.params.get('return_to', '')
    redirect = ''
    if not service:
        # TODO: check that return_to is a local url
        redirect = return_to
    elif service.lower() == 'zendesk':
        redirect = zendesk_sso(user, return_to)
    else:
        raise BadRequestError("Invalid service '%s'." % service)
    return {'auth': True, 'redirect': redirect}


@view_config(route_name='login', request_method='GET',
             renderer='templates/home.pt')
@view_config(route_name='login_service', request_method='GET',
             renderer='templates/home.pt')
def login_get(request):
    """User visits login form.

    If there is a 'return_to' parameter the user will be redirected to this
    local url upon successfull authentication.

    There is also an optional 'service' parameter, mainly meant to be used for
    SSO. Currently the only valid value for 'service' is 'zendesk'.

    """
    service = request.matchdict.get('service', '')
    params = params_from_request(request)
    return_to = params.get('return_to', '')
    try:
        user = user_from_request(request)
        if not service:
            return HTTPFound('/')
        if service.lower() == 'zendesk':
            return HTTPFound(zendesk_sso(user, return_to))
        raise BadRequestError("Invalid service '%s'." % service)
    except UserUnauthorizedError:
        return {'login': True, 'service': service, 'return_to': return_to}


@view_config(route_name='logout')
def logout(request):
    """User logs out.

    If user is an admin under su, he returns to his regular user.

    """
    session = request.environ['beaker.session']
    if 'su' in session:
        log.warn("Su logout")
        del session['su']
        session.save()
    else:
        log_event(session.get('email'), action='logout')
        session.delete()
    return HTTPFound('/')


@view_config(route_name='register', request_method='POST')
def register(request):
    """New user signs up."""
    params = params_from_request(request)
    email = params.get('email').lower()
    promo_code = params.get('promo_code')
    name = params.get('name')
    company_name = params.get('company_name')
    number_of_servers = params.get('number_of_servers')

    if not email:
        raise RequiredParameterMissingError('email')
    if not name:
        raise RequiredParameterMissingError('name')
    if not company_name or number_of_servers:
        raise RequiredParameterMissingError('user details')

    try:
        user = user_from_email(email)
    except UserNotFoundError:
        user = None
    if user and user.status != 'pending':
        raise ConflictError("User already registered.")

    if not user:
        # if not user, create him (if user, just resend conf email)
        if email.split('@')[1] in config.BANNED_EMAIL_PROVIDERS:
            raise MethodNotAllowedError("Email provider is banned.")

        user = User()
        user.email = email
        name = name.split()
        user.first_name = first_name = name[0]
        user.last_name = name[1] if len(name) > 1 else ''
        user.registration_date = time()
        user.status = 'pending'
        user.feedback.company_name = company_name
        user.feedback.number_of_servers = number_of_servers
        user.create()

    sender = config.EMAIL_FROM
    headers = {'Date': formatdate()}
    subject = config.CONFIRMATION_EMAIL_SUBJECT
    body = config.CONFIRMATION_EMAIL_BODY % (email,
                                             request['HTTP_REFERER'],
                                             user.activation_key,
                                             ip_from_request(request),
                                             request['HTTP_REFERER'])
    if send_email(request, subject, sender, user.email, body):
        return OK
    raise ServiceUnavailableError()


@view_config(route_name='confirm', request_method='GET')
def confirm(request):
    """Confirm a user's email address when signing up.

    After registering, the user is sent a confirmation email to his email
    address with a link containing a token that directs the user to this view
    to confirm his email address.

    """
    params = params_from_request(request)
    key = request.params.get('key')
    if not key:
        raise RequiredParameterMissingError('key')

    try:
        user = user_from_field('activation_key', key)
    except UserNotFoundError:
        return HTTPFound('/#badkey')
    if not user.status == 'pending' or user.password:
        return HTTPFound('/#alreadyconfirmed')

    token = hex(getrandbits(255))[2:-1]
    key = encrypt("%s:%s" % (token, user.email), config.SECRET)
    with user.lock_n_load():
        user.status = 'confirmed'
        user.activation_date = time()
        user.password_set_token = token
        user.password_set_token_created = time()
        user.last_login = time()
        log.debug("will now save (register)")
        user.save()

    return HTTPFound('/set_password?key=%s' % key)


@view_config(route_name='forgot_password', request_method='POST')
def forgot_password(request):
    """User visits password forgot form and submits his email."""
    params = params_from_request(request)
    email = params.get('email')
    user = user_from_email(email)
    if user.status != 'confirmed':
        raise MethodNotAllowedError()

    token = hex(getrandbits(255))[2:-1]
    with user.lock_n_load():
        user.password_reset_token = token
        user.password_reset_token_created = time()
        user.password_reset_token_ip_addr = ip_from_request(request)
        log.debug("will now save (forgot)")
        user.save()

    subject = config.RESET_PASSWORD_EMAIL_SUBJECT
    body = config.RESET_PASSWORD_EMAIL_BODY
    sender = config.EMAIL_FROM
    body = request.registry.settings['reset_password_email_body']
    body = body % (user.email,
                   'https://mist.io/',
                   encrypt("%s:%s" % (token, email), config.SECRET),
                   user.password_reset_token_ip_addr,
                   request['HTTP_REFERER'])
    if not send_email(request, subject, sender, [email], body):
        raise ServiceUnavailableError()
    return OK


@view_config(route_name='reset_password')
def reset_password(request):
    """User visits reset password form and posts his email address."""
    params = params_from_request(request)
    key = params.get('key')
    (token, email) = decrypt(key, config.SECRET).split(':')
    user = user_from_email(email)
    if user.status != 'confirmed':
        # this shouldn't ever happen, but still...
        raise MethodNotAllowedError()
    if token != user.password_reset_token:
        raise BadRequestError("Invalid reset password token.")
    delay = time() - user.password_reset_token_created
    if delay > config.RESET_PASSWORD_EXPIRATION_TIME:
        raise MethodNotAllowedError("Password reset token has expired.")

    if request.method == 'GET':
        return render_to_response(
            'templates/home.pt',
            {
                'layout' : splash_layout(),
                'privacy_policy': config.PRIVACY_POLICY,
                'tos': config.TOS,
                'pw_reset': True
            },
            request=request
        )
    elif request.method == 'POST':
        password = params.get('password')  # TODO: Confirm password in js
        if not password:
            raise RequiredParameterMissingError('password')
        #change password
        with user.lock_n_load():
            user.password = sha256(password).hexdigest()
            user.password_reset_token_created = 0
        return OK
    raise BadRequestError("Bad method %s" % request.method)


@view_config(route_name='set_password')
def set_password(request):
    """User visits confirm link and sets password."""
    params = params_from_request(request)
    key = params.get('key', '')
    if not key:
        raise RequiredParameterMissingError('key')
    (token, email) = decrypt(key, config.SECRET).split(':')
    user = user_from_email(email)
    if user.status != 'confirmed':
        raise MethodNotAllowedError()
    if token != user.password_set_token:
        raise BadRequestError("invalid set password token.")
    delay = time() - user.password_set_token_created
    if delay > config.RESET_PASSWORD_EXPIRATION_TIME:
        raise MethodNotAllowedError("Password set token has expired.")

    if request.method == 'GET':
        return render_to_response(
            'templates/home.pt',
            {
                'layout' : splash_layout(),
                'privacy_policy': config.PRIVACY_POLICY,
                'tos': config.TOS,
                'pw_set': True
            },
            request=request
        )
    elif request.method == 'POST':
        password = params.get('password')  # TODO: Confirm password in js
        if not password:
            raise RequiredParameterMissingError('password')
        # set password
        with user.lock_n_load():
            user.password = sha256(password).hexdigest()
            user.password_set_token_created = 0
            user.save()
        # log in user
        session = request.environ['beaker.session']
        session['email'] = email
        session.save()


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
    """Check which machines have monitoring enabled."""

    #~ user = user_from_request(request)
    #~ for rule_id in user.rules:
        #~ rule = user.rules[rule_id]
        #~ if rule.metric == 'network-tx':
            #~ max_value = 12500
        #~ elif rule.metric == 'disk-write':
            #~ max_value = 30000
        #~ else:
            #~ max_value = 100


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
               'current_plan': curr_plan_as_dict(user),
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


@view_config(route_name='loadavg', request_method='GET')
def get_loadavg(request, action=None):
    """Get the loadavg png displayed in the machines list view."""
    backend_id = request.matchdict['backend']
    machine_id = request.matchdict['machine']
    params = params_from_request(request)
    start = params.get('start')
    stop = params.get('stop')
    user = user_from_request(request)
    img = mist.core.methods.get_loadavg(user, backend_id, machine_id,
                                        start, stop)
    return Response(img, content_type='image/png', request=request)


@view_config(route_name='update_monitoring', request_method='POST',
             renderer='json')
def update_monitoring(request):
    """Enable/disable monitoring for this machine."""

    user = user_from_request(request, ext_auth=True)
    params = params_from_request(request)
    backend_id = request.matchdict['backend']
    machine_id = request.matchdict['machine']
    action = params.get('action')
    if not action:
        raise RequiredParameterMissingError('action')

    # backend not found, perhaps standalone io is trying to enable monitoring
    # for a machine using the hosted service. in that case, we should have
    # backend's info in params.
    if backend_id not in user.backends:
        backend = Backend()
        try:
            b_id = mist.io.methods.add_backend(user, '',
                                               params['backend_provider'],
                                               params['backend_apikey'],
                                               params['backend_apisecret'],
                                               '', '')
        except KeyError:
            raise BackendNotFoundError(backend_id)
        log.info("Recieved backend's information from standalone io.")
        if b_id != backend_id:
            raise BadRequestError("backend id %s is invalid." % backend_id)

    if action == 'enable':
        log.info("Enabling monitoring for %s, backend %s, machine %s",
                 user.email, backend_id, machine_id)
        name = params.get('name')
        dns_name = params.get('dns_name')
        public_ips = params.get('public_ips')
        mist.core.methods.enable_monitoring(user, backend_id, machine_id,
                                            name, dns_name, public_ips)
        machine = user.backends[backend_id].machines[machine_id]
        monitor_uri = machine.monitor_server.uri
        return {
            'uuid': machine.uuid,
            'passwd': machine.collectd_password,
            'monitor_server': urlparse.urlparse(monitor_uri).hostname
        }
    else:
        log.debug("Disabling monitoring for %s, backend %s, machine %s",
                  user.email, backend_id, machine_id)
        mist.core.methods.disable_monitoring(user, backend_id, machine_id)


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


#FIXME: changed to json from jsonp. expect to cause issues with standalone io
@view_config(route_name='stats', request_method='GET', renderer='json')
def get_stats(request):
    """Get all monitor data for this machine

    We contact the monitor server to get all collected data for a certain
    machine. We send tha data to the client to draw them (js).

    """
    params = params_from_request(request)
    start = params.get('start')
    stop = params.get('stop')
    step = params.get('step')
    expression = params.get('expression')
    backend_id = request.matchdict['backend']
    machine_id = request.matchdict['machine']
    user = user_from_request(request)
    return mist.core.methods.get_stats(user, backend_id, machine_id,
                                       start, stop, step, expression)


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


def alert_action(user, rule_id, value, trigger,
                 backend_id='', machine_id='', action=''):
    """Notify user that alert was triggered.

    params:
        user: The user object of the user whose alert is being triggered.
        rule_id: The id of the rule triggered. None if it's a dummy rule.
        value: The current value of the rules metric. None if no data alert.
        backend_id, machine_id: Required iff rule_id is None.
        action: Optional, will override the action string sent by email
        trigger: Not sure what this is, but it sure is required.
    """

    if rule_id:
        # not a dummy rule
        rule = user.rules[rule_id]
        backend_id = rule.backend
        machine_id = rule.machine
    machine = user.backends[backend_id].machines[machine_id]

    if value is None:
        # no data alert
        if not rule_id:
            # dummy rule
            condition = "No data"
            metric = "Monitoring data"
            value = "unavailable"
        else:
            # no data for user defined rule
            condition = "Monitoring data unavailable"
            metric = "Monitoring data"
            value = "unavailable"
    else:
        # regular alert
        condition = "%s %s %s for %s seconds" % (rule.metric,
                                                 rule.operator,
                                                 rule.value,
                                                 rule.time_to_wait)
        if not action:
            action = rule.action
        metric = rule.metric

    state = "OK" if trigger == 0 else "WARNING"
    # calculate nice host label
    ips = ", ".join(machine.public_ips)
    hostname = machine.dns_name if machine.dns_name != 'n/a' else ''
    if not hostname:
        host = ips
    else:
        host = "%s (%s)" % (hostname, ips)

    # calculate current time in human readable format
    local_time = datetime.datetime.now().strftime('%a, %d %b %Y %H:%M:%S')
    local_time = "%s PDT (UTC-7)" % local_time

    # calculate time ago in human readable format
    secs = abs(int(time() - timestamp))
    mins, secs = divmod(secs, 60)
    hours, mins = divmod(mins, 60)
    time_ago = ""
    if hours:
        time_ago += "%dh" % hours
    if mins:
        time_ago += "%dm" % mins
    if secs:
        time_ago += "%ds" % secs
    if time_ago:
        time_ago += " ago"
    else:
        time_ago = "just now"

    if metric == 'cpu':
        formatted_value = '%s%%' % int(value * 100)
    elif metric == 'ram':
        formatted_value = '%s%%' % int(value)
    elif metric == 'network-tx' or metric == 'disk-write':
        formatted_value = '%s KB/s' % int(value / 1000)
    else:
        formatted_value = '%s' % value

    machine_link = "%s/#/machines/%s" % (config.CORE_URI, machine_id)

    # construct email
    sender = 'alert@mist.io'
    subject = "[mist.io] *** %s *** from %s: %s" % (state,
                                                    machine.name,
                                                    metric)
    body = config.ALERT_EMAIL_BODY % (machine.name,
                                      host,
                                      condition,
                                      state,
                                      action,
                                      local_time,
                                      state,
                                      metric,
                                      formatted_value,
                                      time_ago,
                                      machine_link)

    return send_email(subject, sender, user.email, body)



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
    """Takes action based on a rule being triggered."""
    session = request.environ['beaker.session']
    params = params_from_request(request)
    machine_uuid = params.get('machine_uuid')
    machine_password = params.get('machine_password')
    rule_id = params.get('rule_id')
    description = params.get('description')
    notified = int(params.get('notified'))
    trigger = int(params.get('trigger', -2))
    timestamp = params.get('timestamp')
    time_to_wait = params.get('time_to_wait')
    value = params.get('value')
    # params used in case of dummy rule
    metric = params.get('metric')
    backend_id = params.get('backend_id')
    machine_id = params.get('machine_id')

    if not machine_uuid:
        raise RequiredParameterMissingError('machine_uuid')
    if not rule_id:
        raise RequiredParameterMissingError('rule_id')
    user = user_from_uuid(machine_uuid)
    machine = user.backends[backend_id].machines[machine_id]

    # Making sure we get triggered by mist.alert. If we don't auth
    # we'll have malicious users triggering arbitrary rules :S
    # FIXME: do proper auth, don't just compare the plaintext password :S
    if machine_password != machine.collectd_password:
        raise UnauthorizedError()

    # Check for dummy rules and NODATA alerts
    if rule_id not in user.rules:
        if 'NO DATA' in description:
            # dummy rule triggered
            log.info("Dummy rule triggered for user %s.", user.email)
            return nodata_action()    # FIXME
        raise NotFoundError("Rule '%s'." % rule_id)
    rule = user.rules[rule_id]
    if 'NO DATA' in description:
        # user defined rule got no data
        log.info("User defined rule '%s' for user '%s' got no data.",
                 rule_id, user.email)
        return nodata_action(user, rule.backend_id, rule.machine_id) # FIXME

    # Process alert
    if rule.action == 'alert':
        if notified == 0 and trigger == 1:
            # FIXME: we get here to say OK, but we haven't notified
            # for a warning :S
            log.error("Hit on a bug due to alert/rules inconsistency.")
        alert_action(user, rule_id, value, trigger)
    elif rule.action == 'command':
        log.info("Executing command '%s' for machine with uuid '%s' for user "
                 "%s", rule.command, machine.uuid, user.email)
        mist.io.methods.ssh_command(user, backend_id, machine_id,
                                    machine.public_ips[0], rule.command)
    elif rule.action == 'reboot':
        if notified == 1 or trigger != 1:
            log.info("Rebooting machine with uuid '%s' for user '%s'.",
                     machine.uuid, user.email)
            try:
                mist.io.methods.reboot_machine(user,
                                               rule.backend_id,
                                               rule.machine_id)
            except Exception as exc:
                log.error("Error %r rebooting machine with uuid '%s' for user "
                          "'%s'.", exc, machine.uuid, user.email)
        alert_action()
    elif rule.action == 'destroy':
        pass
    else:
        log.error("Invalid rule action: '%s'.", rule.action)
        raise BadRequestError("Invalid rule action: '%s'." % rule.action)


def add_months(months):
     "add a month from today and return time in epoch seconds"
     sourcedate = datetime.datetime.now()
     month = sourcedate.month - 1 + int(months)
     year = sourcedate.year + month / 12
     month = month % 12 + 1
     day = min(sourcedate.day,calendar.monthrange(year,month)[1])
     return float(datetime.date(year,month,day).strftime("%s"))


@view_config(route_name='su', request_method='GET')
def su(request):
    """Impesonate another user.

    This allows an admin to take the identity of any other user. It is meant to
    be used strictly for debugging. You can return to your regular user simply
    by logging out. This won't affect the last login time of the actual user.
    An email should be immediately sent out to the team, notifying of the 'su'
    action for security reasons.

    """
    user = user_from_request(request, admin=True)
    params = params_from_request(request)
    email = params.get('email')
    if not email:
        raise RequiredParameterMissingError('email')
    user = user_from_email(email)
    session = request.environ['beaker.session']
    session['su'] = email
    session.save()
    #TODO: notify team about admin using su
    return HTTPFound('/')
