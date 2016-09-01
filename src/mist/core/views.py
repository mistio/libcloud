import os
import requests
import json
import copy
import urllib
import traceback
import random
import string

from time import time
from datetime import date

import stripe
from stripe.error import StripeError

from pyramid.httpexceptions import HTTPFound
from pyramid.response import Response
from pyramid.response import FileResponse
from pyramid.renderers import render_to_response, get_renderer

import mist.io.views
import mist.io.methods
import mist.core.methods
from mist.core.methods import add_script_validate, edit_script_validate
from mist.core.methods import filter_list_logs

from mist.core import config
from mist.core import tasks

from mist.core.exceptions import *

from mist.core.helpers import mac_sign, mac_verify
from mist.core.helpers import encrypt, decrypt
from mist.core.helpers import log_event, get_log_events
from mist.core.helpers import view_config
from mist.core.helpers import user_from_field
from mist.core.helpers import params_from_request, ip_from_request
from mist.core.helpers import send_email, curr_plan_as_dict
from mist.core.helpers import get_subscription_history
from mist.core.helpers import has_beta_access
from mist.core.helpers import initiate_social_auth_request
from mist.core.helpers import get_resource_model
from mist.core.helpers import get_all_user_plan_info
from mist.io.helpers import trigger_session_update

from mist.core.auth.models import get_secure_rand_token

from mist.core.cloud.models import Cloud
from mist.core.cloud.models import Machine
from mist.core.keypair.models import Keypair
from mist.core.script.models import Script

from mist.core.rbac.models import Rule
from mist.core.user.models import User
from mist.core.user.models import Promo
from mist.core.user.models import Organization
from mist.core.user.models import Team
from mist.core.user.models import MemberInvitation

from mist.core.user.methods import get_all_users
from mist.core.user.methods import get_users_count
from mist.core.user.methods import get_all_promos
from mist.core.user.methods import register_user

from mist.core.ibm_subscription import SubscriptionManager
from mist.core.oid import OpenIdAuthentication
from openid.consumer.discover import DiscoveryFailure
from bson.objectid import ObjectId

import mongoengine as me
from mongoengine import Q
from mongoengine import DoesNotExist
from mongoengine import ValidationError
from mongoengine import OperationError
from mongoengine import NotUniqueError

from mist.core.auth.methods import user_from_request
from mist.core.auth.methods import session_from_request
from mist.core.auth.methods import reissue_cookie_session
from mist.core.auth.methods import token_with_name_not_exists
from mist.core.auth.methods import get_random_name_for_token
from mist.core.auth.methods import auth_context_from_request

from mist.core.auth.models import ApiToken
from mist.core.auth.models import AuthToken
from mist.core.auth.models import SessionToken

from mist.core.cronjobs.models import UserPeriodicTask

import mist.core.vpn.methods
from mist.core.vpn.models import Tunnel

from social.actions import do_complete
from social.actions import do_auth

from social.exceptions import AuthException
from social.exceptions import AuthForbidden
from social.exceptions import AuthCanceled
from social.exceptions import AuthFailed
from social.exceptions import AuthAlreadyAssociated

from social.backends.google import GoogleOAuth2

from mist.core.rbac.methods import validate_rule_rid

from mist.core.tag.methods import get_tags_for_resource
from mist.core.tag.methods import add_tags_to_resource
from mist.core.tag.methods import remove_tags_from_resource
from mist.core.tag.methods import resolve_id_and_get_tags
from mist.core.tag.methods import resolve_id_and_set_tags
from mist.core.tag.methods import resolve_id_and_delete_tags

from mist.core.auth.social.methods import monadic_login_user

import logging

logging.basicConfig(level=config.PY_LOG_LEVEL,
                    format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)
log = logging.getLogger(__name__)
stripe.api_key = config.STRIPE_SECRET_APIKEY
OK = Response("OK", 200)


@view_config(context=Exception)
def exception_handler_mist(exc, request):
    """
    Here we catch exceptions and transform them to proper http responses
    This is a special pyramid view that gets triggered whenever an exception
    is raised from any other view. It catches all exceptions exc where
    isinstance(exc, context) is True.

    """
    # mongoengine ValidationError
    if isinstance(exc, ValidationError):
        trace = traceback.format_exc()
        log.warning("Uncaught me.ValidationError!\n%s", trace)
        return Response("Validation Error", 400)

    # mongoengine NotUniqueError
    if isinstance(exc, NotUniqueError):
        trace = traceback.format_exc()
        log.warning("Uncaught me.NotUniqueError!\n%s", trace)
        return Response("NotUniqueError", 409)

    # stripe errors. send error response to user, let it as a non MistError
    # so that it is logged and an issue is opened in github
    if isinstance(exc, StripeError):
        trace = traceback.format_exc()
        log.critical("Stripe Error, we are loosing money!!!\n%s", trace)
        return Response(str(exc), 400)

    # non-mist exceptions. that shouldn't happen! never!
    if not isinstance(exc, MistError):
        if not isinstance(exc, (ValidationError, NotUniqueError)):
            trace = traceback.format_exc()
            log.critical("Uncaught non-mist exception? WTF!\n%s", trace)
            return Response("Internal Server Error", 500)

    # mist exceptions are ok.
    log.info("MistError: %r", exc)

    # if it is a RedirectError, then send an HTTP Redirect
    if isinstance(exc, RedirectError):
        return HTTPFound(exc.url or '')

    # else translate it to HTTP response based on http_code attribute
    return Response(str(exc), exc.http_code)


@view_config(context='pyramid.httpexceptions.HTTPNotFound',
             renderer='../../mist.io/src/mist/io/templates/404.pt')
def not_found(self, request):
    request.response.status = 404
    return {}


def get_csrf_token(request):
    """
    Returns the CSRF token registered to this request's user session.
    """
    session = session_from_request(request)
    return session.csrf_token if isinstance(session, SessionToken) else ''


# SEC
@view_config(route_name='manage', renderer='templates/manage.pt')
def manage(request):
    """
    Manage app main view.
    """

    # SEC raise exception if not admin
    user = user_from_request(request, admin=True, redirect=True)

    return {
        'email': json.dumps(user.email),
        'css_build': config.CSS_BUILD,
        'js_build': json.dumps(config.JS_BUILD),
        'js_log_level': json.dumps(config.JS_LOG_LEVEL),
        'csrf_token': json.dumps(get_csrf_token(request)),
        'last_build': config.LAST_BUILD
    }


def get_all_user_plan_info(owner):
    """
    Helper function returns a view of user current plan
    and available promo codes
    """
    def promo_reduced_view(promo):
        return {
            'plans': promo.plans,
            'title': promo.code,
            'discount': promo.discount,
            'duration': promo.duration,
            'expiration': date.fromtimestamp(promo.expiration).isoformat(),
            'description': promo.describe(),
            'stripe_coupon_id': promo.stripe_coupon_id,
            'send_to_purchase': promo.send_to_purchase
        }
    promos = []
    promo_objects = Promo.objects(code__in=owner.promo_codes,
                                  expiration__gt=time())  # was expiration
    for promo in promo_objects:
        promos.append(promo_reduced_view(promo))
    curr_plan = curr_plan_as_dict(owner)
    if curr_plan:
        if curr_plan.get('promo_code'):
            try:
                promo = Promo.objects.get(code=curr_plan['promo_code'])
                curr_plan['promo_code'] = promo_reduced_view(promo)
            except DoesNotExist:
                log.info("No promo with code %s found for user"
                         " %s", curr_plan['promo_code'], owner)
                curr_plan['promo_code'] = None
        else:
            curr_plan['promo_code'] = None

    return curr_plan, promos


@view_config(route_name='feedback', renderer='templates/account.pt')
@view_config(route_name='account', renderer='templates/account.pt')
def account(request):
    """
    Account view.
    """
    # this will change soon, when we complete org context
    user = user_from_request(request, redirect=True)
    auth_context = auth_context_from_request(request)
    if request.path.split('/')[-1] == 'feedback':
        return HTTPFound('/account#/feedback')

    curr_plan, promos = get_all_user_plan_info(auth_context.owner)

    plans = copy.deepcopy(config.PLANS)
    # customize enterprise plan if one is assigned to user
    if auth_context.owner.enterprise_plan:
        enterprise_plan = plans[-1]
        for key in ('price', 'machine_limit', 'description'):
            plans[-1][key] = auth_context.owner.enterprise_plan[key]

    if user.is_ibm_user:
        plans = filter(lambda x: x['is_ibm_compatible'], plans)

    sessions = list_sessions(request)
    # FIXME: should call an optimized methods.list_tokens
    tokens = list_tokens(request)

    # orgs = [{'id': org.id, 'name': org.name}
    #         for org in Organization.objects(members=user)]
    # list for user belongs to org members or who is in Owners' team
    orgs = []
    for org in Organization.objects(members=user):
        if user in org.teams.get(name='Owners').members:
            curr_plan, promos = get_all_user_plan_info(org)

            plans = copy.deepcopy(config.PLANS)
            # customize enterprise plan if one is assigned to user
            if org.enterprise_plan:
                enterprise_plan = plans[-1]
                for key in ('price', 'machine_limit', 'description'):
                    plans[-1][key] = org.enterprise_plan[key]
            org_plans = get_subscription_history(org)
            orgs.append({'id': org.id, 'name': org.name, 'isOwner': True,
                        'curr_plan': curr_plan, 'plans': plans,
                         'org_plans': org_plans, 'card': org.card})
        else:
            orgs.append({'id': org.id,
                        'name': org.name, 'isOwner': False})

    data = show_user_organization(request)
    personal = bool(
        Cloud.objects(owner=auth_context_from_request(request).user).count()
    )

    return {
        'email': json.dumps(user.email),
        'first_name': json.dumps(user.first_name),
        'last_name': json.dumps(user.last_name),
        'current_plan': json.dumps(curr_plan),
        'user_plans': json.dumps(get_subscription_history(auth_context.owner)),
        'sessions': json.dumps(sessions),
        'tokens': json.dumps(tokens),
        'plans': json.dumps(plans),
        'promo_codes': json.dumps(promos),
        'card': json.dumps(auth_context.owner.card),
        'stripe_public_api_key': json.dumps(config.STRIPE_PUBLIC_APIKEY),
        'css_build': config.CSS_BUILD,
        'js_build': json.dumps(config.JS_BUILD),
        'js_log_level': json.dumps(config.JS_LOG_LEVEL),
        'csrf_token': json.dumps(get_csrf_token(request)),
        'last_build': config.LAST_BUILD,
        'google_analytics_id': config.GOOGLE_ANALYTICS_ID,
        'is_ibm_user': json.dumps(user.is_ibm_user),
        'ibm_marketplace_url': json.dumps(config.IBM_MARKETPLACE_URL),
        'has_pass': json.dumps(user.password is not None and user.password != ''),
        'organization': json.dumps(data),
        'orgs': json.dumps(orgs),
        'personal': json.dumps(personal),
    }


# SEC
@view_config(route_name='delete_account', request_method='POST')
def delete_account(request):
    """
    A user requests his account to be deleted. In order to verify the request
    the user's password should be included as a parameter.
    """
    email = request.matchdict['email']
    params = params_from_request(request)
    plaintext_password = params.get('password', None)
    if not email:
        raise ValueError('No email provided')

    if config.SSO_TEST_EMAIL == "":
        raise MethodNotAllowedError("Configuration error")

    # SEC only allow test user to self delete
    if email != config.SSO_TEST_EMAIL:
        raise MethodNotAllowedError("This method is only for the test user")

    try:
        user = User.objects.get(email=email)
    except UserNotFoundError:
        return OK
    if not user.check_password(password=plaintext_password):
        raise MethodNotAllowedError("Password is wrong!!")
    user.delete()
    return OK


# SEC
@view_config(route_name='card', request_method='POST', renderer='json')
def add_card(request):
    """
    Add a credit card to a user's account in stripe.
    """
    auth_context = auth_context_from_request(request)
    if not auth_context.is_owner():
        raise UnauthorizedError()
    params = params_from_request(request)
    card = params.get('token')
    if not card:
        raise RequiredParameterMissingError('token')
    mist.core.methods.add_card(auth_context.owner, card)
    return auth_context.owner.card


# from now on only for owner/org
@view_config(route_name='purchase', request_method='POST', renderer='json')
def purchase_plan(request):
    """
    Subscribe to a plan via stripe.

    """
    # only for org context from now on
    auth_context = auth_context_from_request(request)
    if not auth_context.is_owner():
        raise UnauthorizedError()
    params = params_from_request(request)
    plan_title = params.get('plan')
    card = params.get('token')
    promo_code = params.get('promo_code')
    if not plan_title:
        raise RequiredParameterMissingError('plan')
    if promo_code:
        # if promo not already assigned, assign it if allowed
        if promo_code not in auth_context.owner.promo_codes:
            if auth_context.owner.plans:
                for plan in auth_context.owner.plans:
                    if not plan.isTrial:
                        raise ForbiddenError("Cannot use a promo you have not "
                                             "previously been assigned.")
            mist.core.methods.assign_promo(auth_context.owner, promo_code)
    price = mist.core.methods.purchase_plan(auth_context.owner,
                                            plan_title, promo_code, card)
    curr_plan, promos = get_all_user_plan_info(auth_context.owner)
    return {
        'current_plan': curr_plan,
        'user_plans': get_subscription_history(auth_context.owner),
        'promo_codes': promos,
        'initial_price': price,
    }


@view_config(route_name='stripe', request_method='POST')
def receive_stripe_webhooks(request):
    """
    Receive stripe webhooks and performs actions.
    Currently we only treat subscription cancellation notifications.
    """
    params = params_from_request(request)
    hook_type = params.get('type')
    if hook_type not in ['customer.subscription.deleted']:
        # we don't treat this hook
        return OK
    try:
        # hook_created = params.get('created')
        # hook_email = params['data']['object'].get('email', '')
        # if hook_email:
        #     email = hook_email
        #     user = User.objects.get(email=email)
        #     if not user:
        #         msg = "Couldn't find user with email='%s'" % email
        #         log.error(msg)
        #         raise NotFoundError(msg)
        # else:
        hook_customer = params['data']['object']['customer']
        if hook_customer:
            try:
                owner = user_from_field('customerId', hook_customer)
                email = owner.email
            except:
                owner = Organization.objects.get(**{'customerId':hook_customer})
                email = owner.get_email()
            if not owner:
                msg = "Couldn't find user with customerId='%s'" % hook_customer
                log.error(msg)
                raise NotFoundError(msg)
        if hook_type == "customer.subscription.deleted":
            # stripe has tried 3 times to update subscription and has failed
            owner.plans[-1].expiration = time()
            owner.save()
            # Currently we don't disable monitoring, we simply notify admins
            subject = "Plan subscription expired (stripe webhook)"
            body = "User: %s\nMonitored machines: %d\nPlan:\n%s" % \
                   (email, owner.count_mon_machines(), owner.plans[-1])
            send_email(subject, body, config.NOTIFICATION_EMAIL['all'])
            # mist.core.methods.disable_monitoring_all(user, no_ssh=True)
    except Exception as e:
        action = 'stripeFailed%s' % hook_type
        log.error('Stripe -webhook exception: %s', e)
    return OK


@view_config(route_name='api_v1_org_billing',
             request_method='POST', renderer='json')
def update_org_billing(request):
    """
    Organization related actions
    Update settings, plans and cancel
    """
    auth_context = auth_context_from_request(request)
    org_id = request.matchdict['org_id']
    params = params_from_request(request)
    stripe.api_key = config.STRIPE_SECRET_APIKEY

    # check if organization exists and user belongs to Owners team
    if org_id:
        try:
            org = Organization.objects.get(id=org_id)
        except me.DoesNotExist:
            raise ForbiddenError()
        if auth_context.user not in org.teams.get(name='Owners').members:
            raise ForbiddenError()

        action = params.get('action')
        actions = ['update_details', 'cancel_plan']
        if action not in actions:
            log.error("Update_org_settings bad action='%s'", action)
            raise BadRequestError('action')

        if action == 'cancel_plan':
            mist.core.methods.cancel_plan(auth_context.org)
            curr_plan, promos = get_all_user_plan_info(auth_context.org)
            return {
                'current_plan': curr_plan,
                'org_plans': get_subscription_history(auth_context.org),
                'promo_codes': promos,
            }
        # for the feedback and other info when added
        if action == 'update_details':

            auth_context.org.save()
            return {}


# SEC
@view_config(route_name='account', request_method='POST', renderer='json')
def update_user_settings(request):
    """
    User related actions
    Edit name, company name.
    Update password
    """

    # SEC raise exception if not user
    user = user_from_request(request)

    auth_context = auth_context_from_request(request)

    params = params_from_request(request)
    stripe.api_key = config.STRIPE_SECRET_APIKEY

    action = params.get('action')
    actions = ['update_details', 'update_password', 'cancel_plan']
    if action not in actions:
        log.error("Update_user_settings bad action='%s'", action)
        raise BadRequestError('action')

    if action == 'cancel_plan':
        mist.core.methods.cancel_plan(auth_context.owner)
        curr_plan, promos = get_all_user_plan_info(auth_context.owner)
        return {
            'current_plan': curr_plan,
            'user_plans': get_subscription_history(auth_context.owner),
            'promo_codes': promos,
        }

    if action == 'update_details':
        user.first_name = params.get('first_name')
        user.last_name = params.get('last_name')
        user.feedback.company_name = params.get('company_name')
        user.feedback.country = params.get('country')
        user.feedback.number_of_servers = params.get('number_of_servers')
        user.feedback.number_of_people = params.get('number_of_people')
        user.feedback.hosted = params.get('hosted')
        user.feedback.discover = params.get('discover')
        user.feedback.satisfied = params.get('satisfied')
        user.feedback.alternatives = params.get('alternatives')
        user.feedback.improve = params.get('improve')
        if params.get('feedback'):
            user.feedback.submitted = True
            subject = "User submitted feedback"
            body = "User %s (%s %s) submitted feedback\n" % \
                (user.email, user.first_name, user.last_name)
            for key, value in user.feedback.as_dict().items():
                body += "%s: %s\n" % (key, value)
            send_email(subject, body, config.NOTIFICATION_EMAIL['all'])
        user.save()
        return {}

    if action == 'update_password':
        current_password = params.get('current_password', '')
        password = params.get('password', '')
        # check if current_password provided
        if not current_password and (user.password and user.password != ''):
            raise RequiredParameterMissingError("Current password")
        # check if new password provided
        if not password:
            raise RequiredParameterMissingError("New password")

        # SEC check if current_password valid
        if not user.check_password(current_password):
            raise UnauthorizedError("Invalid current password")

        # set new password
        user.set_password(password)
        return {}


# SEC
@view_config(route_name='users', renderer='json')
def users(request):
    """
    Return all users.
    Used in manage app, available only to admins.
    """

    # SEC raise exception if not admin
    user = user_from_request(request, admin=True)

    ret = []
    for user in get_all_users():
        clouds_ret = []
        clouds = Cloud.objects(owner=user)
        for cloud in clouds:
            clouds_ret.append({
                'id': cloud.id,
                'title': cloud.title,
                'provider': cloud.provider,
                'state': 'wait',  # FIXME
                'poll_interval': cloud.poll_interval,
                # for Provider.RACKSPACE_FIRST_GEN
                'region': cloud.region,
                # for Provider.RACKSPACE (the new Nova provider)
                'enabled': cloud.enabled,
                'machine_count': cloud.machine_count,
            })
        ret.append({
            '_id': user.id,  # FIXME
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'enterprise_plan': user.enterprise_plan,
            'feedback': user.feedback.as_dict(),
            # 'password': user.password,
            'total_machine_count': user.total_machine_count,
            'activation_date': user.activation_date,
            'registration_date': user.registration_date,
            'invitation_date': user.invitation_date,
            'invitation_accepted': user.invitation_accepted,
            'activation_key': user.activation_key,
            'last_login': user.last_login,
            'plan': curr_plan_as_dict(user),
            'plans': get_subscription_history(user),
            'status': user.status,
            'role': user.role,
            'clouds': clouds_ret,
            'keypairs': Keypair.objects.filter(owner=user).count()
        })
    return ret


# SEC
@view_config(route_name='user_actions', request_method='DELETE',
             renderer='json')
def delete_user(request, renderer='json'):
    """
    Delete a user, only for admins, accessible from manage app.
    """

    # SEC raise exception if not admin
    user = user_from_request(request, admin=True)

    email = request.matchdict['user']
    user = User.objects.get(email=email)
    user.delete()
    return OK


# SEC
@view_config(route_name='user_actions', request_method='POST', renderer='json')
def update_user(request):
    """
    Perform user related actions, only for admins.
    Currently supports change status, from pending to confirmed and
    vice versa, grant/prohibit admin role
    """

    # SEC raise exception if not admin
    user = user_from_request(request, admin=True)

    params = params_from_request(request)
    email = request.matchdict['user']
    action = params.get('action')
    change_status = params.get('change_status')
    grant_admin = params.get('grant_admin')
    promo_code = params.get('promo_code')
    days = params.get('days')

    user = User.objects.get(email=email)

    # assign promo code
    if action == 'assign_promo_code':
        if not promo_code:
            raise RequiredParameterMissingError("promo_code")
        mist.core.methods.assign_promo(user, promo_code)
        return OK

    # change status
    if change_status and change_status in ['pending', 'confirmed']:
        if user.status == 'pending':
            user.activation_date = time()
        user.status = change_status
        user.save()
        return OK

    # make or revert admin role
    if grant_admin and grant_admin in ["0", "1"]:
        if grant_admin == "1":
            user.role = 'Admin'
        elif grant_admin == "0":
            user.role = ''
        user.save()
        log.debug("will now save (make or revert)")
        return OK

    # extend current plan by given number of days
    if action == "extend_plan":
        if not days:
            raise RequiredParameterMissingError("days")
        if not user.plans:
            raise BadRequestError("User doesn't have any plans.")
        user.plans[-1].extend(float(days))
        user.save()
        return OK

    # create and assign custom enterprise plan
    if action == "assign_enterprise_plan":
        for key in ('price', 'machines_limit'):
            if key not in params:
                raise RequiredParameterMissingError(key)
        mist.core.methods.assign_enterprise_plan(User.objects.get(email=email),
                                                 int(params['price']),
                                                 int(params['machines_limit']))
        return OK

    # remove custom enterprise plan
    if action == "remove_enterprise_plan":
        mist.core.methods.remove_enterprise_plan(User.objects.get(email=email))
        return OK

    raise BadRequestError()


# SEC
@view_config(route_name='promo_codes', request_method='POST', renderer='json')
def add_promo_code(request):
    """
    Add promo code,
    Used for admins through the manage interface
    """

    # SEC raise exception if not admin
    user = user_from_request(request, admin=True)

    params = params_from_request(request)
    req_keys = ('plans', 'title', 'max_users', 'discount', 'duration',
                'expiration', 'stripe_coupon', 'send_to_purchase')
    for key in req_keys:
        if params.get(key) is None:
            raise RequiredParameterMissingError(key)
    promo = mist.core.methods.add_promo(
        code=params['title'].replace(' ', ''),
        discount=int(params['discount']),
        plans=params['plans'],
        max_users=int(params['max_users']),
        duration=int(params['duration']),
        expiration=params['expiration'],
        use_stripe=bool(params['stripe_coupon']),
        send_to_purchase=params['send_to_purchase'],
    )
    return promo.api_view()


# SEC
@view_config(route_name='promo_codes', request_method='GET', renderer='json')
def promo_codes(request):
    """
    Used in the admin's manage
    """

    # SEC raise exception if not admin
    user = user_from_request(request, admin=True)

    return [promo.api_view() for promo in get_all_promos()]


@view_config(route_name='promo_code', request_method='GET', renderer='json')
def promo_code(request):
    """
    Get promo by title or token
    """
    code = request.matchdict['promo_code']
    try:
        promo = Promo.objects.get(code=code)
    except DoesNotExist:
        pass
    try:
        promo = Promo.objects.get(url_token=code)
    except DoesNotExist:
        raise NotFoundError("promo '%s'" % code)
    return promo.api_view()


# SEC
@view_config(route_name='promo_code', request_method='DELETE')
def delete_promo_code(request):
    """
    Delete specified promo code
    """

    # SEC raise exception if not admin
    user = user_from_request(request, admin=True)

    code = request.matchdict['promo_code']
    try:
        promo = Promo.objects.get(code=code)
    except DoesNotExist:
        raise NotFoundError("promo '%s'" % code)
    promo.delete()
    return OK


def splash_layout():
    """
    Really unsure about how this works.
    """
    renderer = get_renderer("templates/splash.pt")
    layout = renderer.implementation().macros['splash']
    return layout


@view_config(route_name='about', renderer='templates/about.pt')
def about(request):
    return {
        'layout': splash_layout(),
        'privacy_policy': config.PRIVACY_POLICY,
        'tos': config.TOS,
        'csrf_token': json.dumps(get_csrf_token(request)),
        'google_analytics_id': config.GOOGLE_ANALYTICS_ID,
        'css_build': config.CSS_BUILD,
        'js_build': config.JS_BUILD,
        'last_build': config.LAST_BUILD
    }


@view_config(route_name='product', renderer='templates/product.pt')
def product(request):
    return {
        'layout': splash_layout(),
        'privacy_policy': config.PRIVACY_POLICY,
        'tos': config.TOS,
        'csrf_token': json.dumps(get_csrf_token(request)),
        'google_analytics_id': config.GOOGLE_ANALYTICS_ID,
        'css_build': config.CSS_BUILD,
        'js_build': config.JS_BUILD,
        'last_build': config.LAST_BUILD
    }


@view_config(route_name='orchestration', renderer='templates/orchestration.pt')
def orchestration(request):
    return {
        'layout': splash_layout(),
        'privacy_policy': config.PRIVACY_POLICY,
        'tos': config.TOS,
        'csrf_token': json.dumps(get_csrf_token(request)),
        'google_analytics_id': config.GOOGLE_ANALYTICS_ID,
        'css_build': config.CSS_BUILD,
        'js_build': config.JS_BUILD,
        'last_build': config.LAST_BUILD
    }


@view_config(route_name='role_based_access', renderer='templates/rbac.pt')
def role_based_access(request):
    return {
        'layout': splash_layout(),
        'privacy_policy': config.PRIVACY_POLICY,
        'tos': config.TOS,
        'csrf_token': json.dumps(get_csrf_token(request)),
        'google_analytics_id': config.GOOGLE_ANALYTICS_ID,
        'css_build': config.CSS_BUILD,
        'js_build': config.JS_BUILD,
        'last_build': config.LAST_BUILD
    }


@view_config(route_name='pledge', renderer='templates/pledge.pt')
def pledge(request):
    return {
        'layout': splash_layout(),
        'privacy_policy': config.PRIVACY_POLICY,
        'tos': config.TOS,
        'csrf_token': json.dumps(get_csrf_token(request)),
        'google_analytics_id': config.GOOGLE_ANALYTICS_ID,
        'css_build': config.CSS_BUILD,
        'js_build': config.JS_BUILD,
        'last_build': config.LAST_BUILD
    }


@view_config(route_name='pricing', renderer='templates/pricing.pt')
def pricing(request):
    # """
    # User visits pricing page.
    # Depracated permanently
    # :param request:
    # :return:
    # """
    # return HTTPFound('/')
    return {
        'layout': splash_layout(),
        'privacy_policy': config.PRIVACY_POLICY,
        'tos': config.TOS,
        'csrf_token': json.dumps(get_csrf_token(request)),
        'google_analytics_id': config.GOOGLE_ANALYTICS_ID,
        'css_build': config.CSS_BUILD,
        'js_build': config.JS_BUILD,
        'last_build': config.LAST_BUILD
    }


@view_config(route_name='plans', renderer='json')
def list_plans(request):
    return [
        {
            'title': 'Startup',
            'price': 149,
            'machines_limit': 20,
            'rules_limit': 10,
            'data_retention': 1,
            'data_retention_unit': "month"
        },
        {
            'title': "Basic",
            'price': 39,
            'machines_limit': 5,
            'rules_limit': 5,
            'data_retention': 1,
            'data_retention_unit': "week"
        }
    ]


@view_config(route_name='home', renderer='templates/home.pt')
@view_config(route_name='add-cloud', request_method='GET')
@view_config(route_name='machines', request_method='GET')
@view_config(route_name='machine', request_method='GET')
@view_config(route_name='machine-tags', request_method='GET')
@view_config(route_name='create-machine', request_method='GET')
@view_config(route_name='images', request_method='GET')
@view_config(route_name='image', request_method='GET')
@view_config(route_name='keys', request_method='GET')
@view_config(route_name='key', request_method='GET')
@view_config(route_name='add-key', request_method='GET')
@view_config(route_name='scripts', request_method='GET')
@view_config(route_name='script', request_method='GET')
@view_config(route_name='add-script', request_method='GET')
@view_config(route_name='run-script', request_method='GET')
@view_config(route_name='networks', request_method='GET')
@view_config(route_name='network', request_method='GET')
@view_config(route_name='add-network', request_method='GET')
@view_config(route_name='templates', request_method='GET')
@view_config(route_name='template', request_method='GET')
@view_config(route_name='add-template', request_method='GET')
@view_config(route_name='stacks', request_method='GET')
@view_config(route_name='stack', request_method='GET')
@view_config(route_name='create-stack', request_method='GET')
@view_config(route_name='teams', request_method='GET')
@view_config(route_name='team', request_method='GET')
@view_config(route_name='member', request_method='GET')
@view_config(route_name='add-member-in-teams', request_method='GET')
@view_config(route_name='add-team', request_method='GET')
@view_config(route_name='my-account', request_method='GET')
@view_config(route_name='tunnels', request_method='GET')
@view_config(route_name='tunnel', request_method='GET')
@view_config(route_name='add-tunnel', request_method='GET')
def home(request):
    """
    User visits home page.
    Redirect to mist app if logged in, landing page otherwise.
    """
    params = params_from_request(request)
    token = params.get('p', '')
    try:
        user = user_from_request(request)
    except UserUnauthorizedError:
        external_auth = config.USE_EXTERNAL_AUTHENTICATION
        if external_auth and external_auth != 'Nope':
            url = request.route_url(route_name='social.auth.login',
                                    backend=external_auth)
            raise RedirectError(url)

        return {
            'layout': splash_layout(),
            'privacy_policy': config.PRIVACY_POLICY,
            'tos': config.TOS,
            'token': token,
            'csrf_token': json.dumps(get_csrf_token(request)),
            'google_analytics_id': config.GOOGLE_ANALYTICS_ID,
            'signup': (token and 1 or 0),
            'css_build': config.CSS_BUILD,
            'js_build': config.JS_BUILD,
            'last_build': config.LAST_BUILD
        }

    # TODO: When BETA UI goes live the legacy UI should become the fallback option
    ui = request.cookies.get('ui', '')
    if params.get('ember'):
        template = 'home.pt'
    elif ui == 'beta' or params.get('poly'):
        template = 'poly.pt'
    else:
        template = 'home.pt'

    current_org = show_user_organization(request)
    personal = bool(
        Cloud.objects(owner=auth_context_from_request(request).user).count()
    )
    orgs = [{'id': org.id, 'name': org.name}
            for org in Organization.objects(members=user)]
    curr_plan, promos = get_all_user_plan_info(user)
    plans = copy.deepcopy(config.PLANS)
    # customize enterprise plan if one is assigned to user
    if user.enterprise_plan:
        enterprise_plan = plans[-1]
        for key in ('price', 'machine_limit', 'description'):
            plans[-1][key] = user.enterprise_plan[key]

    if user.is_ibm_user:
        plans = filter(lambda x: x['is_ibm_compatible'], plans)

    return render_to_response(
        '../../mist.io/src/mist/io/templates/%s' % template,
        {
            'project': 'mist.io',
            'email': json.dumps(user.email),
            'first_name': json.dumps(user.first_name),
            'last_name': json.dumps(user.last_name),
            'has_pass': json.dumps(user.password is not None and user.password != ''),
            'supported_providers': json.dumps(config.SUPPORTED_PROVIDERS_V_2),
            'core_uri': json.dumps(config.CORE_URI),
            'auth': json.dumps(True),
            'css_build': config.CSS_BUILD,
            'js_build': json.dumps(config.JS_BUILD),
            'js_log_level': json.dumps(config.JS_LOG_LEVEL),
            'google_analytics_id': config.GOOGLE_ANALYTICS_ID,
            'user_ga_id': json.dumps(user.get_external_id('ga')),
            'is_core': json.dumps(True),
            'csrf_token': json.dumps(get_csrf_token(request)),
            'builtin_metrics': json.dumps(config.BUILTIN_METRICS),
            'beta_features': json.dumps(has_beta_access(user)),
            'last_build': config.LAST_BUILD,
            'organization': json.dumps(current_org),
            'orgs': json.dumps(orgs),
            'can_create_org': json.dumps(user.can_create_org),
            'current_plan': json.dumps(curr_plan),
            'user_plans': json.dumps(get_subscription_history(user)),
            'plans': json.dumps(plans),
            'promo_codes': json.dumps(promos),
            'personal': json.dumps(personal)
        },
        request=request
    )


@view_config(route_name='version', request_method='GET', renderer='json')
def version(request):
    """
    Return running version
    """
    version = config.BUILD_TAG or "Undefined"
    return { 'version': version }


@view_config(route_name='toggle_ui', request_method='GET')
def toggle_ui(request):
    """
    Toggle UI selection.
    Set a cookie with the selection.
    Redirect to home route.
    """
    ui = request.matchdict.get('ui')

    response = Response()

    if ui == 'beta':
        response.set_cookie('ui', value='beta', max_age=60*60*24*7*30)
    else:
        response.set_cookie('ui', value='legacy', max_age=60*60*24*7*30)

    return HTTPFound('/', headers = response.headers)


@view_config(route_name='api_v1_orgs', request_method='GET', renderer='json')
def list_user_organizations(request):
    """
    List user's organizations
    List all the organizations where user is a member
    """
    try:
        user = user_from_request(request)
    except me.DoesNotExist:
        raise UnauthorizedError()
    return [{'id': org.id, 'name': org.name}
            for org in Organization.objects(members=user)]


# SEC
@view_config(route_name='api_v1_org', request_method='POST', renderer='json')
def create_organization(request):
    """
    Create organization.
    The user creating it will be assigned to the
    owners team. For now owner has only org
    ---
    name:
      description: The new org  name (id)
      type: string
      required: true
    """

    auth_context = auth_context_from_request(request)

    user = auth_context.user
    # SEC
    if not user.can_create_org:
        raise OrganizationAuthorizationFailure('Unauthorized to '
                                               'create organization')
    params = params_from_request(request)

    name = params.get('name')
    # description = params.get('description')

    if not name:
        raise RequiredParameterMissingError()
    if Organization.objects(name=name):
        raise OrganizationNameExistsError()

    org = Organization()
    org.add_member_to_team('Owners', user)
    org.name = name

    try:
        org.save()
    except ValidationError as e:
        raise BadRequestError({"msg": e.message, "errors": e.to_dict()})
    except OperationError:
        raise OrganizationOperationError()

    trigger_session_update(auth_context.user, ['user'])

    return org.as_dict()


@view_config(route_name='api_v1_org', request_method='GET', renderer='json')
def show_user_organization(request):
    """
    Show user's organization.
    If user is organization owner then show everything
    If user is just a member then show just himself as a team member and the
    name of the organization, the name of the team,
    """
    auth_context = auth_context_from_request(request)
    org_dict = {}
    if auth_context.org:
        org_dict = auth_context.org.as_dict()
        if not auth_context.is_owner():
            # remove all the teams the user is not a member of
            i = 0
            while i < len(org_dict['teams']):
                if auth_context.user.id not in org_dict['teams'][i]['members']:
                    org_dict["teams"].pop(i)
                else:
                    # user is a member of the team. remove the other members
                    org_dict['teams'][i]['members'] = [auth_context.user.id]
                    i += 1
        org_dict['is_owner'] = auth_context.is_owner()
    return org_dict


@view_config(route_name='user_invitations', request_method='GET',
             renderer='json')
def show_user_pending_invitations(request):
    """
    Show user's pending invitations.
    Returns a list of dicts with all of user's pending invitations
    """
    auth_context = auth_context_from_request(request)
    user_invitations = MemberInvitation.objects(user=auth_context.user)
    invitations = []
    for invitation in user_invitations:
        invitation_view = {}
        try:
            org = invitation.org
            invitation_view['org'] = org.name
            invitation_view['org_id'] = org.id
            invitation_view['token'] = invitation.token
            invitation_view['teams'] = []
            for team_id in invitation.teams:
                try:
                    team = org.get_team_by_id(team_id)
                    invitation_view['teams'].append({
                        'id': team.id,
                        'name': team.name
                    })
                except:
                    pass
            invitations.append(invitation_view)
        except:
            pass

    return invitations


@view_config(route_name='api_v1_org_info', request_method='GET', renderer='json')
def show_organization(request):
    """
    Show organization.
    Details of org.
    ---
    org_id:
      description: The org id
      required: true
      type: string
    """
    # TODO NEXT ITERATION
    raise ForbiddenError("The proper request is /org")
    auth_context = auth_context_from_request(request)

    org_id = request.matchdict['org_id']

    if not (auth_context.org and auth_context.is_owner()
            and auth_context.org.id == org_id):
        raise OrganizationAuthorizationFailure()

    return auth_context.org.as_dict()


@view_config(route_name='api_v1_org_info', request_method='PUT', renderer='json')
def edit_organization(request):
    """
        Edit an organization entry in the db
        Means rename.
        Only available to organization owners.
        ---
        org_id:
          description: The org's org id
          type: string
          required: true
        name:
          description: The team's name
          type:string
        """
    auth_context = auth_context_from_request(request)
    org_id = request.matchdict['org_id']
    params = params_from_request(request)
    name = params.get('new_name')

    if not name:
        raise RequiredParameterMissingError()

    # SEC check if owner
    if not (auth_context.org and auth_context.is_owner() and
                    auth_context.org.id == org_id):
        raise OrganizationAuthorizationFailure()

    if Organization.objects(name=name):
        raise OrganizationNameExistsError()

    auth_context.org.name = name

    try:
        auth_context.org.save()
    except ValidationError as e:
        raise BadRequestError({"msg": e.message, "errors": e.to_dict()})
    except OperationError:
        raise OrganizationOperationError()

    log.info("Editing org with name '%s'.", name)
    trigger_session_update(auth_context.owner, ['org'])

    return auth_context.org.as_dict()


# SEC
@view_config(route_name='api_v1_teams', request_method='POST', renderer='json')
def add_team(request):
    """
    Create new team.
    Append it at org's teams list.
    Only available to organization owners.
    ---
    name:
      description: The new team name
      type: string
      required: true
    description:
      description: The new team description
      type: string
    """

    log.info("Adding team")

    auth_context = auth_context_from_request(request)
    org_id = request.matchdict['org_id']

    params = params_from_request(request)
    name = params.get('name')
    description = params.get('description', '')

    if not name:
        raise RequiredParameterMissingError()

    # SEC check if owner
    if not (auth_context.org and auth_context.is_owner()
            and auth_context.org.id == org_id):
        raise OrganizationAuthorizationFailure()

    team = Team()
    team.name = name
    team.description = description
    auth_context.org.teams.append(team)

    try:
        auth_context.org.save()
    except ValidationError as e:
        raise BadRequestError({"msg": e.message, "errors": e.to_dict()})
    except OperationError:
        raise TeamOperationError()

    log.info("Adding team with name '%s'.", name)
    trigger_session_update(auth_context.owner, ['org'])

    return team.as_dict()


# SEC
@view_config(route_name='api_v1_team', request_method='GET', renderer='json')
def show_team(request):
    """
    Show team.
    Only available to organization owners.
    ---
    org_id:
      description: The team's org id
      type: string
      required: true
    team_id:
      description: The team's id
      type: string
    """

    auth_context = auth_context_from_request(request)
    org_id = request.matchdict['org_id']
    team_id = request.matchdict['team_id']

    # SEC check if owner
    if not (auth_context.org and auth_context.is_owner()
            and auth_context.org.id == org_id):
        raise OrganizationAuthorizationFailure()

    # Check if team entry exists
    try:
        team = auth_context.org.get_team_by_id(team_id)
    except DoesNotExist:
        raise TeamNotFound()

    return team.as_dict()


# SEC
@view_config(route_name='api_v1_teams', request_method='GET', renderer='json')
def list_teams(request):
    """
    List teams of an org.
    Only available to organization owners.
    ---
    org_id:
      description: The teams' org id
      type: string
      required: true
    """

    auth_context = auth_context_from_request(request)
    org_id = request.matchdict['org_id']

    # SEC check if owner
    if not (auth_context.org and auth_context.is_owner()
            and auth_context.org.id == org_id):
        raise OrganizationAuthorizationFailure()

    return [team.as_dict() for team in auth_context.org.teams]


# SEC
@view_config(route_name='api_v1_team', request_method='PUT', renderer='json')
def edit_team(request):
    """
    Edit a team entry in the db
    Means rename.
    Only available to organization owners.
    ---
    org_id:
      description: The org's org id
      type: string
      required: true
    team_id:
      description: The team's id
      type: string
      required: true
    name:
      description: The team's name
      type:string
    description:
      description: the teams's description
    """

    auth_context = auth_context_from_request(request)
    org_id = request.matchdict['org_id']
    team_id = request.matchdict['team_id']

    params = params_from_request(request)
    name = params.get('new_name')
    description = params.get('new_description', '')

    if not name:
        raise RequiredParameterMissingError()

    # SEC check if owner
    if not (auth_context.org and auth_context.is_owner() and
            auth_context.org.id == org_id):
        raise OrganizationAuthorizationFailure()

    # Check if team entry exists
    try:
        team = auth_context.org.get_team_by_id(team_id)
    except DoesNotExist:
        raise TeamNotFound()

    team.name = name
    team.description = description if description else ''

    try:
        auth_context.org.save()
    except ValidationError as e:
        raise BadRequestError({"msg": e.message, "errors": e.to_dict()})
    except OperationError:
        raise TeamOperationError()

    log.info("Editing team with name '%s'.", name)
    trigger_session_update(auth_context.owner, ['org'])

    return team.as_dict()


# SEC
@view_config(route_name='api_v1_team', request_method='DELETE', renderer='json')
def delete_team(request):
    """
    Delete a team entry in the db.
    Only available to organization owners.
    ---
    org_id:
      description: The team's org id
      type: string
      required: true
    team_id:
      description: The team's id
      type: string
      required: true
    """
    auth_context = auth_context_from_request(request)
    org_id = request.matchdict['org_id']
    team_id = request.matchdict['team_id']

    # SEC check if owner
    if not (auth_context.org and auth_context.is_owner() and
            auth_context.org.id == org_id):
        raise OrganizationAuthorizationFailure()

    if auth_context.org.get_team('Owners').id == team_id:
        raise ForbiddenError()

    try:
        auth_context.org.get_team_by_id(team_id)
    except DoesNotExist:
        raise NotFoundError()

    team = auth_context.org.get_team_by_id(team_id)
    if team.members:
        raise BadRequestError(
            'Team not empty. Remove all members and try again')

    try:
        auth_context.org.update(pull__teams__id=team_id)
    except ValidationError as e:
        raise BadRequestError({"msg": e.message, "errors": e.to_dict()})
    except OperationError:
        raise TeamOperationError()

    trigger_session_update(auth_context.owner, ['org'])

    return OK


# SEC
@view_config(route_name='api_v1_teams', request_method='DELETE', renderer='json')
def delete_teams(request):
    """
    Delete multiple teams.
    Provide a list of team ids to be deleted. The method will try to delete
    all of them and then return a json that describes for each team id
    whether or not it was deleted or the not_found if the team id could not
    be located. If no team id was found then a 404(Not Found) response will
    be returned.
    Only available to organization owners.
    ---
    team_ids:
      required: true
      type: array
    items:
      type: string
      name: team_id
    """
    auth_context = auth_context_from_request(request)
    org_id = request.matchdict['org_id']
    params = params_from_request(request)
    team_ids = params.get('team_ids', [])

    # SEC check if owner
    if not (auth_context.org and auth_context.is_owner() and
            auth_context.org.id == org_id):
        raise OrganizationAuthorizationFailure()

    if not isinstance(team_ids, (list, basestring)) or len(team_ids) == 0:
        raise RequiredParameterMissingError('No team ids provided')
    # remove duplicate ids if there are any
    teams_ids = sorted(team_ids)
    i = 1
    while i < len(teams_ids):
        if teams_ids[i] == teams_ids[i - 1]:
            teams_ids = teams_ids[:i] + teams_ids[i + 1:]
        else:
            i += 1
    report = {}
    for team_id in teams_ids:
        # Check if team entry exists
        try:
            team = auth_context.org.get_team_by_id(team_id)
        except DoesNotExist:
            report[team_id] = 'not_found'
        else:
            if team.name == 'Owners':
                report[team_id] = 'forbidden'
            elif team.members != 0:
                report[team_id] = 'not_empty'
            else:
                Organization.objects(id=org_id).modify(pull__teams=team)
                report[team_id] = 'deleted'

    # if no team id was valid raise exception
    if len(filter(lambda team_id: report[team_id] == 'not_found',
                  report)) == len(teams_ids):
        raise NotFoundError('No valid team id provided')
    # if team is not empty raise exception
    if len(filter(lambda team_id: report[team_id] == 'not_empty',
                  report)) == len(teams_ids):
        raise BadRequestError('Delete only empty teams')
    # if user was not authorized for any team raise exception
    if len(filter(lambda team_id: report[team_id] == 'forbidden',
                  report)) == len(team_ids):
        raise TeamForbidden()

    trigger_session_update(auth_context.owner, ['org'])

    return report


# SEC
@view_config(route_name='api_v1_team_members', request_method='POST', renderer='json')
def invite_member_to_team(request):
    """
    Invite a member to team.
    For each user there can be one invitation per organization, but each
    invitation could be for multiple teams.
    There are three cases:
    1) If user is not a member of the organization:
        a) If user is registered in the service then an email will be sent with
           a link to confirm the invitation
        b) If user is not registered then a new entry will be created and an
           email will be sent inviting him to set a password and confirm his
           invitation to the organization
    2) User is already a member then add the user directly to the organization
       and send an email notification about the change in status.

   Only available to organization owners.
    ---
    org_id:
      description: The team's org id
      type: string
      required: true
    team_id:
      description: The team's id
      type: string
      required: true
    emails:
      description: The emails of the users to invite
      type: string
      required: true
    """
    auth_context = auth_context_from_request(request)

    params = params_from_request(request)
    org_id = request.matchdict['org_id']
    team_id = request.matchdict['team_id']

    # SEC check if owner
    if not (auth_context.org and auth_context.is_owner() and
            auth_context.org.id == org_id):
        raise OrganizationAuthorizationFailure()

    # Check if team entry exists
    try:
        team = auth_context.org.get_team_by_id(team_id)
    except DoesNotExist:
        raise TeamNotFound

    emails = params.get('emails', '').strip().lower().split('\n')

    if not emails:
        raise RequiredParameterMissingError('emails')

    org = auth_context.org
    subject = config.ORG_INVITATION_EMAIL_SUBJECT

    for email in emails:
        if not email or '@' not in email:
            raise BadRequestError('Email %s is not valid' % email)

    ret = []
    for email in emails:
        # if '@' not in email:

        # check if user exists
        try:
            user = User.objects.get(email=email)
        except DoesNotExist:
            # If user doesn't exist then create one.
            if email.split('@')[1] in config.BANNED_EMAIL_PROVIDERS:
                raise MethodNotAllowedError("Email provider is banned.")
            user = User()
            user.email = email
            user.registration_date = time()
            user.status = 'pending'
            user.activation_key = get_secure_rand_token()
            user.save()

        return_val = {
            'id': user.id,
            'name': user.get_nice_name(),
            'email': user.email
        }

        invitoken = None

        # if user status is pending then send user email with link for
        # registration/invitation.
        if user not in org.members:
            # check if there is a pending invitation for the user for the same
            # team. if there is no invitation for team create one.
            # Also create a list of all the teams the user has been invited to.
            org_invitations = MemberInvitation.objects(org=org, user=user)
            for invitation in org_invitations:
                # user has already been invited for this organization, resend
                # registration/invitation email.
                if team_id not in invitation.teams:
                    invitation.teams.append(team_id)
                    invitation.save()
                pending_teams = invitation.teams
                invitoken = invitation.token
                break

            if not invitoken:
                # if there is no invitation create it
                new_invitation = MemberInvitation()
                new_invitation.user = user
                new_invitation.org = org
                new_invitation.teams.append(team_id)
                new_invitation.token = invitoken = get_secure_rand_token()
                try:
                    new_invitation.save()
                except:
                    TeamOperationError('Could not send invitation')
                pending_teams = new_invitation.teams

            # create appropriate email body
            if len(pending_teams) > 1:
                team_name = 'following teams: "'
                pending_team_names = []
                for pending_team_id in pending_teams:
                    try:
                        pending_team = org.get_team_by_id(pending_team_id)
                        pending_team_names.append(pending_team.name)
                    except:
                        pass
                team_name += '", "'.join(pending_team_names) + '"'
            else:
                team_name = '"' + team.name + '" team'
            if user.status == 'pending':
                body = config.REGISTRATION_AND_ORG_INVITATION_EMAIL_BODY % \
                (auth_context.user.get_nice_name(),
                 org.name,
                 team_name,
                 config.CORE_URI,
                 user.activation_key,
                 invitoken,
                 's' if len(pending_teams) > 1 else '',
                 config.CORE_URI)
            else:
                body = config.USER_CONFIRM_ORG_INVITATION_EMAIL_BODY % \
                                (auth_context.user.get_nice_name(),
                                 org.name,
                                 team_name,
                                 config.CORE_URI,
                                 invitoken,
                                 's' if len(pending_teams) > 1 else '',
                                 config.CORE_URI)
            return_val['pending'] = True
            log.info("Sending invitation to user with email '%s' for team %s "
                     "of org %s with token %s", user.email, team.name,
                     auth_context.org.name, invitoken)

        else:
            team = org.get_team_by_id(team_id)
            if user in team.members:
                raise MemberConflictError('Member already in team')
            org.add_member_to_team_by_id(team_id, user)
            org.save()
            subject = config.ORG_NOTIFICATION_EMAIL_SUBJECT
            body = config.USER_NOTIFY_ORG_TEAM_ADDITION % (team.name,
                                                           org.name,
                                                           config.CORE_URI)
            return_val['pending'] = False

            # if one of the org owners adds him/herself to team don't send email
            if user == auth_context.user:
                return return_val

        tasks.send_email.delay(subject, body, user.email)
        ret.append(return_val)

    trigger_session_update(auth_context.owner, ['org'])
    return ret


@view_config(route_name='confirm_invitation', request_method='GET')
def confirm_invitation(request):
    """
    Confirm that a user want to participate in team
    If user has status pending then he/she will be redirected to confirm
    to finalize registration and only after the process has finished
    successfully will he/she be added to the team.
    ---
    invitoken:
      description: member's invitation token
      type: string
      required: true

    """
    try:
        auth_context = auth_context_from_request(request)
    except UserUnauthorizedError:
        auth_context = None
    params = params_from_request(request)
    invitoken = params.get('invitoken', '')
    if not invitoken:
        raise RequiredParameterMissingError('invitoken')
    try:
        invitation = MemberInvitation.objects.get(token=invitoken)
    except DoesNotExist:
        raise NotFoundError('Invalid invitation token')

    user = invitation.user
    # if user registration is pending redirect to confirm registration
    if user.status == 'pending':
        key = params.get('key')
        if not key:
            key = user.activation_key
        uri = request.route_url('confirm',
                                _query={'key': key, 'invitoken': invitoken})
        raise RedirectError(uri)

    # if user is confirmed but not logged in then redirect to log in page
    if not auth_context:
        uri = request.route_url('login', _query={'invitoken': invitoken})
        raise RedirectError(uri)

    # if user is logged in then make sure it's his invitation that he is
    # confirming. if it's not redirect to home but don't confirm invitation.
    if invitation.user != auth_context.user:
        return HTTPFound('/')

    org = invitation.org
    for team_id in invitation.teams:
        try:
            org.add_member_to_team_by_id(team_id, user)
        except:
            pass

    try:
        org.save()
    except:
        raise TeamOperationError()

    try:
        invitation.delete()
    except:
        pass

    args = {
        'request': request,
        'user_id': auth_context.user,
        'org': org
    }
    if session_from_request(request).context.get('social_auth_backend'):
        args.update({
            'social_auth_backend': session_from_request(request).context.get('social_auth_backend')
        })
    reissue_cookie_session(**args)

    trigger_session_update(auth_context.owner, ['org'])

    return HTTPFound('/')


# SEC
@view_config(route_name='api_v1_team_member', request_method='DELETE', renderer='json')
def delete_member_from_team(request):
    """
    Delete a team's member entry from the db.
    It means remove member from list and save org.
    Only available to organization owners.
    ---
    org_id:
      description: The team's org id
      type: string
      required: true
    team_id:
      description: The team's id
      type: string
      required: true
    user_id:
      description: The user's id
      type: string
      required: true
    """
    auth_context = auth_context_from_request(request)

    user_id = request.matchdict['user_id']
    org_id = request.matchdict['org_id']
    team_id = request.matchdict['team_id']

    # SEC check if owner
    if not (auth_context.org and auth_context.is_owner()
            and auth_context.org.id == org_id):
        raise OrganizationAuthorizationFailure()

    # Check if team entry exists
    try:
        team = auth_context.org.get_team_by_id(team_id)
    except DoesNotExist:
        raise TeamNotFound()

    # check if user exists
    try:
        user = User.objects.get(id=user_id)
    except DoesNotExist:
        raise UserNotFoundError()

    # check if user has a pending invitation.
    if user not in team.members:
        try:
            invitation = \
                MemberInvitation.objects.get(user=user, org=auth_context.org)
            # remove team from user's invitation. if there are no more teams
            # then revoke the invitation.
            if team_id not in invitation.teams:
                raise NotFoundError()
            invitation.teams.remove(team_id)
            if len(invitation.teams) == 0:
                subject = config.NOTIFY_INVITATION_REVOKED_SUBJECT
                body = config.NOTIFY_INVITATION_REVOKED % \
                       (auth_context.org.name, config.CORE_URI)
                try:
                    invitation.delete()
                except ValidationError as e:
                    raise BadRequestError(
                        {"msg": e.message, "errors": e.to_dict()})
                except OperationError:
                    raise TeamOperationError()
                # notify user that his invitation has been revoked
                tasks.send_email.delay(subject, body, user.email)
            else:
                try:
                    invitation.save()
                except ValidationError as e:
                    raise BadRequestError(
                        {"msg": e.message, "errors": e.to_dict()})
                except OperationError:
                    raise TeamOperationError()

            trigger_session_update(auth_context.owner, ['org'])
            return OK
        except:
            raise MemberNotFound()

    # if user belongs in more than one teams then just remove him from the team
    # otherwise remove him both from team and the organization.
    remove_from_org = True
    auth_context.org.remove_member_from_team_by_id(team_id, user)
    for team in auth_context.org.teams:
        if user in team.members and team.id != team_id:
            # if user is in some other team too then just remove him from the
            # team.
            remove_from_org = False
            break

    subject = config.ORG_TEAM_STATUS_CHANGE_EMAIL_SUBJECT
    if remove_from_org:
        body = config.NOTIFY_REMOVED_FROM_ORG % \
               (auth_context.org.name, config.CORE_URI)
        auth_context.org.remove_member_from_members(user)
    else:
        body = config.NOTIFY_REMOVED_FROM_TEAM % \
        (team.name,
         auth_context.org.name,
         auth_context.user.get_nice_name(),
         config.CORE_URI)

    try:
        auth_context.org.save()
    except ValidationError as e:
        raise BadRequestError({"msg": e.message, "errors": e.to_dict()})
    except OperationError:
        raise TeamOperationError()

    if user != auth_context.user:
        tasks.send_email.delay(subject, body, user.email)

    trigger_session_update(auth_context.owner, ['org'])

    return OK


# SEC
@view_config(route_name='api_v1_team_policy', request_method='GET', renderer='json')
def list_team_policy(request):
    """
    List team's policy.
    Only available to organization owners.
    ---
    org_id:
      description: The team's org id
      type: string
      required: true
    team_id:
      description: The team's id
      type: string
      required: true
    """

    auth_context = auth_context_from_request(request)

    org_id = request.matchdict['org_id']
    team_id = request.matchdict['team_id']

    # SEC check if owner
    if not (auth_context.org and auth_context.is_owner()
            and auth_context.org.id == org_id):
        raise OrganizationAuthorizationFailure()

    # Check if team entry exists
    try:
        team = auth_context.org.get_team_by_id(team_id)
    except DoesNotExist:
        raise TeamNotFound()

    team_dict = team.as_dict()
    policy = team_dict['policy']

    return policy


# SEC
@view_config(route_name='api_v1_team_policy', request_method='POST', renderer='json')
def edit_team_policy_operator(request):
    """
    Edit team policy operator (aka default rule).
    Only available to organization owners.
    ---
    org_id:
      description: The team's org id
      type: string
      required: true
    team_id:
      description: The team's id
      type: string
      required: true
    policy_operator:
      description: The policy operator (ALLOW or DENY)
      type: string
      required: true
    """

    params = params_from_request(request)
    auth_context = auth_context_from_request(request)

    org_id = request.matchdict['org_id']
    team_id = request.matchdict['team_id']
    policy_operator = params.get('policy_operator', '').upper()

    if policy_operator not in ['ALLOW', 'DENY']:
        raise PolicyError("Policy operator must be either allow or deny")

    # SEC check if owner
    if not (auth_context.org and auth_context.is_owner() and
            auth_context.org.id == org_id):
        raise OrganizationAuthorizationFailure()

    # Check if team entry exists
    try:
        team = auth_context.org.get_team_by_id(team_id)
    except DoesNotExist:
        raise TeamNotFound()

    team.policy.operator = policy_operator
    team_dict = team.as_dict()
    policy = team_dict['policy']

    try:
        auth_context.org.save()
    except ValidationError as e:
        raise BadRequestError({"msg": e.message, "errors": e.to_dict()})
    except OperationError:
        raise TeamOperationError()
    log.info("Editing team policy operator  with name '%s'.", team.name)
    return policy


# SEC
@view_config(route_name='api_v1_policy_rules', request_method='POST', renderer='json')
def append_rule_to_policy(request):
    """
    Add rule to policy rules list
    Only available to organization owners.
    ---
    org_id:
      description: The team's org id
      type: string
      required: true
    team_id:
      description: The team's id
      type: string
      required: true
    operator:
      description: The policy operator (ALLOW or DENY)
      type: string
      required: true
    rtype:
      description: The rule type
      type: string
    action:
      description: The rule action depends from rtype
      type: string
    rid:
      description: where the rule acts on
      type: string
    rtags:
      description: where the rule acts on
      type: string
    """

    params = params_from_request(request)
    auth_context = auth_context_from_request(request)

    org_id = request.matchdict['org_id']
    team_id = request.matchdict['team_id']

    # SEC check if owner
    if not (auth_context.org and auth_context.is_owner()
            and auth_context.org.id == org_id):
        raise OrganizationAuthorizationFailure()

    # Check if team entry exists
    try:
        team = auth_context.org.get_team_by_id(team_id)
    except DoesNotExist:
        raise TeamNotFound()

    rtags = params.get('rtags')
    if rtags and not isinstance(rtags, dict) and rtags != '':
        try:
            rtags = json.loads(rtags)
        except:
            raise BadRequestError('Rtags are not in an acceptable form')

    rule = Rule()
    rule.operator = params.get('operator')
    rule.rtype = params.get('rtype')
    rule.action = params.get('action')
    rule.rid = params.get('rid')
    rule.rtags = rtags

    rule.clean()
    validate_rule_rid(rule, auth_context.owner)

    team.policy.rules.append(rule)
    team_dict = team.as_dict()
    try:
        auth_context.org.save()
    except ValidationError as e:
        raise BadRequestError({"msg": e.message, "errors": e.to_dict()})
    except OperationError:
        raise TeamOperationError()
    log.info("Append new rule to team with name '%s'.", team.name)
    return {'rule': team_dict['policy']['rules'][-1]}


# SEC
@view_config(route_name='api_v1_policy_rule', request_method='POST', renderer='json')
def insert_rule_to_policy(request):
    """
    Insert rule to policy rules list by index id
    Only available to organization owners.
    ---
    org_id:
      description: The team's org id
      type: string
      required: true
    team_id:
      description: The team's id
      type: string
      required: true
    index_id:
      description: The index id
      type: string
      required: true
    operator:
      description: The policy operator (ALLOW or DENY)
      type: string
      required: true
    rtype:
      description: The rule type
      type: string
    action:
      description: The rule action depends from rtype
      type: string
    rid:
      description: where the rule acts on
      type: string
    rtags:
      description: where the rule acts on
      type: string
    """
    params = params_from_request(request)
    auth_context = auth_context_from_request(request)

    org_id = request.matchdict['org_id']
    team_id = request.matchdict['team_id']
    index_id = int(request.matchdict['index_id'])

    # SEC check if owner
    if not (auth_context.org and auth_context.is_owner()
            and auth_context.org.id == org_id):
        raise OrganizationAuthorizationFailure()

    # Check if entry exists
    try:
        team = auth_context.org.get_team_by_id(team_id)
    except DoesNotExist:
        raise TeamNotFound()

    # Check if index_id is in list length
    if index_id < 0 or index_id > len(team.policy.rules):
        raise PolicyError('Index id must be minor than rules length!')

    rule = Rule()
    rule.operator = params.get('operator')
    rule.rtype = params.get('rtype')
    rule.action = params.get('action')
    rule.rid = params.get('rid')
    rule.rtags = params.get('rtags')

    rule.clean()
    validate_rule_rid(rule, auth_context.owner)

    team.policy.rules.insert(index_id, rule)
    team_dict = team.as_dict()
    try:
        team.save()
    except ValidationError as e:
        raise BadRequestError({"msg": e.message, "errors": e.to_dict()})
    except OperationError:
        raise TeamOperationError()
    log.info("Append new rule to team with name '%s'.", team.name)
    return {'rule': team_dict['policy']['rules'][index_id]}


# SEC
@view_config(route_name='api_v1_policy_rule', request_method='PUT', renderer='json')
def edit_rule_to_policy(request):
    """
    Edit/replace one rule of policy rules list
    It means insert it at the policy rules list by index id
    only rid or rtag
    ---
    org_id:
      description: The team's org id
      type: string
      required: true
    team_id:
      description: The team's id
      type: string
      required: true
    index_id:
      description: The index id
      type: string
      required: true
    operator:
      description: The policy operator (ALLOW or DENY)
      type: string
      required: true
    rtype:
      description: The rule type
      type: string
    action:
      description: The rule action depends from rtype
      type: string
    rid:
      description: where the rule acts on
      type: string
    rtags:
      description: where the rule acts on
      type: string
    """
    params = params_from_request(request)
    auth_context = auth_context_from_request(request)

    org_id = request.matchdict['org_id']
    team_id = request.matchdict['team_id']
    index_id = int(request.matchdict['index_id'])

    # SEC Check if owner is authorized
    if not (auth_context.org and auth_context.is_owner()
            and auth_context.org.id == org_id):
        raise OrganizationAuthorizationFailure()

    # Check if entry exists
    try:
        team = auth_context.org.get_team_by_id(team_id)
    except DoesNotExist:
        raise TeamNotFound()

    # Check if index_id is in list length
    if index_id < 0 or index_id > len(team.policy.rules):
        raise PolicyError('Index id must be minor than rules length!')

    rule = Rule()
    rule.operator = params.get('operator')
    rule.rtype = params.get('rtype')
    rule.action = params.get('action')
    rule.rid = params.get('rid')
    rule.rtags = params.get('rtags')

    rule.clean()
    validate_rule_rid(rule, auth_context.owner)

    team.policy.rules[index_id] = rule
    team_dict = team.as_dict()
    try:
        team.save()
    except ValidationError as e:
        raise BadRequestError({"msg": e.message, "errors": e.to_dict()})
    except OperationError:
        raise TeamOperationError()
    log.info("Edit ew rule to team with name '%s'.", team.name)
    return {'rule': team_dict['policy']['rules'][index_id]}


# SEC
@view_config(route_name='api_v1_policy_rule', request_method='PATCH', renderer='json')
def patch_rule_to_policy(request):
    """
     Patch rule
     Like edit rule with the following differences:
     1)not all fields need to be specified, only the ones being modified
     2) extra field pos is supported to move the rule up or down the list
    ---
    org_id:
      description: The team's org id
      type: string
      required: true
    team_id:
      description: The team's id
      type: string
      required: true
    index_id:
      description: The index id
      type: string
      required: true
    operator:
      description: The policy operator (ALLOW or DENY)
      type: string
      required: true
    rtype:
      description: The rule type
      type: string
    action:
      description: The rule action depends from rtype
      type: string
    rid:
      description: where the rule acts on
      type: string
    rtags:
      description: where the rule acts on
      type: string
    """

    params = params_from_request(request)
    auth_context = auth_context_from_request(request)

    org_id = request.matchdict['org_id']
    team_id = request.matchdict['team_id']
    index_id = int(request.matchdict['index_id'])

    pos = int(params.get('pos'))

    # SEC Check if owner is authorized
    if not (auth_context.org and auth_context.is_owner()
            and auth_context.org.id == org_id):
        raise OrganizationAuthorizationFailure()

    # Check if entry exists
    try:
        team = auth_context.org.get_team_by_id(team_id)
    except DoesNotExist:
        raise TeamNotFound()

    # Check if index_id is in list length
    if index_id < 0:
        raise PolicyError('Index id must be greater than zero!')
    elif index_id > len(team.policy.rules):
        raise PolicyError('Index id must be minor than rules length!')

    rule = Rule()
    rule.operator = params.get('operator')
    rule.rtype = params.get('rtype')
    rule.action = params.get('action')
    rule.rid = params.get('rid')
    rule.rtags = params.get('rtags')

    rule.clean()
    validate_rule_rid(rule, auth_context.owner)

    team.policy.rules[index_id] = rule

    teams_list = team.policy.rules
    teams_list.insert(pos, teams_list.pop(index_id))
    team_dict = team.as_dict()
    try:
        team.save()
    except ValidationError as e:
        raise BadRequestError({"msg": e.message, "errors": e.to_dict()})
    except OperationError:
        raise TeamOperationError()
    log.info("Patch rule to team with name '%s'.", team.name)
    return {'rule': team_dict['policy']['rules'][pos]}


# SEC
@view_config(route_name='api_v1_policy_rule', request_method='DELETE', renderer='json')
def delete_rule_from_policy(request):
    """
    Delete rule
    It means pop it from the list and save team
    ---
    org_id:
      description: The team's org id
      type: string
      required: true
    team_id:
      description: The team's id
      type: string
      required: true
    index_id:
      description: The index id
      type: string
      required: true
    """

    auth_context = auth_context_from_request(request)

    org_id = request.matchdict['org_id']
    team_id = request.matchdict['team_id']
    index_id = int(request.matchdict['index_id'])

    # SEC Check if owner is authorized
    if not (auth_context.org and auth_context.is_owner()
            and auth_context.org.id == org_id):
        raise OrganizationAuthorizationFailure()

    # Check if entry exists
    try:
        team = auth_context.org.get_team_by_id(team_id)
    except DoesNotExist:
        raise TeamNotFound()

    # Check if index_id is in list length
    if index_id < 0 or index_id > len(team.policy.rules):
        raise PolicyError('Index id must be minor than rules length!')

    team.policy.rules.pop(index_id)
    try:
        team.save()
    except ValidationError as e:
        raise BadRequestError({"msg": e.message, "errors": e.to_dict()})
    except OperationError:
        raise TeamOperationError()
    return OK


# SEC
@view_config(route_name='api_v1_team_policy', request_method='PUT', renderer='json')
def edit_team_policy(request):
    """
    Edit team policy operator (aka default rule)
    Specific api point for the moment of first iteration. Saves rules' list
    Org owner required.
    ---
    org_id:
      description: The team's org id
      type: string
      required: true
    team_id:
      description: The team's id
      type: string
      required: true
    policy:
      description: The team's policy
      type: dict
      required: true
    """
    params = params_from_request(request)
    auth_context = auth_context_from_request(request)

    org_id = request.matchdict['org_id']
    team_id = request.matchdict['team_id']
    policy = params.get('policy', {})
    if type(policy) != dict:
        raise BadRequestError("policy should be a dictionary")

    # SEC Check if owner is authorized
    if not (auth_context.org and auth_context.is_owner() and
            auth_context.org.id == org_id):
        raise OrganizationAuthorizationFailure()

    # Check if team entry exists
    try:
        team = auth_context.org.get_team_by_id(team_id)
    except DoesNotExist:
        raise TeamNotFound('Team with id %s does not exist', team_id)

    # check policy operator
    policy_operator = policy.get('operator', '').upper()
    if policy_operator not in ['ALLOW', 'DENY']:
        raise PolicyError('No policy operator provided')

    # get the list of the rules
    team.policy.operator = policy_operator
    rules = policy.get('rules', [])
    if type(rules) != list:
        raise PolicyError('Rules should be a list')

    new_rule_list = []
    for r in rules:
        if type(r) != dict:
            raise PolicyError('Each rule must be a dict')

        rule = Rule()
        rule.operator = r.get('operator')
        rule.rtype = r.get('rtype')
        rule.action = r.get('action')
        rule.rid = r.get('rid')
        rule.rtags = r.get('rtags')

        rule.clean()
        validate_rule_rid(rule, auth_context.owner)

        new_rule_list.append(rule)

    # Delete previous rules
    team.policy.rules.delete()
    # Add new rules to the list
    team.policy.rules.extend(new_rule_list)

    try:
        team.save()
    except ValidationError as e:
        raise BadRequestError({"msg": e.message, "errors": e.to_dict()})
    except OperationError:
        raise TeamOperationError()
    log.info("Editing team's policy with name '%s'.", team.name)
    return OK


# SEC
@view_config(route_name='login', request_method='POST', renderer='json')
@view_config(route_name='login_service', request_method='POST',
             renderer='json')
def login(request):
    """
    User posts authentication credentials (email, password).
    If there is a 'return_to' parameter the user will be redirected to this
    local url upon successful authentication.
    There is also an optional 'service' parameter, mainly meant to be used for
    SSO.
    ---
    email:
      description: user's email
      type: string
      required: true
    password:
      description: user's password
      type: string
      required: true
    service:
      description: used for SSO
      type: string

    """
    params = params_from_request(request)
    email = params.get('email')
    password = params.get('password', '')
    service = request.matchdict.get('service') or params.get('service') or ''
    return_to = params.get('return_to')
    if return_to:
        return_to = urllib.unquote(return_to)
    else:
        return_to = '/'
    mist_api_token = params.get('token')

    if not email:
        raise RequiredParameterMissingError('email')
    email = email.lower()
    try:
        user = User.objects.get(email=email)
    except (UserNotFoundError, DoesNotExist):
        raise UserUnauthorizedError()
    if not user.status == 'confirmed':
        raise UserUnauthorizedError("User account has not been confirmed.")

    if password:
        # rate limit user logins
        max_logins = config.FAILED_LOGIN_RATE_LIMIT['max_logins']
        max_logins_period = config.FAILED_LOGIN_RATE_LIMIT['max_logins_period']
        block_period = config.FAILED_LOGIN_RATE_LIMIT['block_period']

        # check if rate limiting in place
        incidents = get_log_events(user_id=user.id, event_type='incident',
                                   action='login_rate_limiting',
                                   start=time() - max_logins_period)
        incidents = [inc for inc in incidents
                     if inc.get('ip') == ip_from_request(request)]
        if len(incidents):
            secs = incidents[0]['time'] + block_period - time()
            raise LoginThrottledError("Try again in %d seconds." % secs)

        if not user.check_password(password):
            # check if rate limiting condition just got triggered
            logins = list(get_log_events(
                user_id=user.id, event_type='request', action='login',
                error=True, start=time() - max_logins_period))
            logins = [login for login in logins
                      if login.get('request_ip') == ip_from_request(request)]
            if len(logins) > max_logins:
                log_event(owner_id=user.id, user_id=user.id,
                          event_type='incident',
                          action='login_rate_limiting',
                          ip=ip_from_request(request))
                # alert admins something nasty is going on
                subject = config.FAILED_LOGIN_ATTEMPTS_EMAIL_SUBJECT
                body = config.FAILED_LOGIN_ATTEMPTS_EMAIL_BODY % (
                    user.email,
                    ip_from_request(request),
                    max_logins,
                    max_logins_period,
                    block_period
                )
                send_email(subject, body, config.NOTIFICATION_EMAIL['ops'])
            raise UserUnauthorizedError()
    elif mist_api_token:
        if mist_api_token != user.mist_api_token:
            raise UserUnauthorizedError()
    else:
        raise RequiredParameterMissingError("'password' or 'token'")

    reissue_cookie_session(request, user)

    user.last_login = time()
    user.user_agent = request.user_agent
    user.save()

    if not service:
        # TODO: check that return_to is a local url
        redirect = return_to
    else:
        raise BadRequestError("Invalid service '%s'." % service)

    if params.get('invitoken'):
        confirm_invitation(request)

    return {
        'auth': True,
        'redirect': redirect,
        'csrf_token': get_csrf_token(request),
    }


@view_config(route_name='switch_context', request_method='GET')
@view_config(route_name='switch_context_org', request_method='GET')
def switch_org(request):
    """
    Switch user's context.
    Personal or organizational
    ---
    org_id:
      description: The team's org id
      type: string
      required: true

    """
    org_id = request.matchdict.get('org_id')
    user = user_from_request(request)
    params = params_from_request(request)
    return_to = params.get('return_to', '')
    org = None
    if org_id:
        try:
            org = Organization.objects.get(id=org_id)
        except me.DoesNotExist:
            raise ForbiddenError()
        if user not in org.members:
            raise ForbiddenError()
    reissue_cookie_session(request, user, org=org, after=1)

    raise RedirectError(urllib.unquote(return_to) or '/')


@view_config(route_name='login', request_method='GET',
             renderer='templates/home.pt')
@view_config(route_name='login_service', request_method='GET',
             renderer='templates/home.pt')
def login_get(request):
    """
    User visits login form.
    If there is a 'return_to' parameter the user will be redirected to this
    local url upon successful authentication.
    There is also an optional 'service' parameter, mainly meant to be used for
    SSO.
    ---
    return_to:
      description: if exists, redirect user
      type: string
    service:
      description: used for SSO
      type: string
    """

    # check if user sent a GET instead of POST, process it accordingly
    try:
        ret = login(request)
        if ret['auth']:
            return HTTPFound(ret['redirect'])
    except:
        pass
    service = request.matchdict.get('service', '')
    params = params_from_request(request)
    return_to = params.get('return_to', '')
    try:
        user = user_from_request(request)
        if not service:
            return HTTPFound(urllib.unquote(return_to) or '/')
        raise BadRequestError("Invalid service '%s'." % service)
    except UserUnauthorizedError:
        return {
            'login': 1,
            'service': service,
            'return_to': return_to,
            'layout': splash_layout(),
            'privacy_policy': config.PRIVACY_POLICY,
            'tos': config.TOS,
            'csrf_token': json.dumps(get_csrf_token(request)),
            'css_build': config.CSS_BUILD,
            'js_build': config.JS_BUILD,
            'last_build': config.LAST_BUILD
        }


@view_config(route_name='logout', request_method=('GET', 'POST'))
def logout(request):
    """
    User logs out.
    If user is an admin under su, he returns to his regular user.
    """
    user = user_from_request(request)
    session = session_from_request(request)
    if isinstance(session, ApiToken):
        raise ForbiddenError('If you wish to revoke a token use the /tokens'
                             ' path')
    real_user = session.get_user(effective=False)

    # this will revoke all the tokens sent by the provider
    sso_backend = session.context.get('social_auth_backend')
    if sso_backend:
        initiate_social_auth_request(request, backend=sso_backend)
        try:
            request.backend.disconnect(user=user,
                                       association_id=None,
                                       request=request)
        except Exception as e:
            log.info('There was an exception while revoking tokens for user'
                     ' %s: %s' % (user.email, repr(e)))
    if user != real_user:
        log.warn("Su logout")
        reissue_cookie_session(request, real_user)
    else:
        reissue_cookie_session(request)
    ibm_marketplace_redirect = session.context.get('from_ibm')
    if user.is_ibm_user and ibm_marketplace_redirect:
        raise RedirectError(config.IBM_MARKETPLACE_URL)
    return HTTPFound('/')


@view_config(route_name='register', request_method='POST', renderer='json')
def register(request):
    """
    New user signs up.
    """
    params = params_from_request(request)
    email = params.get('email').encode('utf-8', 'ignore')
    promo_code = params.get('promo_code')
    name = params.get('name').encode('utf-8', 'ignore')
    token = params.get('token')
    selected_plan = params.get('selected_plan')
    request_demo = params.get('request_demo')
    request_beta = params.get('request_beta', False)

    if not email or not email.strip():
        raise RequiredParameterMissingError('email')
    if not name or not name.strip():
        raise RequiredParameterMissingError('name')
    if type(request_demo) != bool:
        raise BadRequestError('Request demo must be a boolean value')

    name = name.strip().split(" ", 1)
    email = email.strip().lower()

    if type(name) == unicode:
        name = name.encode('utf-8', 'ignore')
    if not request_beta:
        try:
            user = mist.core.user.models.User.objects.get(email=email)
            if user.status == 'confirmed' and not request_demo:
                raise ConflictError("User already registered "
                                    "and confirmed email.")
        except me.DoesNotExist:
            first_name = name[0]
            last_name = name[1] if len(name) > 1 else ""
            user, org = register_user(email, first_name, last_name, 'email',
                                      selected_plan, promo_code, token)

        if user.status == 'pending':
            # if user is not confirmed yet resend the email
            subject = config.CONFIRMATION_EMAIL_SUBJECT
            body = config.CONFIRMATION_EMAIL_BODY % ((user.first_name + " " +
                                                      user.last_name),
                                                     config.CORE_URI,
                                                     user.activation_key,
                                                     ip_from_request(request),
                                                     config.CORE_URI)

            if not send_email(subject, body, user.email):
                raise ServiceUnavailableError("Could not send "
                                              "confirmation email.")

    if request_demo:
        # if user requested a demo then notify the mist.io team
        subject = "Demo request"
        body = "User %s has requested a demo\n" % user.email
        tasks.send_email.delay(subject, body, config.NOTIFICATION_EMAIL['demo'])
        user.requested_demo = True
        user.demo_request_date = time()
        user.save()

        msg = "Dear %s %s, we will contact you within 24 hours to schedule a " \
              "demo. In the meantime, we sent you an activation email so you" \
              " can create an account to test Mist.io. If the email doesn't" \
              " appear in your inbox, check your spam folder." \
              % (user.first_name, user.last_name)
    elif request_beta:
        user = None
        # if user requested a demo then notify the mist.io team
        subject = "Private beta request"
        body = "User %s <%s> has requested access to the private beta\n" % \
            (params.get('name').encode('utf-8', 'ignore'), email)
        tasks.send_email.delay(subject, body, config.NOTIFICATION_EMAIL['demo'])

        msg = "Dear %s, we will contact you within 24 hours with more " \
              "information about the Mist.io private beta program. In the " \
              "meantime, if you have any questions don't hesitate to contact" \
              " us at info@mist.io" % params.get('name').encode('utf-8', 'ignore')
    else:
        msg = "Dear %s %s, you will soon receive an activation email. If it " \
              "doesn't appear in your Inbox within a few minutes, please " \
              "check your spam folder." % (user.first_name, user.last_name)

    return {
        'msg': msg,
        'user_ga_id': user and user.get_external_id('ga'),
        'user_id': user and user.id}


@view_config(route_name='request_info', request_method='POST', renderer='json')
def request_info(request):
    """
    User requests info about enterprise plan.
    User's data are sent to sales@mist.io.
    """
    params = params_from_request(request)
    name = params.get('name').encode('utf-8', 'ignore')
    details = params.get('details').encode('utf-8', 'ignore')
    comments = params.get('comments').encode('utf-8', 'ignore')

    if not name or not name.strip():
        raise RequiredParameterMissingError('name')
    if not details or not details.strip():
        raise RequiredParameterMissingError('details')

    subject = "Enterprise Plan request"
    body = "User %s has requested info about enterprise plan\n" \
            "Contact Details: %s \n" \
            "Comments: %s \n" % (name, details, comments)

    tasks.send_email.delay(subject, body, config.NOTIFICATION_EMAIL['sales'])


@view_config(route_name='confirm', request_method='GET')
def confirm(request):
    """
    Confirm a user's email address when signing up.
    After registering, the user is sent a confirmation email to his email
    address with a link containing a token that directs the user to this view
    to confirm his email address.
    If invitation token exists redirect to set_password
    """
    params = params_from_request(request)
    key = params.get('key')
    if not key:
        raise RequiredParameterMissingError('key')

    try:
        user = User.objects.get(activation_key=key)
    except me.DoesNotExist:
        return HTTPFound('/#badkey')
    if user.status != 'pending' or user.password:
        # if user has an invitation token but has been confirmed call the
        # confirm invitation token
        if params.get('invitoken'):
            return confirm_invitation(request)
        else:
            return HTTPFound('/#alreadyconfirmed')

    token = get_secure_rand_token()
    key = encrypt("%s:%s" % (token, user.email), config.SECRET)
    user.password_set_token = token
    user.password_set_token_created = time()
    user.password_set_user_agent = request.user_agent
    log.debug("will now save (register)")
    user.save()

    invitoken = params.get('invitoken')
    url = request.route_url('set_password', _query={'key': key})
    if invitoken:
        try:
            MemberInvitation.objects.get(token=invitoken)
            url += '&invitoken=' + invitoken
        except DoesNotExist:
            pass

    return HTTPFound(url)


@view_config(route_name='forgot_password', request_method='POST')
def forgot_password(request):
    """
    User visits password forgot form and submits his email
    or user presses the set password button in the account page
    and has registered through the SSO and has no previous
    password set in the database. In the latter case the email
    will be fetched from the session.
    """
    try:
        email = user_from_request(request).email
    except UserUnauthorizedError:
        email = params_from_request(request).get('email', '')

    try:
        user = User.objects.get(email=email)
    except (UserNotFoundError, DoesNotExist):
        # still return OK so that there's no leak on valid email
        return OK

    if user.status != 'confirmed':
        # resend confirmation email
        user.activation_key = get_secure_rand_token()
        user.save()
        subject = config.CONFIRMATION_EMAIL_SUBJECT
        body = config.CONFIRMATION_EMAIL_BODY % ((user.first_name + " " +
                                                  user.last_name),
                                                 config.CORE_URI,
                                                 user.activation_key,
                                                 ip_from_request(request),
                                                 config.CORE_URI)

        if not send_email(subject, body, user.email):
            raise ServiceUnavailableError("Could not send confirmation email.")

        return OK

    token = get_secure_rand_token()
    user.password_reset_token = token
    user.password_reset_token_created = time()
    user.password_reset_token_ip_addr = ip_from_request(request)
    log.debug("will now save (forgot)")
    user.save()

    subject = config.RESET_PASSWORD_EMAIL_SUBJECT
    body = config.RESET_PASSWORD_EMAIL_BODY
    body = body % ( (user.first_name or "") + " " + (user.last_name or ""),
                   config.CORE_URI,
                   encrypt("%s:%s" % (token, email), config.SECRET),
                   user.password_reset_token_ip_addr,
                   config.CORE_URI)
    if not send_email(subject, body, email):
        log.info("Failed to send email to user %s for forgot password link" %
                 user.email)
        raise ServiceUnavailableError()
    log.info("Sent email to user %s\n%s" % (email, body))
    return OK


# SEC
@view_config(route_name='reset_password', request_method=('GET', 'POST'))
def reset_password(request):
    """
    User visits reset password form and posts his email address
    If he is logged in when he presses the link then he will be logged out
    and then redirected to the landing page with the reset password token.
    """
    params = params_from_request(request)
    key = params.get('key')

    if not key:
        raise BadRequestError("Reset password token is missing")
    reissue_cookie_session(request)  # logout

    # SEC decrypt key using secret
    try:
        (token, email) = decrypt(key, config.SECRET).split(':')
    except:
        raise BadRequestError("invalid password token.")

    try:
        user = User.objects.get(email=email)
    except (UserNotFoundError, DoesNotExist):
        raise UserUnauthorizedError()

    # SEC check status, token, expiration
    if token != user.password_reset_token:
        raise BadRequestError("Invalid reset password token.")
    delay = time() - user.password_reset_token_created
    if delay > config.RESET_PASSWORD_EXPIRATION_TIME:
        raise MethodNotAllowedError("Password reset token has expired.")

    if request.method == 'GET':
        return render_to_response(
            'templates/home.pt',
            {
                'layout': splash_layout(),
                'privacy_policy': config.PRIVACY_POLICY,
                'tos': config.TOS,
                'pw_reset': 1,
                'css_build': config.CSS_BUILD,
                'js_build': config.JS_BUILD,
                'last_build': config.LAST_BUILD,
                'csrf_token': json.dumps(get_csrf_token(request))
            },
            request=request
        )
    elif request.method == 'POST':

        password = params.get('password', '')
        if not password:
            raise RequiredParameterMissingError('password')

        # change password
        user.set_password(password)
        user.status = 'confirmed'
        # in case the use has been with a pending confirm state
        user.password_reset_token_created = 0
        user.save()

        reissue_cookie_session(request, user)

        return OK
    raise BadRequestError("Bad method %s" % request.method)


# SEC
@view_config(route_name='set_password', request_method=('GET', 'POST'))
def set_password(request):
    """
    User visits confirm link and sets password.
    User set password if he/she forgot his/her password, if he/she is invited
    by owner, if he/she signs up.
    """
    params = params_from_request(request)
    key = params.get('key', '')

    invitoken = params.get('invitoken', '')

    if not key:
        raise RequiredParameterMissingError('key')

    # SEC decrypt key using secret
    try:
        (token, email) = decrypt(key, config.SECRET).split(':')
    except:
        raise BadRequestError("invalid password token.")

    try:
        user = User.objects.get(email=email)
    except (UserNotFoundError, DoesNotExist):
        raise UserUnauthorizedError()

    if user.status != 'pending':
        raise ForbiddenError("Already confirmed and password set.")
    if token != user.password_set_token:
        raise BadRequestError("invalid set password token.")
    delay = time() - user.password_set_token_created
    if delay > config.RESET_PASSWORD_EXPIRATION_TIME:
        raise MethodNotAllowedError("Password set token has expired.")

    if request.method == 'GET':
        return render_to_response(
            'templates/home.pt',
            {
                'layout': splash_layout(),
                'privacy_policy': config.PRIVACY_POLICY,
                'tos': config.TOS,
                'pw_set': 1,
                'css_build': config.CSS_BUILD,
                'js_build': config.JS_BUILD,
                'last_build': config.LAST_BUILD,
                'csrf_token': json.dumps(get_csrf_token(request)),
                'invitoken': invitoken,
            },
            request=request
        )
    elif request.method == 'POST':
        password = params.get('password', '')
        if not password:
            raise RequiredParameterMissingError('password')
        # set password
        user.set_password(password)
        user.status = 'confirmed'
        user.activation_date = time()
        user.password_set_token = ""
        selected_plan = user.selected_plan
        user.selected_plan = ''
        user.last_login = time()

        # activate trial
        # plan = Plan()
        # plan.title = 'Startup'
        # plan.machine_limit = 20
        # plan.started = time()
        # plan.expiration = time() + 60 * 60 * 24 * 15
        # plan.isTrial = True
        # user.plans = []
        # user.plans.append(plan)

        user.save()

        body = "one step closer to world domination!\n%s/%s confirmed" \
            % (get_users_count(confirmed=True), get_users_count())
        subject = '[mist.io] new user: %s' % user.email,
        send_email(subject, body, 'we@mist.io')

        # log in user
        reissue_cookie_session(request, user)

        ret = {'selectedPlan': selected_plan}
        if user.promo_codes:
            promo_code = user.promo_codes[-1]
            promo = Promo.objects.get(code=promo_code)
            ret['hasPromo'] = True
            ret['sendToPurchase'] = promo.send_to_purchase

        if invitoken:
            try:
                MemberInvitation.objects.get(token=invitoken)
                confirm_invitation(request)
            except DoesNotExist:
                pass

        return render_to_response('json', ret, request)
    else:
        raise BadRequestError("Invalid HTTP method")


# SEC FIXME check actual permission instead of owner
@view_config(route_name='api_v1_monitoring',
             request_method='GET', renderer='json')
@view_config(route_name='monitoring', request_method='GET', renderer='json')
def check_monitoring(request):
    """
    Check monitoring
    Returns servers where monitoring is enabled, also existing rules
    """
    auth_context = auth_context_from_request(request)
    if not auth_context.is_owner():
        raise UnauthorizedError()
    return mist.core.methods.check_monitoring(auth_context.owner)


# SEC FIXME check actual permission instead of owner
@view_config(route_name='api_v1_monitoring',
             request_method='POST', renderer='json')
def update_monitoring_options(request):
    """
    Update monitoring options
    Set global email alerts for this organization
    ---
    alerts_email:
      type: string
      description: 'Can be an email address or more, separated by commas'
    """
    auth_context = auth_context_from_request(request)
    if not auth_context.is_owner():
        raise UnauthorizedError()
    params = params_from_request(request)
    alerts_email = params.get('alerts_email')
    return mist.core.methods.update_monitoring_options(auth_context.owner, alerts_email)


# SEC
@view_config(route_name='api_v1_machine_monitoring',
             request_method='POST', renderer='json')
@view_config(route_name='machine_monitoring',
             request_method='POST', renderer='json')
def update_monitoring(request):
    """
    Enable monitoring
    Enable monitoring for a machine.
    READ permission required on cloud.
    EDIT permission required on machine.
    ---
    cloud:
      in: path
      required: true
      type: string
    machine:
      in: path
      required: true
      type: string
    action:
      enum:
      - enable
      - disable
      type: string
    dns_name:
      type: string
    dry:
      default: false
      type: boolean
    name:
      description: ' Name of the plugin'
      type: string
    no_ssh:
      default: false
      type: boolean
    public_ips:
      items:
        type: string
      type: array
    """

    params = params_from_request(request)
    cloud_id = request.matchdict['cloud']
    machine_id = request.matchdict['machine']
    auth_context = auth_context_from_request(request)

    try:
        cloud = Cloud.objects.get(owner=auth_context.owner, id=cloud_id)
    except DoesNotExist:
        # TODO this code should be cleaned
        # cloud not found, perhaps standalone io is trying to enable monitoring
        # for a machine using the hosted service. in that case, we should have
        # cloud's info in params.
        # if not cloud:
        #     for key in ('cloud_title', 'cloud_provider', 'cloud_apikey',
        #                 'cloud_apisecret'):
        #         if key not in params:
        #             raise RequiredParameterMissingError(key)
        #     b_id = mist.io.methods.add_cloud(
        #         user,
        #         title=params['cloud_title'],
        #         provider=params['cloud_provider'],
        #         apikey=params['cloud_apikey'],
        #         apisecret=params['cloud_apisecret'],
        #         apiurl=params.get('cloud_apiurl', ''),
        #         tenant_name=params.get('cloud_tenant_name', ''),
        #         machine_hostname=params.get('name', ''),
        #         region=params.get('cloud_region', ''),
        #         remove_on_error=False,
        #     )
        #     log.info("Received cloud's information from standalone io.")
        #     if b_id != cloud_id:
        #         mist.io.methods.delete_cloud(user, b_id)
        #         raise BadRequestError("cloud id %s is invalid." % cloud_id)
        raise BadRequestError("Unknown cloud")

    # SEC require permission READ on cloud
    auth_context.check_perm("cloud", "read", cloud_id)

    try:
        machine = Machine.objects.get(cloud=cloud_id, machine_id=machine_id)
        machine_uuid = machine.id
    except me.DoesNotExist:
        machine_uuid = ""

    # SEC require permission EDIT on machine
    auth_context.check_perm("machine", "edit", machine_uuid)

    action = params.get('action')
    no_ssh = bool(params.get('no_ssh'))
    dry = bool(params.get('dry'))
    if not action:
        raise RequiredParameterMissingError('action')

    if action == 'enable':
        log.info("Enabling monitoring for %s, cloud %s, machine %s",
                 auth_context.owner.id, cloud_id, machine_id)
        name = params.get('name')
        dns_name = params.get('dns_name')
        if dns_name == 'n/a':
            dns_name = ''
        public_ips = params.get('public_ips', [])
        private_ips = params.get('private_ips', [])
        if isinstance(public_ips, basestring):
            public_ips = str(public_ips).split(',')
        if isinstance(private_ips, basestring):
            private_ips = str(private_ips).split(',')
        ret_dict = mist.core.methods.enable_monitoring(
            user=auth_context.owner,
            cloud_id=cloud_id,
            machine_id=machine_id,
            name=name,
            dns_name=dns_name,
            public_ips=public_ips,
            private_ips=private_ips,
            no_ssh=no_ssh,
            dry=dry,
        )

        return ret_dict  # extra_vars, command
    else:
        log.debug("Disabling monitoring for %s, cloud %s, machine %s",
                  auth_context.owner.id, cloud_id, machine_id)
        mist.core.methods.disable_monitoring(
            auth_context.owner, cloud_id, machine_id, no_ssh=no_ssh
        )
        return {}


# SEC
@view_config(route_name='api_v1_machine_monitoring',
             request_method='GET', renderer='json')
def show_monitoring_details(request):
    """
    Shows monitoring details for a machine
    Shows the monitoring command plus rules for this
    machine.
    READ permission required on cloud.
    EDIT permission required on machine.
    ---
    cloud:
      in: path
      required: true
      type: string
    machine:
      in: path
      required: true
      type: string
    """

    params = params_from_request(request)
    cloud_id = request.matchdict['cloud']
    machine_id = request.matchdict['machine']
    auth_context = auth_context_from_request(request)

    # SEC require permission READ on cloud
    auth_context.check_perm("cloud", "read", cloud_id)

    try:
        cloud = Cloud.objects.get(owner=auth_context.owner, id=cloud_id)
        machine = Machine.objects.get(cloud=cloud, machine_id=machine_id)
    except DoesNotExist:
        raise NotFoundError("Machine has no monitoring enabled")

    if not machine.hasMonitoring:
        raise MethodNotAllowedError("Machine doesn't have monitoring enabled.")

    # SEC require permission EDIT on machine
    auth_context.check_perm("machine", "edit", machine.id)

    ret_dict = mist.core.methods.show_monitoring_details(auth_context.owner, cloud_id, machine_id)
    return ret_dict

# SEC
@view_config(route_name='api_v1_stats', request_method='GET', renderer='json')
@view_config(route_name='stats', request_method='GET', renderer='json')
def get_stats(request):
    """
    Get monitor data for a machine.
    Get all monitor data for this machine.
    READ permission required on cloud.
    READ permission required on machine.
    ---
    cloud:
      in: path
      required: true
      type: string
    machine:
      in: path
      required: true
      type: string
    start:
      description: Time formatted as integer,
                   from when to fetch stats (default now)
      in: query
      required: false
      type: string
    stop:
      default: ''
      description: Time formatted as integer,
                   until when to fetch stats (default + 10 seconds)
      in: query
      required: false
      type: string
    step:
      default: ''
      description: Step to fetch stats (default 10 seconds)
      in: query
      required: false
      type: string
    metrics:
      default: ''
      in: query
      required: false
      type: string
    request_id:
      default: ''
      in: query
      required: false
      type: string
    """
    params = params_from_request(request)
    start = params.get('start')
    stop = params.get('stop')
    step = params.get('step')
    metrics = params.get('metrics')
    request_id = params.get('request_id')

    # expression = params.get('expression')
    cloud_id = request.matchdict['cloud']
    machine_id = request.matchdict['machine']
    auth_context = auth_context_from_request(request)

    # SEC require permission READ on cloud
    auth_context.check_perm("cloud", "read", cloud_id)

    try:
        machine = Machine.objects.get(cloud=cloud_id, machine_id=machine_id)
        machine_uuid = machine.id
    except me.DoesNotExist:
        machine_uuid = ""

    # SEC require permission READ on machine
    auth_context.check_perm("machine", "read", machine_uuid)

    data = mist.core.methods.get_stats(user=auth_context.owner,
                                       cloud_id=cloud_id,
                                       machine_id=machine_id,
                                       start=start,
                                       stop=stop,
                                       step=step,
                                       metrics=metrics)
    data['request_id'] = request_id
    return data


# SEC
@view_config(route_name='api_v1_metrics', request_method='GET',
             renderer='json')
@view_config(route_name='metrics', request_method='GET',
             renderer='json')
def find_metrics(request):
    """
    Get metrics of a machine.
    Get all metrics associated with specific machine.
    READ permission required on cloud.
    READ permission required on machine.
    ---
    cloud:
      in: path
      required: true
      type: string
    machine:
      in: path
      required: true
      type: string
    """
    cloud_id = request.matchdict['cloud']
    machine_id = request.matchdict['machine']
    auth_context = auth_context_from_request(request)

    # SEC require permission READ on cloud
    auth_context.check_perm("cloud", "read", cloud_id)

    try:
        machine = Machine.objects.get(cloud=cloud_id, machine_id=machine_id)
        machine_uuid = machine.id
    except me.DoesNotExist:
        machine_uuid = ""

    # SEC require permission READ on machine
    auth_context.check_perm("machine", "read", machine_uuid)

    return mist.core.methods.find_metrics(auth_context.owner, cloud_id,
                                          machine_id)


# SEC
@view_config(route_name='api_v1_metrics', request_method='PUT', renderer='json')
@view_config(route_name='metrics', request_method='PUT', renderer='json')
def assoc_metric(request):
    """
    Associate metric with machine
    READ permission required on cloud.
    EDIT_GRAPHS permission required on machine
    ---
    cloud:
      in: path
      required: true
      type: string
    machine:
      in: path
      required: true
      type: string
    metric_id:
      type: string
    """
    params = params_from_request(request)
    cloud_id = request.matchdict['cloud']
    machine_id = request.matchdict['machine']
    if 'metric_id' not in params:
        raise RequiredParameterMissingError('metric_id')
    metric_id = params['metric_id']
    auth_context = auth_context_from_request(request)

    # SEC require permission READ on cloud
    auth_context.check_perm("cloud", "read", cloud_id)

    try:
        machine = Machine.objects.get(cloud=cloud_id, machine_id=machine_id)
        machine_uuid = machine.id
    except me.DoesNotExist:
        machine_uuid = ""

    # SEC require permission EDIT_GRAPHS on machine
    auth_context.check_perm("machine", "edit_graphs", machine_uuid)

    mist.core.methods.assoc_metric(auth_context.owner, cloud_id, machine_id,
                                   metric_id)
    return {}


@view_config(route_name='api_v1_metrics',
             request_method='DELETE', renderer='json')
@view_config(route_name='metrics', request_method='DELETE', renderer='json')
def disassoc_metric(request):
    """
    Disassociate metric from machine.
    READ permission required on cloud.
    EDIT_GRAPHS permission required on machine
    ---
    cloud:
      in: path
      required: true
      type: string
    machine:
      in: path
      required: true
      type: string
    metric_id:
      type: string
    """
    params = params_from_request(request)
    cloud_id = request.matchdict['cloud']
    machine_id = request.matchdict['machine']
    if 'metric_id' not in params:
        raise RequiredParameterMissingError('metric_id')
    metric_id = params['metric_id']
    auth_context = auth_context_from_request(request)

    # SEC require READ permission on cloud
    auth_context.check_perm("cloud", "read", cloud_id)

    try:
        machine = Machine.objects.get(cloud=cloud_id, machine_id=machine_id)
        machine_uuid = machine.id
    except me.DoesNotExist:
        machine_uuid = ""

    # SEC require EDIT_GRAPHS permission on machine
    auth_context.check_perm("machine", "edit_graphs", machine_uuid)

    mist.core.methods.disassoc_metric(auth_context.owner, cloud_id, machine_id,
                                      metric_id)
    return {}


# SEC
@view_config(route_name='api_v1_metric', request_method='PUT', renderer='json')
@view_config(route_name='metric', request_method='PUT', renderer='json')
def update_metric(request):
    """
    Update a metric configuration.
    READ permission required on cloud.
    EDIT_CUSTOM_METRICS permission required on machine.
    ---
    metric:
      description: Metric_id (provided by self.get_stats() )
      in: path
      required: true
      type: string
    cloud_id:
      required: true
      type: string
    host:
      type: string
    machine_id:
      required: true
      type: string
    name:
      description: Name of the plugin
      type: string
    plugin_type:
      type: string
    unit:
      description: Optional. If given the new plugin will be measured
      according to this unit
      type: string
    """
    metric_id = request.matchdict['metric']
    params = params_from_request(request)
    name = params.get('name')
    unit = params.get('unit')
    cloud_id = params.get('cloud_id')
    machine_id = params.get('machine_id')
    auth_context = auth_context_from_request(request)

    if cloud_id and machine_id:

        # SEC require permission READ on cloud
        auth_context.check_perm("cloud", "read", cloud_id)

        try:
            machine = Machine.objects.get(
                cloud=cloud_id, machine_id=machine_id)
            machine_uuid = machine.id
        except me.DoesNotExist:
            machine_uuid = ""

        # SEC require permission EDIT_CUSTOM_METRICS on machine
        auth_context.check_perm("machine", "edit_custom_metrics", machine_uuid)

        # optionally also associate metric with some machine
        mist.core.methods.assoc_metric(auth_context.owner, cloud_id,
                                       machine_id, metric_id)

    else:

        # FIXME: this doesn't seem right
        # SEC require owner
        if not auth_context.is_owner():
            raise UnauthorizedError()

        mist.core.methods.update_metric(auth_context.owner, metric_id,
                                        name=name, unit=unit)
    return {}


# @view_config(route_name='api_v1_metric', request_method='DELETE', renderer='json')
# def remove_metric(request):
#     user = user_from_request(request)
#     metric_id = request.matchdict['metric']
#     mist.core.methods.remove_metric(user, metric_id)
#     return {}


# SEC
@view_config(route_name='new_metrics', request_method='POST')
def new_metrics(request):
    """
    Only monitor sends here auto discovered new metrics
    """
    payload = request.json_body
    uuid = payload['uuid']
    collectd_password = payload['collectd_password']
    metrics = payload['metrics']
    try:
        machine = Machine.objects.get(id=uuid)
    except DoesNotExist:
        raise BadRequestError("Machine not found")
    cloud = machine.cloud
    user = cloud.owner
    # cloud = machine.get_cloud()
    # user = cloud.get_owner()
    if not machine.hasMonitoring:
        raise BadRequestError("machine doesn't have monitoring enabled")
    # Making sure we get triggered by mist.monitor.

    # SEC FIXME: do proper auth, don't just compare the plaintext password :S
    if collectd_password != machine.collectd_password:
        raise UnauthorizedError()

    for item in metrics:
        metric_id, name, unit = item['alias'], item['name'], item['unit']
        metric = mist.core.methods.assoc_metric(user, machine.cloud.id,
                                                machine.machine_id, metric_id)
        # save metric metadata if not already there (from other machine)
        if not metric.name and name and not metric.unit and unit:
            mist.core.methods.update_metric(user, metric_id, name=name,
                                            unit=unit)
        elif not metric.name and name:
            mist.core.methods.update_metric(user, metric_id, name=name)
        elif not metric.unit and unit:
            mist.core.methods.update_metric(user, metric_id, unit=unit)
        log.info("Added autodiscovered new metric")
    return OK


# SEC FIXME: deploying a plugin isn't the same as editing a custom metric,
# it actually deploys and runs code on the server, it should have its own
# permission that should work a bit like it does with scripts
@view_config(route_name='api_v1_deploy_plugin',
             request_method='POST', renderer='json')
@view_config(route_name='deploy_plugin', request_method='POST', renderer='json')
def deploy_plugin(request):
    """
    Deploy a plugin on a machine.
    Deploy a plugin on the specific machine.
    READ permission required on cloud.
    EDIT_CUSTOM_METRICS permission required on machine.
    ---
    cloud:
      in: path
      required: true
      type: string
    machine:
      in: path
      required: true
      type: string
    plugin:
      in: path
      required: true
      type: string
    host:
      required: true
      type: string
    name:
      required: true
      type: string
    plugin_type:
      default: python
      enum:
      - python
      required: true
      type: string
    read_function:
      required: true
      type: string
    unit:
      type: string
    value_type:
      default: gauge
      type: string
    """
    cloud_id = request.matchdict['cloud']
    machine_id = request.matchdict['machine']
    plugin_id = request.matchdict['plugin']
    params = params_from_request(request)
    plugin_type = params.get('plugin_type')
    host = params.get('host')
    auth_context = auth_context_from_request(request)

    # SEC check permission READ on cloud
    auth_context.check_perm("cloud", "read", cloud_id)

    try:
        machine = Machine.objects.get(cloud=cloud_id, machine_id=machine_id)
        machine_uuid = machine.id
    except me.DoesNotExist:
        machine_uuid = ""

    # SEC check permission EDIT_CUSTOM_METRICS on machine
    auth_context.check_perm('machine', 'edit_custom_metrics', machine_uuid)

    try:
        Cloud.objects.get(owner=auth_context.owner, id=cloud_id)
    except DoesNotExist:
        raise NotFoundError('Cloud id %s does not exist' % cloud_id)
    if not host:
        host = machine.dns_name
    if not host:
        host = machine.private_ips[0]
    if not machine.hasMonitoring:
        raise ForbiddenError("Machine doesn't seem to have monitoring enabled")
    if plugin_type == 'python':
        ret = mist.io.methods.deploy_python_plugin(
            auth_context.owner, cloud_id, machine_id, plugin_id,
            value_type=params.get('value_type', 'gauge'),
            read_function=params.get('read_function'),
            host=host,
        )
        metric_id = ret['metric_id']
        mist.core.methods.update_metric(
            auth_context.owner,
            metric_id=metric_id,
            name=params.get('name'),
            unit=params.get('unit'),
        )
        mist.core.methods.assoc_metric(auth_context.owner, cloud_id,
                                       machine_id, metric_id)
        return ret
    else:
        raise BadRequestError("Invalid plugin_type: '%s'" % plugin_type)


# FIXME (un)deploying a plugin isn't the same as editing a custom metric,
# it actually deploys and runs code on the server, it should have its own
# permission that should work a bit like it does with scripts
@view_config(route_name='api_v1_deploy_plugin',
             request_method='DELETE', renderer='json')
@view_config(route_name='deploy_plugin',
             request_method='DELETE', renderer='json')
def undeploy_plugin(request):
    """
    Undeploy a plugin on a machine.
    Undeploy a plugin on the specific machine.
    READ permission required on cloud.
    EDIT_CUSTOM_METRICS permission required on machine.
    ---
    cloud:
      in: path
      required: true
      type: string
    machine:
      in: path
      required: true
      type: string
    plugin:
      in: path
      required: true
      type: string
    host:
      required: true
      type: string
    plugin_type:
      default: python
      enum:
      - python
      required: true
      type: string
    """
    cloud_id = request.matchdict['cloud']
    machine_id = request.matchdict['machine']
    plugin_id = request.matchdict['plugin']
    params = params_from_request(request)
    plugin_type = params.get('plugin_type')
    host = params.get('host')
    auth_context = auth_context_from_request(request)

    # SEC check permission READ on cloud
    auth_context.check_perm("cloud", "read", cloud_id)

    try:
        machine = Machine.objects.get(cloud=cloud_id, machine_id=machine_id)
        machine_uuid = machine.id
    except me.DoesNotExist:
        machine_uuid = ""

    # SEC check permission EDIT_CUSTOM_METRICS on machine
    auth_context.check_perm("machine", "edit_custom_metrics", machine_uuid)

    if not host:
        host = machine.dns_name
    if not host:
        host = machine.private_ips[0]
    if not machine.hasMonitoring:
        raise ForbiddenError("Machine doesn't seem to have monitoring enabled")
    if plugin_type == 'python':
        ret = mist.io.methods.undeploy_python_plugin(auth_context.owner,
                                                     cloud_id, machine_id,
                                                     plugin_id, host)
        return ret
    else:
        raise BadRequestError("Invalid plugin_type: '%s'" % plugin_type)


# SEC
@view_config(route_name='api_v1_rules', request_method='POST', renderer='json')
@view_config(route_name='rules', request_method='POST', renderer='json')
def update_rule(request):
    """
    Create or update a rule.
    READ permission required on cloud.
    EDIT_RULES permission required on machine.
    ---
    operator:
      type: string
      required: true
    value:
      type: float
      required: true
    metric:
      type: string
      required: true
    action:
      type: string
    emails:
      type: string
      required: false
    command:
      type: string
      required: true
    aggregate:
      type: string
    reminder_offset:
      type: integer
    cloudId:
      type: string
    machineId:
      type: string
    id:
      description: Rule id
      type: string
    """
    params = params_from_request(request)
    operator = params.get('operator')
    value = float(params.get('value') or 0)
    action = params.get('action')
    command = params.get('command')
    emails = params.get('emails')
    aggregate = params.get('aggregate')
    reminder_offset = params.get('reminder_offset')
    cloud_id = params.get('cloudId')  # why CamelCase?
    machine_id = params.get('machineId')
    if reminder_offset is not None:
        try:
            # sanitize reminder offset (cast to int) and enforce that it's a
            # multiple of 60 so that it can be displayed as minutes in the ui
            reminder_offset = int(reminder_offset)
            if reminder_offset < 0:
                raise ValueError()
            reminder_offset -= reminder_offset % 60
        except (ValueError, TypeError):
            raise BadRequestError("Invalid value for minutes: %r" %
                                  reminder_offset)
    # cloud/machine id's are only sent when creating rule for the first time
    # rule_id is only sent when updating existing rule
    rule_id = params.get('id')
    metric = params.get('metric')
    metric = {
        'cpu': 'cpu.total.nonidle',
        'load': 'load.shortterm',
        'ram': 'memory.nonfree_percent',
        'disk-read': 'disk.total.disk_octets.read',
        'disk-write': 'disk.total.disk_octets.write',
        'network-rx': 'interface.total.if_octets.rx',
        'network-tx': 'interface.total.if_octets.tx',
    }.get(metric, metric)

    auth_context = auth_context_from_request(request)

    if rule_id:  # Existing rule
        rule = auth_context.owner.rules[rule_id]
        cloud_id, machine_id = rule.cloud, rule.machine

    # SEC check permission READ on cloud
    auth_context.check_perm("cloud", "read", cloud_id)

    try:
        machine = Machine.objects.get(cloud=cloud_id, machine_id=machine_id)
        machine_uuid = machine.id
    except me.DoesNotExist:
        machine_uuid = ""

    # SEC check permission EDIT_RULES on machine
    auth_context.check_perm("machine", "edit_rules", machine_uuid)

    if not rule_id:
        if not aggregate:
            aggregate = 'all'
        if not reminder_offset:
            reminder_offset = 0
        if not action:
            action = 'alert'
        rule_id = mist.core.methods.add_rule(auth_context.owner,
                                             cloud_id=cloud_id,
                                             machine_id=machine_id,
                                             metric_id=metric,
                                             operator=operator,
                                             emails=emails,
                                             value=value,
                                             action=action,
                                             command=command,
                                             aggregate=aggregate,
                                             reminder_offset=reminder_offset)
    else:
        mist.core.methods.update_rule(auth_context.owner,
                                      rule_id=rule_id,
                                      metric_id=metric,
                                      operator=operator,
                                      emails=emails,
                                      value=value,
                                      action=action,
                                      command=command,
                                      aggregate=aggregate,
                                      reminder_offset=reminder_offset)

    log.debug("I'm in update_rule and will save the rules dict: %s",
              auth_context.owner.rules.keys())
    ret_dict = auth_context.owner.rules[rule_id].as_dict()
    ret_dict['id'] = rule_id
    return ret_dict


# SEC
@view_config(route_name='api_v1_rule', request_method='DELETE')
@view_config(route_name='rule', request_method='DELETE')
def delete_rule(request):
    """
    Delete rule
    Deletes a rule.
    READ permission required on cloud.
    EDIT_RULES permission required on machine.
    ---
    rule:
      description: Rule id
      in: path
      required: true
      type: string
    """
    rule_id = request.matchdict['rule']
    auth_context = auth_context_from_request(request)

    if rule_id not in auth_context.owner.rules:
        raise NotFoundError('No such rule id')
    rule = auth_context.owner.rules[rule_id]

    try:
        cloud = Cloud.objects.get(id=rule.cloud, owner=auth_context.owner)
    except DoesNotExist:
        raise NotFoundError('Cloud does not exist')

    # SEC check permission READ on cloud
    auth_context.check_perm("cloud", "read", cloud.id)

    try:
        machine = Machine.objects.get(cloud=cloud, machine_id=rule.machine)
    except DoesNotExist:
        raise

    # SEC check permission EDIT_RULES on machine
    auth_context.check_perm("machine", "edit_rules", machine.id)

    mist.core.methods.delete_rule(auth_context.owner, rule_id)
    return OK


# SEC
@view_config(route_name='rule_triggered', request_method='PUT')
def rule_triggered(request):
    """
    Takes action based on a rule being triggered.
    ---
    machine_uuid: we need it to find the user
    machine_password: monitor authenticates to us using the same password the
                      machine uses to authenticate to collectd server
    notification_level: int declaring which time this is that the rule is
                being triggered
    triggered: True => Warning, False => back to normal
    since: state since this timestamp
    value: current value of condition metric

    """
    params = params_from_request(request)
    keys = ['machine_uuid', 'machine_password', 'rule_id', 'value',
            'triggered', 'since', 'notification_level']
    for key in keys:
        if key not in params:
            raise RequiredParameterMissingError(key)

    machine_uuid = params['machine_uuid']
    machine_password = params['machine_password']
    rule_id = params['rule_id']
    value = float(params['value'])
    triggered = bool(int(params['triggered']))
    timestamp = int(float(params['since']))
    notification_level = int(params['notification_level'])
    incident_id = str(params['incident_id'])
    try:
        machine = Machine.objects.get(id=machine_uuid)
    except DoesNotExist:
        raise NotFoundError('Machine with id %s does not exist' % machine_uuid)
    if not machine.hasMonitoring:
        raise BadRequestError("machine doesn't have monitoring enabled")

    # Making sure we get triggered by mist.alert. If we don't auth
    # we'll have malicious users triggering arbitrary rules :S
    # SEC FIXME: do proper auth, don't just compare the plaintext password :S
    if machine_password != machine.collectd_password:
        raise UnauthorizedError()

    try:
        owner = machine.cloud.owner
    except AttributeError:
        # dbref error: user no longer exists
        raise UserNotFoundError()

    mist.core.methods.rule_triggered(
        owner, machine.cloud.id, machine.machine_id, rule_id,
        value, triggered, timestamp, notification_level,
        incident_id=incident_id,
    )
    return OK


# SEC
@view_config(route_name='su', request_method='GET')
def su(request):
    """
    Impersonate another user.

    This allows an admin to take the identity of any other user. It is meant to
    be used strictly for debugging. You can return to your regular user simply
    by logging out. This won't affect the last login time of the actual user.
    An email should be immediately sent out to the team, notifying of the 'su'
    action for security reasons.

    """
    # SEC raise exception if user not admin
    user = user_from_request(request, admin=True)

    session = request.environ['session']
    if isinstance(session, ApiToken):
        raise ForbiddenError('Cannot do su when authenticated with api token')
    real_email = user.email
    params = params_from_request(request)
    email = params.get('email')
    if not email:
        raise RequiredParameterMissingError('email')
    try:
        user = User.objects.get(email=email)
    except (UserNotFoundError, DoesNotExist):
        raise UserUnauthorizedError()
    reissue_cookie_session(request, real_email, su=user.id)

    # alert admins
    subject = "Some admin used su"
    body = "Admin: %s\nUser: %s\nServer: %s" % (real_email, user.email,
                                                config.CORE_URI)
    send_email(subject, body, config.NOTIFICATION_EMAIL['ops'])
    return HTTPFound('/')


# SEC
@view_config(route_name='api_v1_image', request_method='POST', renderer='json')
@view_config(route_name='image', request_method='POST', renderer='json')
def star_image(request):
    """
    Star or unstar an image
    Toggle image star (star/unstar)
    Check Permissions take place in io.views.star_image
    EDIT permission required on cloud.
    ---
    cloud:
      in: path
      required: true
      type: string
    image:
      description: Id of image to be used with the creation
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    cloud_id = request.matchdict['cloud']
    # FIXME: no check that cloud & image actually belong to the user
    response = mist.io.views.star_image(request)
    return response


# SEC
@view_config(route_name='api_v1_machines', request_method='GET', renderer='json')
#@view_config(route_name='machines', request_method='GET', renderer='json')
def list_machines(request):
    """
    List machines on cloud
    Gets machines and their metadata from a cloud
    Check Permissions take place in filter_list_machines
    READ permission required on cloud.
    READ permission required on machine.
    ---
    cloud:
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    cloud_id = request.matchdict['cloud']

    # SEC get filtered resources based on auth_context
    machines = mist.core.methods.filter_list_machines(auth_context, cloud_id)

    try:
        cloud = Cloud.objects.get(owner=auth_context.owner, id=cloud_id)
    except Cloud.DoesNotExist:
        raise NotFoundError('Cloud does not exist')

    if cloud.machine_count != len(machines):
        try:
            from mist.io.tasks import update_machine_count
            update_machine_count.delay(
                auth_context.owner.id, cloud_id, len(machines))
        except Exception as e:
            log.error('Cannot update machine count for user %s: %r' %
                      (auth_context.owner.id, e))

    return machines


# SEC TODO add required permissions in docstring
@view_config(route_name='api_v1_machines', request_method='POST', renderer='json')
#@view_config(route_name='machines', request_method='POST', renderer='json')
def create_machine(request):
    """
    Creates a machine on the specified cloud
    If async is true, a jobId will be returned.
    Check Permissions take place in io.views.create_machine
    READ permission required on cloud.
    CREATE_RESOURCES permission required on cloud.
    RUN permission required on script.
    READ permission required on key.
    ---
    cloud:
      in: path
      required: true
      type: string
    azure_port_bindings:
      type: string
    cloud_id:
      description: The Cloud ID
      required: true
      type: string
    disk:
      description: Needed only by Linode cloud
      type: string
    docker_command:
      type: string
    docker_env:
      items:
        type: string
      type: array
    docker_exposed_ports:
      type: object
    docker_port_bindings:
      type: object
    hostname:
      type: string
    image_extra:
      description: Needed only by Linode cloud
      type: string
    image_id:
      description: Id of image to be used with the creation
      required: true
      type: string
    image_name:
      type: string
    ips:
      type: string
    job_id:
      type: string
    key_id:
      description: Associate machine with this key_id
      required: true
      type: string
    location_id:
      description: Id of the cloud's location to create the machine
      required: true
      type: string
    location_name:
      type: string
    machine_name:
      required: true
      type: string
    monitoring:
      type: string
    networks:
      items:
        type: string
      type: array
    plugins:
      items:
        type: string
      type: array
    post_script_id:
      type: string
    post_script_params:
      type: string
    script:
      type: string
    script_id:
      type: string
    script_params:
      type: string
    size_id:
      description: Id of the size of the machine
      required: true
      type: string
    size_name:
      type: string
    ssh_port:
      type: integer
    """
    return mist.io.views.create_machine(request)


@view_config(route_name='api_v1_machine_rdp', request_method='GET',
             renderer='json')
@view_config(route_name='machine_rdp', request_method='GET', renderer='json')
def machine_rdp(request):
    """
    Rdp file for windows machines
    Generate and return an rdp file for windows machines
    ---
    cloud:
      in: path
      required: true
      type: string
    machine:
      in: path
      required: true
      type: string
    rdp_port:
      default: 3389
      in: query
      required: true
      type: integer
    host:
      in: query
      required: true
      type: string
    """
    return mist.io.views.machine_rdp(request)


# SEC
@view_config(route_name='api_v1_scripts', request_method='GET',
             renderer='json')
#@view_config(route_name='scripts', request_method='GET', renderer='json')
def list_scripts(request):
    """
    List user scripts
    READ permission required on each script.
    ---
    """
    auth_context = auth_context_from_request(request)
    scripts_list = mist.core.methods.filter_list_scripts(auth_context)
    return [script for script in scripts_list if not script.get('deleted')]


# SEC
@view_config(route_name='api_v1_scripts', request_method='POST',
             renderer='json')
#@view_config(route_name='scripts', request_method='POST', renderer='json')
def add_script(request):
    """
    Add script to user scripts
    ADD permission required on SCRIPT
    ---
    name:
      type: string
      required: true
    script:
      type: string
      required: true
    location_type:
      type: string
      required: true
    entrypoint:
      type: string
    exec_type:
      type: string
      required: true
    description:
      type: string
    """
    params = params_from_request(request)

    # SEC
    auth_context = auth_context_from_request(request)
    script_tags = auth_context.check_perm("script", "add", None)

    kwargs = {}
    for key in ('name', 'script', 'location_type', 'entrypoint', 'exec_type',
                'description'):
        kwargs[key] = params.get(key)

    add_script_validate(auth_context.owner, **kwargs)
    script_id = mist.core.methods.add_script(auth_context.owner, **kwargs)
    if script_tags:
        mist.core.methods.set_script_tags(
            auth_context.owner, script_tags, script_id)

    script = Script.objects.get(owner=auth_context.owner, id=script_id)

    return script.as_dict()


# SEC
@view_config(route_name='api_v1_script', request_method='GET', renderer='json')
#@view_config(route_name='script', request_method='GET', renderer='json')
def show_script(request):
    """
    Show script details and job history.
    READ permission required on script.
    ---
    script_id:
      type: string
      required: true
      in: path
    """
    script_id = request.matchdict['script_id']
    auth_context = auth_context_from_request(request)

    if not script_id:
        raise RequiredParameterMissingError('No script id provided')

    try:
        script = Script.objects.get(owner=auth_context.owner, id=script_id)
    except DoesNotExist:
        raise NotFoundError('Script id not found')

    # SEC require READ permission on SCRIPT
    auth_context.check_perm('script', 'read', script_id)

    ret_dict = script.as_dict()
    jobs = mist.core.helpers.get_stories(
        'job', auth_context.owner.email, script_id=script_id
    )
    ret_dict['jobs'] = [job['job_id'] for job in jobs]
    return ret_dict


# SEC
@view_config(route_name='api_v1_script', request_method='DELETE', renderer='json')
#@view_config(route_name='script', request_method='DELETE', renderer='json')
def delete_script(request):
    """
    Delete script
    REMOVE permission required on script.
    ---
    script_id:
      in: path
      required: true
      type: string
    """
    script_id = request.matchdict['script_id']
    auth_context = auth_context_from_request(request)

    if not script_id:
        raise RequiredParameterMissingError('No script id provided')

    try:
        script = Script.objects.get(Q(owner=auth_context.owner)
                                    & (Q(id=script_id) | Q(name=script_id)))
    except DoesNotExist:
        raise NotFoundError('Script id not found')

    # SEC require REMOVE permission on script
    auth_context.check_perm('script', 'remove', script_id)

    mist.core.methods.delete_script(auth_context.owner, script_id)
    return OK


# SEC
@view_config(route_name='api_v1_scripts',
             request_method='DELETE', renderer='json')
#@view_config(route_name='scripts', request_method='DELETE', renderer='json')
def delete_scripts(request):
    """
    Delete multiple scripts.
    Provide a list of script ids to be deleted. The method will try to delete
    all of them and then return a json that describes for each script id
    whether or not it was deleted or the not_found if the script id could not
    be located. If no script id was found then a 404(Not Found) response will
    be returned.
    REMOVE permission required on each script.
    ---
    script_ids:
      required: true
      type: array
      items:
        type: string
        name: script_id
    """
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)
    script_ids = params.get('script_ids', [])
    if type(script_ids) != list or len(script_ids) == 0:
        raise RequiredParameterMissingError('No script ids provided')

    # remove duplicate ids if there are any
    script_ids = sorted(script_ids)
    i = 1
    while i < len(script_ids):
        if script_ids[i] == script_ids[i - 1]:
            script_ids = script_ids[:i] + script_ids[i + 1:]
        else:
            i += 1

    report = {}
    for script_id in script_ids:
        try:
            Script.objects.get(owner=auth_context.owner, id=script_id)
        except DoesNotExist:
            report[script_id] = 'not_found'
            continue
        # SEC require REMOVE permission on script
        try:
            auth_context.check_perm('script', 'remove', script_id)
        except PolicyUnauthorizedError:
            report[script_id] = 'unauthorized'
        else:
            mist.core.methods.delete_script(auth_context.owner, script_id)
            report[script_id] = 'deleted'
        # /SEC

    # if no script id was valid raise exception
    if len(filter(lambda script_id: report[script_id] == 'not_found',
                  report)) == len(script_ids):
        raise NotFoundError('No valid script id provided')
    # if user was not authorized for any script raise exception
    if len(filter(lambda script_id: report[script_id] == 'unauthorized',
                  report)) == len(script_ids):
        raise UnauthorizedError("You don't have authorization for any of these"
                                " scripts")
    return report


# SEC
@view_config(route_name='api_v1_script', request_method='PUT', renderer='json')
#@view_config(route_name='script', request_method='PUT', renderer='json')
def edit_script(request):
    """
    Edit script (rename only as for now)
    EDIT permission required on script.
    ---
    script_id:
      in: path
      required: true
      type: string
    new_name:
      type: string
      required: true
    new_description:
      type: string
    """
    script_id = request.matchdict['script_id']
    params = params_from_request(request)
    new_name = params.get('new_name')
    new_description = params.get('new_description')

    edit_script_validate(script_id, new_name)

    auth_context = auth_context_from_request(request)
    # SEC require EDIT permission on script
    auth_context.check_perm('script', 'edit', script_id)

    mist.core.methods.edit_script(auth_context.owner, script_id, new_name,
                                  new_description)
    ret = {'new_name': new_name}
    if isinstance(new_description, basestring):
        ret['new_description'] = new_description
    return ret


# SEC
@view_config(route_name='api_v1_script', request_method='POST', renderer='json')
#@view_config(route_name='script', request_method='POST', renderer='json')
def run_script(request):
    """
    Start a script job to run the script.
    READ permission required on cloud.
    RUN_SCRIPT permission required on machine.
    RUN permission required on script.
    ---
    script_id:
      in: path
      required: true
      type: string
    cloud_id:
      required: true
      type: string
    machine_id:
      required: true
      type: string
    params:
      type: string
    su:
      type: boolean
    """
    script_id = request.matchdict['script_id']
    params = params_from_request(request)
    cloud_id = params['cloud_id']
    machine_id = params['machine_id']
    su = params.get("su", False)
    script_params = params.get('params', '')
    su = params.get("su")
    env = params.get("env")
    if isinstance(env, dict):
        env = json.dumps(env)
    for key in ('cloud_id', 'machine_id'):
        if key not in params:
            raise RequiredParameterMissingError(key)
    auth_context = auth_context_from_request(request)
    auth_context.check_perm("cloud", "read", cloud_id)
    try:
        machine = Machine.objects.get(cloud=cloud_id, machine_id=machine_id)
        machine_uuid = machine.id
    except me.DoesNotExist:
        machine_uuid = ""

    # SEC require permission RUN_SCRIPT on machine
    auth_context.check_perm("machine", "run_script", machine_uuid)
    # SEC require permission RUN on script
    auth_context.check_perm('script', 'run', script_id)

    job_id = mist.core.methods.run_script(
        auth_context.owner, script_id, cloud_id,
        machine_id, params=script_params, env=env, su=su
    )
    return {'job_id': job_id}


# SEC TODO add permission checks
@view_config(route_name='api_v1_cronjobs', request_method='POST',
             renderer='json')
#@view_config(route_name='cronjobs', request_method='POST', renderer='json')
def add_cronjob_entry(request):
    """
    Add an entry to user cronjobs
    ---
    script_id:
      type: string
    action:
      type: string
    machines_per_cloud
      required: true
      type: array
      description: list of lists with first arg cloud_id, second arg machine_id
    name:
      required:true
      type:string
      description: cronjob name
    enabled:
      type: boolean
      description: cronjob is ready to run
    run_immediately:
      type: boolean
      description: run immediately only  the first time
    expires:
      type: string
      description: expiration date
    description:
      type: string
      description: describe cronjob
    cronjob_type:
      type: string
      description: three different types, interval, crontab, one_off
    cronjob_entry:
      type: object
      description: period of time
    params:
      type: string
    """

    auth_context = auth_context_from_request(request)

    if not auth_context.is_owner():
        raise CronjobForbidden()
    params = params_from_request(request)
    ptask = mist.core.methods.add_cronjob_entry(auth_context.owner, params)
    return ptask


# SEC TODO add permission checks
@view_config(route_name='api_v1_cronjobs', request_method='GET',
             renderer='json')
#@view_config(route_name='cronjobs', request_method='GET', renderer='json')
def list_cronjobs_entries(request):
    """
    List user cronjobs entries, order by _id
    ---
    """

    auth_context = auth_context_from_request(request)
    if not auth_context.is_owner():
        raise CronjobForbidden()

    users_ptasks_sorted = UserPeriodicTask.objects(owner=auth_context.owner).\
        order_by('-_id')
    return [ptask for ptask in users_ptasks_sorted]


# SEC TODO add permission checks
@view_config(route_name='api_v1_cronjob', request_method='GET', renderer='json')
#@view_config(route_name='cronjob', request_method='GET', renderer='json')
def show_cronjob_entry(request):
    """
    Show a cronjob details of a user
    ---
    cronjob_id:
      type: string
    """

    auth_context = auth_context_from_request(request)

    if not auth_context.is_owner():
        raise CronjobForbidden()

    cronjob_id = request.matchdict['cronjob_id']
    try:
        return UserPeriodicTask.objects.get(id=cronjob_id,
                                            owner=auth_context.owner)
    except UserPeriodicTask.DoesNotExist:
        raise PeriodicTaskNotFound


@view_config(route_name='api_v1_cronjob', request_method='DELETE',
             renderer='json')
#@view_config(route_name='cronjob', request_method='DELETE', renderer='json')
def delete_cronjob(request):
    """Delete a cronjob entry of a user
    ---
    user:
      required: true
      type: string
    cronjob_id:
      type: string
    """

    auth_context = auth_context_from_request(request)

    if not auth_context.is_owner():
        raise CronjobForbidden()

    cronjob_id = request.matchdict['cronjob_id']

    # Check if entry exists
    try:
        ptask = UserPeriodicTask.objects.get(id=cronjob_id)
        if ptask.owner != auth_context.owner:
            raise PeriodicTaskAuthorizationFailure
        ptask.delete()
    except UserPeriodicTask.DoesNotExist:
        raise PeriodicTaskNotFound
    return OK


# SEC FIXME add permission checks
@view_config(route_name='api_v1_cronjob', request_method='PUT', renderer='json')
#@view_config(route_name='cronjob', request_method='PUT', renderer='json')
def edit_cronjob_entry(request):
    """Edit a cronjob entry
    ---
    script_id:
      type: string
    action:
      type: string
    machines_per_cloud
      required: true
      type: array
      description: list of lists with first arg cloud_id, second arg machine_id
    name:
      required:true
      type:string
      description: cronjob name
    enabled:
      type: boolean
      description: cronjob is ready to run
    run_immediately:
      type: boolean
      description: run immediately only  the first time
    expires:
      type: string
      description: expiration date
    description:
      type: string
      description: describe cronjob
    cronjob_type:
      type: string
      description: three different types, interval, crontab, one_off
    cronjob_entry:
      type: object
      description: period of time
    cronjob_id:
      type: string
    params:
      type: string
    """

    auth_context = auth_context_from_request(request)

    if not auth_context.is_owner():
        raise CronjobForbidden()

    params = params_from_request(request)
    cronjob_id = request.matchdict['cronjob_id']
    ptask = mist.core.methods.edit_cronjob_entry(auth_context.owner,
                                                 cronjob_id, params)
    return ptask


# SEC FIXME add permission checks
# TODO make this work for orgs
@view_config(route_name='api_v1_job', request_method='GET', renderer='json')
#@view_config(route_name='job', request_method='GET', renderer='json')
def show_job(request):
    """
    Show job status
    ---
    job_id:
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    job_id = request.matchdict['job_id']
    job = mist.core.helpers.get_story(job_id)
    if job['owner_id'] != auth_context.owner.id:
        return NotFoundError(job_id)
    return job


@view_config(route_name='api_v1_job', request_method='DELETE', renderer='json')
def end_job(request):
    """
    End running job
    ---
    job_id:
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)

    job_id = request.matchdict['job_id']
    job = mist.core.helpers.get_story(job_id)

    # SEC
    if job['owner_id'] != auth_context.owner.id:
        return NotFoundError(job_id)

    try:
        stack_id = job['logs'][0]['stack_id']
        workflow = job['logs'][0].get('workflow', 'install')
        from mist.core.orchestration.models import Stack
        stack = Stack.objects.get(id=stack_id)
        # SEC
        if stack.owner.id != auth_context.owner.id:
            return ForbiddenError()
        from mist.core.orchestration.methods import finish_workflow
        finish_workflow(stack, job_id, workflow, params.get('exit_code'),
                        params.get('cmdout'), params.get('error'),
                        params.get('node_instances'), params.get('outputs'))
    except Exception as e:
        log.error('failed to finish_workflow %s' % str(e))

    # TODO: what if it's not a workflow job ?

    return {}


@view_config(route_name='story', request_method='DELETE', renderer='json')
def close_story(request):
    """Close story"""
    user = user_from_request(request)
    if user.role != 'Admin':
        raise UserUnauthorizedError()
    story_id = request.matchdict['story_id']
    mist.core.helpers.close_story(story_id)
    return OK


# SEC FIXME add permission checks
@view_config(route_name='api_v1_logs', request_method='GET', renderer='json')
#@view_config(route_name='logs', request_method='GET', renderer='json')
def get_logs(request):
    """
    Get latest logs
    ---
    event_type:
      type: string
      description: jobs, requests, incidents, sessions, shell, errors
    ---

    """
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)
    kwargs = {}
    event_type = params.get('event_type')
    if event_type:
        if event_type not in ('request', 'incident'):
            raise BadRequestError("Invalid event type: %s" % event_type)
        kwargs['event_type'] = event_type
    for key in ('error', 'newest'):
        if key in params:
            val = params[key]
            if val in ('false', 'False', '0'):
                val = False
            else:
                val = True
            kwargs[key] = val
    for key in ('start', 'stop', 'limit'):
        if key in params:
            try:
                kwargs[key] = int(params[key])
            except:
                raise BadRequestError("Invalid value for '%s': %s" %
                                      (key, params[key]))
    if not 0 < kwargs.get('limit', 0) <= 100:
        kwargs['limit'] = 100
    if auth_context.user.role == 'Admin':
        if 'owner_id' in params:
            kwargs['owner_id'] = params['owner_id']
    else:
        kwargs['owner_id'] = auth_context.owner.id

    return list(filter_list_logs(auth_context, **kwargs))


# SEC FIXME implement proper perms
# @view_config(route_name='api_v1_logs', request_method='POST', renderer='json')
# def post_logs(request):
#     """
#     Post logs
#     ---
#     entries:
#       type: array
#       description: log entries to be added
#     ---
#
#     """
#     auth_context = auth_context_from_request(request)
#     params = params_from_request(request)
#     if not auth_context.is_owner():
#         raise ForbiddenError()
#
#     entries = params.get('entries', [])
#
#     for entry in entries:
#         if entry.get('owner_id') != auth_context.owner.id:
#             raise ForbiddenError()
#         log_event(**entry)
#
#     return OK


@view_config(route_name='ibm_subscr', request_method='GET')
def get_ibm_subscr(request):
    """
    Handles subscription API of IBM marketplace
    ---
    """
    params = params_from_request(request)
    try:
        url = params['url']
    except KeyError:
        log.error("No url passed to ibm_subscr method")
        raise BadRequestError("No url value given")

    ibm_subscription_api = SubscriptionManager(url,
                                               original_request=request,
                                               get_file=True)

    return Response(body=ibm_subscription_api.xml_response,
                    content_type='text/xml',
                    status=200,
                    charset='utf-8')


@view_config(route_name='open_id_login', request_method='GET', renderer='json')
def open_id_login(request):
    try:
        user_from_request(request)
        raise RedirectError('/')
    except UserUnauthorizedError:
        pass
    params = params_from_request(request)
    open_id_url = params.get('openIdUrl', '')
    if open_id_url:
        try:
            session = session_from_request(request)
            user = user_from_field('open_id_url', open_id_url)

            if session.get_user() \
                    and user.get_id() != session.get_user().get_id():
                log.error("Logged in user %s is different than the user with "
                          "open id url %s(%s). Aborting!"
                          % (session.get_user().email, user.open_id_url,
                             user.email))
                raise BadRequestError('You are logged in with email %s but '
                                      'the open id belongs to another account.'
                                      'Please logout and retry!'
                                      % session.get_user().email)

            if session.get_user():
                log.warning('User %s is already logged in:)' % user.email)
                raise RedirectError('/')

        except UserNotFoundError:
            raise BadRequestError('Can not find user with open id url %s'
                                  % open_id_url)

        open_id_handler = OpenIdAuthentication(
            user=user,
            trust_root='%s/open_id_login' % config.CORE_URI,
            host_url=config.CORE_URI,
            context_path='/open_id_login/success',
            session=session,
            immediate=False
        )
        try:
            post_response_for_redirection = \
                open_id_handler.normalize_and_discover()
            if post_response_for_redirection is None:
                raise InternalServerError('Open id provider did not respond')
            # if execution reaches this point then the provider wants a POST
            # redirect which has been returned successfully from the
            # OpenIDAuthentication class
            return post_response_for_redirection
        except DiscoveryFailure:
            raise InternalServerError('Could not discover open id '
                                      'identity server')
    else:
        raise ValueError("No open id url value given")


@view_config(route_name='open_id_login_success', request_method='GET',
             renderer='json')
def open_id_login_success(request):
    try:
        user_from_request(request)
        raise RedirectError('/')
    except UserUnauthorizedError:
        pass
    params = params_from_request(request)
    session = session_from_request(request)
    account_identifier = params.get('accountIdentifier')

    if not account_identifier:
        raise RequiredParameterMissingError("No account identifier value passed\
                                            in parameters")

    log.info('Account identifier of redirect from open id provider is %s' %
             account_identifier)

    try:
        user = user_from_field('_id', ObjectId(account_identifier))
    except UserNotFoundError:
        raise BadRequestError("User could not be found with that account \
                              identifier")
    else:
        if user.open_id_url is None:
            raise UnknownOpenIdError
    open_id_handler = OpenIdAuthentication(
        user=user,
        trust_root='%s/open_id_login' % config.CORE_URI,
        host_url=config.CORE_URI,
        context_path='/open_id_login/success',
        session=session,
        immediate=False
    )
    open_id_handler.process_redirect(user, request)
    return OK


@view_config(route_name='social.auth.login', request_method='GET')
def psa_login(request):
    """
    Initiate SSO authentication procedure
    ---
    """
    sso_params_to_save = ['invitoken']
    try:
        # if user is already authenticated get out
        user_from_request(request)
        raise RedirectError('/')
    except UserUnauthorizedError:
        pass
    # load backend clas that will handle the authentication process
    initiate_social_auth_request(request, route_name='social.auth.complete')
    # if there are any parameters that should be sent back when when redirection
    # happens add them to the redirect_uri
    request_params = params_from_request(request)
    for param in sso_params_to_save:
        if param in request_params:
            request.backend.strategy.session_set(param, request_params[param])
    # start authentication
    return do_auth(backend=request.backend, redirect_name=None)


@view_config(route_name='social.auth.complete', request_method=('GET', 'POST'))
def psa_complete(request):
    """
    Complete SSO authentication procedure
    ---
    """
    try:
        # if user is already authenticated get out
        user_from_request(request)
        raise RedirectError('/')
    except UserUnauthorizedError:
        pass

    google_redir_path = request.route_path('social.auth.complete',
                                           backend=GoogleOAuth2.name)
    if request['REQUEST_URI'].startswith(google_redir_path + '&'):
        # The request redirect comes from Google and it's wrong. Correct it
        # and do a redirect to fix it
        _, _, query = request['REQUEST_URI'].partition('&')
        raise RedirectError(google_redir_path + '?' + query)

    initiate_social_auth_request(request, route_name='social.auth.complete')
    do_login = monadic_login_user(request)

    redirect_name = None

    if request.backend.strategy.session_get('invitoken', ''):
        invitoken = request.backend.strategy.session_get('invitoken', '')
        uri = request.route_url('confirm_invitation',
                                _query=[('invitoken', invitoken)])
        request.backend.strategy.session_set('invitation', uri)
        redirect_name = 'invitation'

    try:
        do_complete(backend=request.backend, login=do_login, user=None,
                    redirect_name=redirect_name, request=request)
    except (AuthException, AuthForbidden, AuthCanceled, AuthFailed,
            AuthAlreadyAssociated, ValueError) as e:
        log.error("There has been an exception while authenticating %s, %s, "
                  "%s", e, e.message, e.args)

    raise RedirectError('/')


@view_config(route_name='api_v1_tokens', request_method='GET', renderer='json')
@view_config(route_name='tokens', request_method='GET', renderer='json')
def list_tokens(request):
    """
    List user's api tokens
    ---
    """
    # FIXME: should call an optimized methods.list_tokens
    user = user_from_request(request)
    api_tokens = ApiToken.objects(user_id=user.id, revoked=False)
    tokens_list = []
    for token in api_tokens:
        if token.is_valid():
            token_view = token.get_public_view()
            if token_view['last_accessed_at'] == 'None':
                token_view['last_accessed_at'] = 'Never'
            tokens_list.append(token_view)
    return tokens_list


@view_config(route_name='api_v1_tokens', request_method='POST', renderer='json')
@view_config(route_name='tokens', request_method='POST', renderer='json')
@view_config(route_name="check_auth", request_method='POST', renderer='json')
def create_token(request):
    """
    Create a new api token
    Used so that a user can send his credentials and produce a new api token.
    They api token itself will be returned in a json document along with it's
    id and it's name.
    If user has used su then he should provide his own credentials however the
    api token will authenticate the user that he is impersonating.
    User can also send as parameters the name and the ttl.
    If name is not sent then a random one with the format api_token_xyz where
    xyz is a number will be produced.
    If the user provides a name then there must be no other token for that user
    with the same name.
    If the user has a cookie or sends an api token in the request headers then
    the username and password must belong to him.
    Used by io to authenticate to core (when running separately. Io sends
    user's email and password. We return an access token that will be used to
    authenticate any further communications.
    An anti-CSRF token is not needed to access this api call.
    If user is coming from oauth then he will be able to create a new token
    without a password provided he is authenticated somehow.
    If you are using the /auth route please switch to /api_v1_tokens route. The
    /auth route is deprecated and will be removed completely in the future.
    ---
    email:
      description: User's email
      required: true
      type: string
    password:
      description: User's password
      required: true
      type: string
    name:
      description: Api token name
      type: string
    ttl:
      description: Time to live for the token
      type: integer
    org_id:
      description: Org id if this token is to be used in organizational context
      type: string
    """

    # requesting user is the user that POSTed the function and he is the one
    # that must provide his credentials. If the user has used
    # su then requesting_user is the effective user.
    session = request.environ['session']
    requesting_user = session.get_user(effective=True)

    params = params_from_request(request)
    email = params.get('email', '').lower()
    password = params.get('password', '')
    api_token_name = params.get('name', '')
    org_id = params.get('org_id', '')
    ttl = params.get('ttl', 60 * 60)
    if not email:
        raise RequiredParameterMissingError("No email provided")
    if (isinstance(ttl, str) or isinstance(ttl, unicode)) and not ttl.isdigit():
        raise BadRequestError('Ttl must be a number greater than 0')
    if int(ttl) < 0:
        raise BadRequestError('Ttl must be greater or equal to zero')

    # concerned user is the user by whom the api token will be used.
    if requesting_user is not None:
        concerned_user = session.get_user(effective=False)
    else:
        try:
            requesting_user = concerned_user = User.objects.get(email=email)
        except DoesNotExist:
            raise UserUnauthorizedError(email)

    if requesting_user.status != 'confirmed' \
            or concerned_user.status != 'confirmed':
        raise UserUnauthorizedError()

    if requesting_user.password is None or requesting_user.password == '':
        if password:
            raise BadRequestError('Wrong password')
        else:
            raise BadRequestError('Please use the GUI to set a password and '
                                  'then retry')
    else:
        if not password:
            raise BadRequestError('No password provided')
        if not requesting_user.check_password(password):
            raise BadRequestError('Wrong password')

    org = None
    if org_id:
        try:
            org = Organization.objects.get(Q(id=org_id) | Q(name=org_id))
        except DoesNotExist:
            raise BadRequestError("Invalid org id '%s'" % org_id)
        if concerned_user not in org.members:
            raise ForbiddenError()

    # first check if the api token name is unique if it has been provided
    # otherwise produce a new one.
    if api_token_name:
        token_with_name_not_exists(concerned_user, api_token_name)
        session.name = api_token_name
    else:
        api_token_name = get_random_name_for_token(concerned_user)
    api_tokens = ApiToken.objects(user_id=concerned_user.id, revoked=False)
    tokens_list = []
    for token in api_tokens:
        if token.is_valid():
            token_view = token.get_public_view()
            if token_view['last_accessed_at'] == 'None':
                token_view['last_accessed_at'] = 'Never'
            tokens_list.append(token_view)

    # FIXME: should call an optimized methods.list_tokens(active=True)
    if len(tokens_list) < config.ACTIVE_APITOKEN_NUM:
        new_api_token = ApiToken()
        new_api_token.name = api_token_name
        new_api_token.org = org
        new_api_token.ttl = ttl
        new_api_token.set_user(concerned_user)
        new_api_token.ip_address = ip_from_request(request)
        new_api_token.user_agent = request.user_agent
        new_api_token.save()
    else:
        raise BadRequestError("MAX number of %s active tokens reached"
                              % config.ACTIVE_APITOKEN_NUM)

    token_view = new_api_token.get_public_view()
    token_view['last_accessed_at'] = 'Never'
    token_view['token'] = new_api_token.token

    return token_view


@view_config(route_name='ping', request_method=('GET', 'POST'), renderer='json')
@view_config(route_name='api_v1_ping', request_method=('GET', 'POST'), renderer='json')
def ping(request):
    """
    Check that an api token is correct.
    ---
    """
    user = user_from_request(request)
    if isinstance(session_from_request(request), SessionToken):
        raise BadRequestError('This call is for users with api tokens')
    return {'hello': user.email}


@view_config(route_name='api_v1_sessions', request_method='GET', renderer='json')
@view_config(route_name='sessions', request_method='GET', renderer='json')
def list_sessions(request):
    """
    List user's active sessions
    ---
    """
    user = user_from_request(request)
    session = request.environ['session']
    session_tokens = SessionToken.objects(user_id=user.id, revoked=False)
    sessions_list = []
    for token in session_tokens:
        if token.is_valid():
            public_view = token.get_public_view()
            if isinstance(session, SessionToken) and session.id == token.id:
                public_view['active'] = True
            sessions_list.append(public_view)
    return sessions_list


# SEC FIXME add permission checks
@view_config(route_name='api_v1_tokens', request_method='DELETE')
@view_config(route_name='tokens', request_method='DELETE')
def revoke_token(request):
    """
    Revoke api token
    ---
    id:
      description: Api token ID
    """
    return revoke_session(request)


# SEC do we need permission checks here ?
@view_config(route_name='api_v1_sessions', request_method='DELETE')
@view_config(route_name='sessions', request_method='DELETE')
def revoke_session(request):
    """
    Revoke an active session
    ---
    id:
      description: Session ID
    """

    user = user_from_request(request)
    params = params_from_request(request)
    auth_token_id = params.get("id")

    if not auth_token_id:
        raise RequiredParameterMissingError("No token id parameter provided")

    try:
        auth_token = AuthToken.objects.get(user_id=user.get_id(),
                                           id=auth_token_id)
        if auth_token and auth_token.is_valid():
            auth_token.invalidate()
            auth_token.save()

    except DoesNotExist:
        pass

    return OK


# SEC
@view_config(route_name='api_v1_tags', request_method='POST', renderer='json')
def tag_resources(request):
    """
    Batch operation for adding/removing tags from a list of resources
    This api call provides the ability to modify the tags of a large number
    of resources. For each resource a list of dicts is passed with a key, a
    value and optionally an op field. The op field should be either '+' or '-'
    and defines whether or not the tag should be added or removed from the
    resource. If no op value is defined in the dict then '+' is assumed.
    ---
    tags:
      required: true
      type: list
    resource:
      required: true
      type: dict
    """
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)

    tags = {}
    for resource in params:
        # list of dicts of key-value pairs
        resource_tags = resource.get('tags', '')
        # dict of resource info
        resource_data = resource.get('resource', '')

        if not resource_data:
            raise RequiredParameterMissingError("resources")
        if not resource_tags:
            raise RequiredParameterMissingError("tags")
        if not resource_data.get('type') or not resource_data.get('item_id'):
            raise BadRequestError('No type or rid provided for some of the '
                                  'resources')

        # ui send this var only for machine. image, network, location
        cloud_id = resource_data.get('cloud_id')

        if cloud_id:
            auth_context.check_perm('cloud', 'read', cloud_id)
        elif resource_data['type'] in ['machine', 'image', 'network', 'location']:
            raise RequiredParameterMissingError("cloud_id")
        else:
            del resource_data['cloud_id']

        query = {}
        rtype = resource_data['type']
        rid = resource_data['item_id']
        if rtype == 'machine':
            query['machine_id'] = rid
        else:
            query['id'] = rid

        if rtype == 'keypair':
            rtype = 'key'

        if cloud_id:
            query['cloud'] = cloud_id

        try:
            resource_obj = get_resource_model(rtype).objects.get(**query)
        except DoesNotExist:
            # if the resource can not be found just go on and process the next
            continue

        # SEC require EDIT_TAGS permission on resource
        auth_context.check_perm(rtype, 'edit_tags', resource_obj.id)

        # resource_type
        if not mist.core.methods.modify_security_tags(auth_context, tags,
                                                      resource_obj):
            auth_context._raise(rtype, 'edit_security_tags')

        # normalized_resources.append(resource_data)
        query['rtype'] = rtype

        # split the tags into two lists: those that will be added and those
        # that will be removed
        tags_to_add = filter(lambda tag: tag.get('op', '+') == '+', resource_tags)
        # also extract the keys from all the tags to be deleted
        tags_to_remove = map(lambda tag: tag['key'],
                             filter(lambda tag: tag.get('op', '+') == '-',
                                    resource_tags))

        if tags_to_add:
            add_tags_to_resource(auth_context.owner, resource_obj, tags_to_add)
        if tags_to_remove:
            remove_tags_from_resource(auth_context.owner, resource_obj,
                                      tags_to_remove)

    return OK


# SEC
@view_config(route_name='cloud_tags', request_method='GET', renderer='json')
def get_cloud_tags(request):
    """
    List tags of a cloud
    READ permission required on CLOUD
    ---
    cloud_id:
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    cloud_id = request.matchdict["cloud_id"]

    # SEC require READ permission on cloud
    auth_context.check_perm("cloud", "read", cloud_id)

    return resolve_id_and_get_tags(auth_context.owner, 'cloud', cloud_id)


# SEC
@view_config(route_name='script_tags', request_method='GET', renderer='json')
def get_script_tags(request):
    """
    List tags of a script
    READ permission required on SCRIPT
    ---
    script_id:
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    script_id = request.matchdict["script_id"]

    # SEC require READ permission on script
    auth_context.check_perm("script", "read", script_id)

    return resolve_id_and_get_tags(auth_context.owner, 'script', script_id)


# SEC
@view_config(route_name='template_tags', request_method='GET', renderer='json')
def get_template_tags(request):
    """
    List tags of a template
    READ permission required on TEMPLATE
    ---
    template_id:
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    template_id = request.matchdict["template_id"]

    # SEC require READ permission on template
    auth_context.check_perm('template', 'read', template_id)

    return resolve_id_and_get_tags(auth_context.owner, 'template', template_id)


# SEC
@view_config(route_name='stack_tags', request_method='GET', renderer='json')
def get_stack_tags(request):
    """
    List tags of a stack
    READ permission required on STACK
    ---
    stack_id:
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    stack_id = request.matchdict["stack_id"]

    # SEC require READ permission on stack
    auth_context.check_perm('stack', 'read', stack_id)

    return resolve_id_and_get_tags(auth_context.owner, 'stack', stack_id)


# SEC
@view_config(route_name='keypair_tags', request_method='GET', renderer='json')
def get_key_tags(request):
    """
    List tags of an ssh keypair
    READ permission required on KEY
    ---
    key_id:
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    key_id = request.matchdict["key_id"]

    # SEC require READ permission on key
    auth_context.check_perm("key", "read", key_id)

    return resolve_id_and_get_tags(auth_context.owner, 'key', key_id)


# SEC
@view_config(route_name='network_tags', request_method='GET', renderer='json')
def get_network_tags(request):
    """
    List tags of a network
    READ permission required on CLOUD
    READ permission required on NETWORK
    ---
    cloud_id:
      in: path
      required: true
      type: string
    network_id:
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    network_id = request.matchdict["network_id"]
    cloud_id = request.params.get("cloud_id")

    auth_context.check_perm('cloud', 'read', cloud_id)
    # SEC require READ permission on network
    auth_context.check_perm('network', 'read', network_id)

    return resolve_id_and_get_tags(auth_context.owner, 'network', network_id,
                                   cloud_id=cloud_id)


# # SEC
# @view_config(route_name='image_tags', request_method='GET', renderer='json')
# def get_image_tags(request):
#     """
#     List tags of a machine
#     READ permission required on CLOUD
#     READ permission required on MACHINE
#     ---
#     cloud_id:
#       in: path
#       required: true
#       type: string
#     image:
#       in: path
#       required: true
#       type: string
#     """
#     auth_context = auth_context_from_request(request)
#     image_id = request.matchdict["image_id"]
#     cloud_id = request.params.get("cloud_id")
#
#     auth_context.check_perm('cloud', 'read', cloud_id)
#     # SEC require READ permission on image
#     auth_context.check_perm('image', 'read', image_id)
#
#     return resolve_id_and_get_tags(auth_context.owner, 'image', image_id,
#                                    cloud_id=cloud_id)


# SEC
@view_config(route_name='api_v1_machine_tags', request_method='GET', renderer='json')
def get_machine_tags(request):
    """
    List tags of a machine
    READ permission required on CLOUD
    READ permission required on MACHINE
    ---
    cloud_id:
      in: path
      required: true
      type: string
    machine:
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    machine_id = request.matchdict["machine_id"]
    cloud_id = request.matchdict["cloud_id"]
    auth_context.check_perm("cloud", "read", cloud_id)

    auth_context.check_perm('cloud', 'read', cloud_id)
    # SEC
    auth_context.check_perm("machine", "read", machine_id)

    return resolve_id_and_get_tags(auth_context.owner, 'machine', machine_id,
                                   cloud_id=cloud_id)


# SEC
@view_config(route_name='script_tags', request_method='POST', renderer='json')
def set_script_tags(request):
    """
    Set tags to owner's script
    EDIT_TAGS permission required on SCRIPT
    ---
    script:
      in: path
      required: true
      type: string
    tags:
      type: dict
      required: true
    """
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)
    script_id = request.matchdict["script_id"]

    # SEC require EDIT_TAGS permission on script
    auth_context.check_perm("script", "edit_tags", script_id)

    script = Script.objects.get(owner=auth_context.owner, id=script_id)

    tags = params.get("tags")
    if type(tags) != dict:
        raise BadRequestError('tags should be dictionary of tags')

    if not mist.core.methods.modify_security_tags(auth_context, tags, script):
        raise auth_context._raise('script', 'edit_security_tags')

    return add_tags_to_resource(auth_context.owner, script, tags.items())


# SEC
@view_config(route_name='cloud_tags', request_method='POST', renderer='json')
def set_cloud_tags(request):
    """
    Set tags to owner's cloud
    EDIT_TAGS permission required on SCRIPT
    ---
    tags:
      type: dict
      required: true
    """
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)
    cloud_id = request.matchdict["cloud_id"]

    # SEC require EDIT_TAGS permission on cloud
    auth_context.check_perm("cloud", "edit_tags", cloud_id)
    try:
        cloud = Cloud.objects.get(owner=auth_context.owner, id=cloud_id)
    except Cloud.DoesNotExist:
        raise NotFoundError('Resource with that id does not exist')

    tags = params.get("tags")
    if type(tags) != dict:
        raise BadRequestError('tags should be dictionary of tags')

    if not mist.core.methods.modify_security_tags(auth_context, tags, cloud):
        raise auth_context._raise('cloud', 'edit_security_tags')

    return add_tags_to_resource(auth_context.owner, cloud, tags.items())


# SEC
@view_config(route_name='template_tags', request_method='POST', renderer='json')
def set_template_tags(request):
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)
    template_id = request.matchdict["template_id"]
    try:
        template = Template.objects.get(owner=auth_context.owner, id=template_id)
    except Template.DoesNotExist:
        raise NotFoundError('Resource with that id does not exist')

    # SEC require EDIT_TAGS permission on template
    auth_context.check_perm("template", "edit_tags", template_id)

    tags = params.get("tags")
    if type(tags) != dict:
        raise BadRequestError('tags should be dictionary of tags')

    if not mists.core.methods.modify_security_tags(auth_context, tags, template):
        raise auth_context._raise('template', 'edit_security_tags')

    return add_tags_to_resource(auth_context.owner, template, tags.items())
#
#
# # SEC
# @view_config(route_name='image_tags', request_method='POST', renderer='json')
# def set_image_tags(request):
#     auth_context = auth_context_from_request(request)
#     params = params_from_request(request)
#     cloud_id = request.matchdict["cloud_id"]
#     image_id = request.matchdict["image_id"]
#     auth_context.check_perm('cloud', 'read', cloud_id)
#     cloud = Cloud.objects.get(owner=auth_context.owner, id=cloud_id)
#     image = Image.objects.get(cloud=cloud, id=image_id)
#
#     # SEC require EDIT_TAGS permission on image
#     auth_context.check_perm("image", "edit_tags", image_id)
#
#     tags = params.get("tags")
#     if type(tags) != dict:
#         raise BadRequestError('tags should be dictionary of tags')
#
#     if not mist.core.methods.modify_security_tags(auth_context, tags, image):
#         raise auth_context._raise('image', 'edit_security_tags')
#
#     return mist.core.methods.set_image_tags(auth_context.owner, tags, cloud_id,
#                                             image_id)
#
#
# # SEC
# @view_config(route_name='location_tags', request_method='POST', renderer='json')
# def set_location_tags(request):
#     auth_context = auth_context_from_request(request)
#     params = params_from_request(request)
#     cloud_id = request.matchdict["cloud_id"]
#     location_id = request.matchdict["location_id"]
#     auth_context.check_perm('cloud', 'read', cloud_id)
#     cloud = Cloud.objects.get(owner=auth_context.owner, id=cloud_id)
#     location = Location.objects.get(cloud=cloud, id=location_id)
#
#     # SEC required EDIT_TAGS permission on location
#     auth_context.check_perm('location', 'edit_tags', location_id)
#
#     tags = params.get("tags")
#     if type(tags) != dict:
#         raise BadRequestError('tags should be dictionary of tags')
#
#     if not mist.core.methods.modify_security_tags(auth_context, tags, location):
#         raise auth_context._raise('location', 'edit_security_tags')
#
#     return mist.core.methods.set_location_tags(auth_context.owner, tags,
#                                                cloud_id, location_id)


# SEC
@view_config(route_name='network_tags', request_method='POST', renderer='json')
def set_network_tags(request):
    """
    Set tags on a machine
    Set tags for a machine, given the cloud and machine id.
    READ permission required on cloud.
    EDIT_TAGS permission required on machine.
    ---
    cloud_id:
      in: path
      required: true
      type: string
    machine_id:
      in: path
      required: true
      type: string
    tags:
      items:
        type: object
      type: array
    """
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)
    cloud_id = request.matchdict["cloud_id"]
    network_id = request.matchdict["network_id"]
    auth_context.check_perm('cloud', 'read', cloud_id)
    try:
        network = Network.objects.get(cloud=cloud_id, id=network_id)
    except Network.DoesNotExist:
        raise NotFoundError('Resource with that id does not exist')

    # SEC require EDIT_TAGS permission on network
    auth_context.check_perm("network", "edit_tags", network_id)

    tags = params.get("tags")
    if type(tags) != dict:
        raise BadRequestError('tags should be dictionary of tags')

    if not mist.core.methods.modify_security_tags(auth_context, tags, network):
        raise auth_context._raise('network', 'edit_security_tags')

    return add_tags_to_resource(auth_context.owner, network, tags.items())


# SEC
@view_config(route_name='keypair_tags', request_method='POST', renderer='json')
def set_keypair_tags(request):
    """
    Set tags to owner's key
    EDIT_TAGS permission required on KEY
    ---
    key_id:
      in: path
      required: true
      type: string
    tags:
      type: dict
      required: true
    """
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)
    key_id = request.matchdict["key_id"]

    # SEC require EDIT_TAGS permission on key
    auth_context.check_perm("key", "edit_tags", key_id)

    try:
        key = Keypair.objects.get(owner=auth_context.owner, id=key_id)
    except Keypair.DoesNotExist:
        raise NotFoundError('Resource with that id does not exist')

    tags = params.get("tags")
    if type(tags) != dict:
        raise BadRequestError('tags should be dictionary of tags')

    if not mist.core.methods.modify_security_tags(auth_context, tags, key):
        raise auth_context._raise('keypair', 'edit_security_tags')

    return add_tags_to_resource(auth_context.owner, key, tags.items())


# SEC
@view_config(route_name='stack_tags', request_method='POST', renderer='json')
def set_stack_tags(request):
    """
    Set tags on a machine
    Set tags for a machine, given the cloud and machine id.
    READ permission required on cloud.
    EDIT_TAGS permission required on machine.
    ---
    cloud_id:
      in: path
      required: true
      type: string
    machine_id:
      in: path
      required: true
      type: string
    tags:
      items:
        type: object
      type: array
    """
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)
    stack_id = request.matchdict["stack_id"]
    try:
        stack = Stack.objects.get(owner=auth_context.owner, id=stack_id)
    except Stack.DoesNotExist:
        raise NotFoundError('Resource with that id does not exist')

    # SEC require EDIT_TAGS permission on stack
    auth_context.check_perm("stack", "edit_tags", stack_id)

    tags = params.get("tags")
    if type(tags) != dict:
        raise BadRequestError('tags should be dictionary of tags')

    if not mist.core.methods.modify_security_tags(auth_context, tags, stack):
        raise auth_context._raise('stack', 'edit_security_tags')

    return add_tags_to_resource(auth_context.owner, stack, tags.items())


# SEC
@view_config(route_name='api_v1_machine_tags', request_method='POST',
             renderer='json')
def set_machine_tags(request):
    """
    Set tags on a machine
    Set tags for a machine, given the cloud and machine id.
    READ permission required on cloud.
    EDIT_TAGS permission required on machine.
    ---
    cloud_id:
      in: path
      required: true
      type: string
    machine_id:
      in: path
      required: true
      type: string
    tags:
      items:
        type: object
      type: array
    """
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)
    cloud_id = request.matchdict["cloud_id"]
    machine_id = request.matchdict["machine_id"]
    auth_context.check_perm("cloud", "read", cloud_id)
    try:
        machine = Machine.objects.get(cloud=cloud_id, machine_id=machine_id)
    except me.DoesNotExist:
        raise NotFoundError('Resource with that id does not exist')

    # SEC require EDIT_TAGS permission on machine
    auth_context.check_perm("machine", "edit_tags", machine.id)

    tags = params.get("tags")
    if type(tags) != dict:
        raise BadRequestError('tags should be dictionary of tags')

    if not mist.core.methods.modify_security_tags(auth_context, tags, machine):
        raise auth_context._raise('machine', 'edit_security_tags')

    return add_tags_to_resource(auth_context.owner, machine, tags.items())


# SEC
@view_config(route_name='script_tag', request_method='DELETE', renderer='json')
def delete_script_tag(request):
    """
    Delete a tag
    Delete tag in the db for specified resource_type.
    EDIT_TAGS permission required on script.
    ---
    tag_key:
      required: true
      type: string
    script_id:
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)
    script_id = request.matchdict["script_id"]
    tag_key = params.get("tag_key")

    # SEC require EDIT_TAGS permission on script
    auth_context.check_perm('script', 'edit_tags', script_id)
    if not mist.core.methods.delete_security_tag(auth_context, tag_key):
        raise auth_context._raise('script', 'edit_security_tags')

    return resolve_id_and_delete_tags(auth_context.owner, 'script', script_id,
                                      tags=[tag_key])


# SEC
@view_config(route_name='cloud_tag', request_method='DELETE', renderer='json')
def delete_cloud_tag(request):
    """
    Delete a tag
    Delete tag in the db for specified resource_type.
    EDIT_TAGS permission required on cloud.
    ---
    tag_key:
      required: true
      type: string
    cloud_id:
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)
    cloud_id = request.matchdict["cloud_id"]
    tag_key = params.get("tag_key")

    # SEC require EDIT_TAGS permission on cloud
    auth_context.check_perm('cloud', 'edit_tags', cloud_id)
    if not mist.core.methods.delete_security_tag(auth_context, tag_key):
        raise auth_context._raise('cloud', 'edit_security_tags')

    return resolve_id_and_delete_tags(auth_context.owner, 'cloud', cloud_id,
                                      tags=[tag_key])


# SEC
@view_config(route_name='template_tag', request_method='DELETE',
             renderer='json')
def delete_template_tag(request):
    """
    Delete a tag
    Delete tag in the db for specified resource_type.
    EDIT_TAGS permission required on template.
    ---
    tag_key:
      in: path
      required: true
      type: string
    template_id:
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)
    template_id = request.matchdict["template_id"]
    tag_key = request.matchdict["tag_key"]

    # SEC require EDIT_TAGS permission on template
    auth_context.check_perm('template', 'edit_tags', template_id)
    if not mist.core.methods.delete_security_tag(auth_context, tag_key):
        raise auth_context._raise('template', 'edit_security_tags')

    return resolve_id_and_delete_tags(auth_context.owner, 'template', template_id,
                                      tags=[tag_key])
#
#
# # SEC
# @view_config(route_name='image_tag', request_method='DELETE', renderer='json')
# def delete_image_tag(request):
#     auth_context = auth_context_from_request(request)
#     params = params_from_request(request)
#     cloud_id = request.matchdict["cloud_id"]
#     image_id = request.matchdict["image_id"]
#     tag_key = request.matchdict["tag_key"]
#     tag_value = params.get("value")
#
#     auth_context.check_perm('cloud', 'read', cloud_id)
#     # SEC require EDIT_TAGS permission on image
#     auth_context.check_perm('image', 'edit_tags', image_id)
#     if not mist.core.methods.delete_security_tag(auth_context, tag_key):
#         raise auth_context._raise('image', 'edit_security_tags')
#
#     return mist.core.methods.delete_image_tag(auth_context.owner, tag_key,
#                                               tag_value, cloud_id, image_id)


# SEC
@view_config(route_name='network_tag', request_method='DELETE', renderer='json')
def delete_network_tag(request):
    """
    Delete a tag
    Delete tag in the db for specified resource_type.
    READ permission required on cloud.
    EDIT_TAGS permission required on network.
    ---
    tag_key:
      in: path
      required: true
      type: string
    cloud_id:
      in: path
      required: true
      type: string
    network_id:
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)
    cloud_id = request.matchdict["cloud_id"]
    network_id = request.matchdict["network_id"]
    tag_key = request.matchdict["tag_key"]

    auth_context.check_perm('cloud', 'read', cloud_id)
    # SEC require EDIT_TAGS permission on network
    auth_context.check_perm('network', 'edit_tags', network_id)
    if not mist.core.methods.delete_security_tag(auth_context, tag_key):
        raise auth_context._raise('network', 'edit_security_tags')

    return resolve_id_and_delete_tags(auth_context.owner, 'network', network_id,
                                      tags=[tag_key], cloud_id=cloud_id)


# SEC
@view_config(route_name='keypair_tag', request_method='DELETE', renderer='json')
def delete_keypair_tag(request):
    """
    Delete a tag
    Delete tag in the db for specified resource_type.
    EDIT_TAGS permission required on key.
    ---
    tag_key:
      required: true
      type: string
    key_id:
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)
    key_id = request.matchdict["key_id"]
    tag_key = params.get("tag_key")

    # SEC require EDIT_TAGS permission on key
    auth_context.check_perm('key', 'edit_tags', key_id)
    if not mist.core.methods.delete_security_tag(auth_context, tag_key):
        raise auth_context._raise('keypair', 'edit_security_tags')

    return resolve_id_and_delete_tags(auth_context.owner, 'key', key_id,
                                      tags=[tag_key])


# SEC
@view_config(route_name='stack_tag', request_method='DELETE', renderer='json')
def delete_stack_tag(request):
    """
    Delete a tag
    Delete tag in the db for specified resource_type.
    EDIT_TAGS permission required on stack.
    ---
    tag_key:
      in: path
      required: true
      type: string
    stack_id:
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)
    stack_id = request.matchdict["stack_id"]
    tag_key = request.matchdict["tag_key"]

    # SEC require EDIT_TAGS permission on stack
    auth_context.check_perm('stack', 'edit_tags', stack_id)
    if not mist.core.methods.delete_security_tag(auth_context, tag_key):
        raise auth_context._raise('stack', 'edit_security_tags')

    return resolve_id_and_delete_tags(auth_context.owner, 'stack', stack_id,
                                      tags=[tag_key])


# SEC TODO: delete_location_tag()


# SEC
@view_config(route_name='api_v1_machine_tag', request_method='DELETE',
             renderer='json')
def delete_machine_tag(request):
    """
    Delete a tag
    Delete tag in the db for specified resource_type.
    READ permission required on cloud.
    EDIT_TAGS permission required on machine.
    ---
    tag_key:
      required: true
      type: string
    cloud_id:
      in: path
      required: true
      type: string
    machine_id:
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    params =params_from_request(request)
    cloud_id = request.matchdict["cloud_id"]
    machine_id = request.matchdict["machine_id"]
    tag_key = params.get("tag_key")

    # SEC require READ permission on cloud
    auth_context.check_perm("cloud", "read", cloud_id)

    # SEC require EDIT_TAGS permission on machine
    auth_context.check_perm("machine", "edit_tags", machine_id)
    if not mist.core.methods.delete_security_tag(auth_context, tag_key):
        raise auth_context._raise('machine', 'edit_security_tags')

    return resolve_id_and_delete_tags(auth_context.owner, 'machine', machine_id,
                                      tags=[tag_key], cloud_id=cloud_id)


@view_config(route_name='api_v1_tunnels', request_method='GET', renderer='json')
def list_vpn_tunnels(request):
    """
    List VPN Tunnels
    List VPN data as obtained from the OpenVPN server
    When in org context, only org owners are allowed to perform this action
    """
    auth_context = auth_context_from_request(request)

    if auth_context.org and not auth_context.is_owner():
        raise OrganizationAuthorizationFailure()

    tunnels = Tunnel.objects(owner=auth_context.owner)

    return [tunnel.as_dict() for tunnel in tunnels]


@view_config(route_name='api_v1_tunnels', request_method='POST', renderer='json')
def add_vpn_tunnel(request):
    """
    Requests the establishment of a new VPN Tunnel
    When in org context, only org owners are allowed to perform this action
    ---
    name:
      description: The VPN Tunnel's name
      type: string
      required: true
    cidrs:
      description: The IPv4 networks in CIDR notation routable over the
      particular VPN Tunnel
      type: list
      required: true
    excluded_cidrs:
      description: An optional list of CIDRs to be excluded from the VPN
      endpoints' IP selection process
      type: list
    description:
      description: Description for the new VPN Tunnel
      type: string
    """
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)
    cidrs = params.get('cidrs', [])
    if isinstance(cidrs, basestring):
        cidrs = cidrs.splitlines()
    excluded_cidrs = params.get('excluded_cidrs', [])
    name = params.get('name', '')
    description = params.get('description', '')
    protocol = params.get('protocol', 'udp')

    if auth_context.org and not auth_context.is_owner():
        raise OrganizationAuthorizationFailure()

    if not cidrs:
        raise RequiredParameterMissingError('Destination CIDR(s)')
    if not name:
        raise RequiredParameterMissingError('Tunnel name')

    # SEC require ADD permission on tunnel
    # tunnel_tags = auth_context.check_perm('tunnel', 'add', None)

    mist.core.vpn.methods.cidr_conflict(auth_context.owner, cidrs)
    tunnel = mist.core.vpn.methods.add_vpn_tunnel(auth_context.owner, name,
                                                  cidrs, excluded_cidrs,
                                                  protocol, description)

    # if tunnel_tags:
    #     mist.core.methods.set_tunnel_tags(auth_context.owner, tunnel_tags,
    #                                       tunnel.id)

    return tunnel.as_dict()


@view_config(route_name='api_v1_tunnel', request_method='DELETE', renderer='json')
def delete_vpn_tunnel(request):
    """
    Tear down an existing VPN Tunnel
    When in org context, only org owners are allowed to perform this action
    ---
    tunnel_id:
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    tunnel_id = request.matchdict['tunnel_id']

    if auth_context.org and not auth_context.is_owner():
        raise OrganizationAuthorizationFailure()

    # SEC require REMOVE permission on tunnel
    # auth_context.check_perm('tunnel', 'remove', tunnel_id)

    mist.core.vpn.methods.del_vpn_tunnel(auth_context.owner, tunnel_id)
    return OK


@view_config(route_name='api_v1_tunnel', request_method='PUT', renderer='json')
def edit_vpn_tunnel(request):
    """
    Edit a VPN Tunnel
    Users may re-name an already established VPN Tunnel, alter its
    description, and modify the list of the accessible CIDRs
    When in org context, only org owners are allowed to perform this action
    ---
    tunnel_id:
      in: path
      required: true
      type: string
    name:
      description: The VPN Tunnel's name
      type: string
      required: true
    cidrs:
      description: The IPv4 networks in CIDR notation routable over the
      particular VPN Tunnel
      type: list
      required: true
    description:
      description: VPN Tunnel's description
      type: string
    """
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)
    tunnel_id = request.matchdict['tunnel_id']
    name = params.get('name', '')
    cidrs = params.get('cidrs', [])
    if isinstance(cidrs, basestring):
        cidrs = cidrs.splitlines()
    description = params.get('description', '')

    if auth_context.org and not auth_context.is_owner():
        raise OrganizationAuthorizationFailure()

    if not name:
        raise RequiredParameterMissingError('Tunnel name')
    if not cidrs:
        raise RequiredParameterMissingError('Destination CIDR(s)')

    # SEC require REMOVE permission on tunnel
    # auth_context.check_perm('tunnel', 'edit', tunnel_id)

    mist.core.vpn.methods.cidr_conflict(auth_context.owner, cidrs,
                                        exclude_id=tunnel_id)

    tunnel = Tunnel.objects.get(owner=auth_context.owner, id=tunnel_id)
    tunnel.name = name
    tunnel.description = description
    while tunnel.cidrs:
        tunnel.cidrs.pop()
    for cidr in cidrs:
        tunnel.cidrs.append(cidr)
    tunnel.save()
    trigger_session_update(auth_context.owner, 'tunnels')

    return tunnel.as_dict()


@view_config(route_name='api_v1_tunnel_script', request_method='GET', renderer='json')
def vpn_client_script(request):
    """
    VPN client configuration script
    Request a VPN client's configuration script on the fly
    ---
    tunnel_id:
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    tunnel_id = request.matchdict['tunnel_id']

    if auth_context.org and not auth_context.is_owner():
        raise OrganizationAuthorizationFailure()

    try:
        tunnel = Tunnel.objects.get(owner=auth_context.owner, id=tunnel_id)
    except DoesNotExist:
        raise NotFoundError('Tunnel does not exist')
    else:
        from mist.io.config import VPN_SERVER_API_ADDRESS
        client_script = requests.get(VPN_SERVER_API_ADDRESS +
                                     '/%s/client_script/' % tunnel.tunnel_id)
        if client_script.ok:
            return client_script.content
        else:
            log.error('%d: Could not retrieve client configuration script: %s',
                      client_script.status_code, client_script.content)
            raise VPNTunnelError()


@view_config(route_name='api_v1_fetch', request_method='GET', renderer='json')
def fetch(request):
    """
    A generic API endpoint to perform actions in the absence of AuthContext.
    The request's params are HMAC-verified and the action performed is based
    on the context of the params provided
    ---
    action:
      in: path
      required: true
      type: string
    """
    params = params_from_request(request)
    mac_verify(params)

    action = params.get('action', '')
    if not action:
        raise RequiredParameterMissingError('No action specified')

    if action == 'vpn_script':
        tunnel_id = params.get('object_id')
        try:
            tunnel = Tunnel.objects.get(id=tunnel_id)
        except DoesNotExist:
            raise NotFoundError('Tunnel does not exist')
        else:
            from mist.io.config import VPN_SERVER_API_ADDRESS
            client_script = requests.get(VPN_SERVER_API_ADDRESS +
                                         '/%s/client_script/' % tunnel.tunnel_id)
            if client_script.ok:
                return Response(client_script.content)
            else:
                log.error('%d: Could not retrieve client configuration script: %s',
                          client_script.status_code, client_script.content)
                raise VPNTunnelError()
    else:
        raise NotImplementedError()


@view_config(route_name='api_v1_tunnel_command', request_method='GET', renderer='json')
def vpn_client_unix_cmd(request):
    """
    A shell command to easily retrieve and execute the VPN client's
    configuration script
    The `curl` command is also signed with an HMAC
    ---
    tunnel_id:
      in: path
      required: true
      type: string
    """
    auth_context = auth_context_from_request(request)
    tunnel_id = request.matchdict['tunnel_id']

    if auth_context.org and not auth_context.is_owner():
        raise OrganizationAuthorizationFailure()

    try:
        Tunnel.objects.get(owner=auth_context.owner, id=tunnel_id)
    except DoesNotExist:
        raise NotFoundError('Tunnel does not exist. Can\'t retrieve shell command')

    # build HMAC and inject into the `curl` command
    hmac_params = {'action': 'vpn_script', 'object_id': tunnel_id}
    expires_in = 60 * 15
    mac_sign(hmac_params, expires_in)
    payload = json.dumps(hmac_params)

    from mist.io.config import CORE_URI
    url = "%s/api/v1/fetch" % CORE_URI
    cmd = "curl -fsSL -X GET %s -d '%s' | sh" % (url, payload)
    return Response(cmd)


@view_config(route_name="swagger")
def swagger_view(request):
    here = os.path.dirname(__file__)
    spec = os.path.join(here, "../../../", "api_spec.yaml")
    return FileResponse(spec, request=request)


@view_config(route_name='swaggerui', request_method='GET',
             renderer='templates/swaggerui.pt')
def swaggerui(request):
    return {}
