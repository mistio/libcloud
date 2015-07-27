import oauth2
import logging
import mist.core.helpers

from time import time
from datetime import date
from bson.objectid import ObjectId
from pyramid.response import Response

from mist.core import config
from httplib2 import ServerNotFoundError
from mist.core.methods import fetch_xml_field
from mist.io.exceptions import NotFoundError
from mist.core.exceptions import UserNotFoundError
from mist.core.model import User, Plan, get_users_count
from mist.core.helpers import log_event, ip_from_request, send_email

import xml.etree.ElementTree as ParseXml

log = logging.getLogger(__name__)


class SubscriptionManager(object):
    def __init__(self, url, original_request=None, get_file=True):
        """ set the necessary urls and start the account management process """
        if url is None:
            log.error('No url provided when creating new IbmAccountManagement object')
        self.url_to_visit_for_event_xml = url
        self.url_to_answer = ''
        self.account_identifier = None
        self.open_id_url = None
        self.email = None
        self.xml = None
        self.xml_response = None
        self.event_type = None
        self.user = None
        self.response_object = None
        self.original_request = original_request
        if config.VERIFY_IBM_REQUESTS and original_request is not None:
            log.info('Verifying Ibm request')
            if 'Authorization' not in original_request.headers:
                self.construct_response('false', 'No encryption signature in the request')
                return
            req = oauth2.Request.from_request(
                original_request.method,
                original_request.url,
                headers=original_request.headers,
                query_string=original_request.query_string)

            try:
                server = oauth2.Server(oauth2.SignatureMethod_HMAC_SHA1)
                server.verify_request(req, oauth2.Consumer(config.IBM_CONSUMER_KEY, config.IBM_CONSUMER_SECRET), None)
                log.info('Request has been verified')
            except oauth2.Error, e:
                log.error(e)
            except KeyError, e:
                log.error(e)
            except Exception, e:
                log.error(e)
        elif config.VERIFY_IBM_REQUESTS:
            log.error('Did not get the original request and therefore cannot verify that the request is signed')
            self.construct_response('false', 'Cannot verify the signature of the event request', response_code=401)
            return
        if get_file:
            self.get_event_file()
            log.info('Response is: %s' % str(self.xml_response))

    def get_event_file(self):
        log.info('Fetching xml event file from url ' + self.url_to_visit_for_event_xml)

        # Create your consumer with the proper key/secret.
        consumer = oauth2.Consumer(config.IBM_CONSUMER_KEY, config.IBM_CONSUMER_SECRET)

        # Create our client.
        client = oauth2.Client(consumer)

        # The OAuth Client request works just like httplib2 for the most part.
        try:
            resp, content = client.request(self.url_to_visit_for_event_xml)
            log.info('Fetched the response: %s' % resp)
            log.info('Fetched content: %s' % content)
        except ValueError:
            log.error("This doesn't appear to be a valid url %s" % self.url_to_visit_for_event_xml)
            self.construct_response('false', 'Wrong URL')
            return
        except ServerNotFoundError:
            log.error("Could not locate server with url %s" % self.url_to_visit_for_event_xml)
            self.construct_response('false', 'Wrong URL')
            return

        self.xml = ParseXml.fromstring(content)
        if not self.xml.tag == 'Event' and not self.xml.tag == 'event':
            self.construct_response('false', 'Malformed xml', response_code=401)
            return
        self.parse_event_file()

    def fetch_xml_field_and_handle_error(self, route, xml_error_message, fragment=None, error_code=None):
        xml_fragment = self.xml if fragment is None else fragment
        value = fetch_xml_field(route, xml_fragment)
        if value is None:
            if error_code is None:
                self.construct_response('false', xml_error_message, response_code=401)
            else:
                self.construct_response('false', xml_error_message, error_code, response_code=401)
        return value[0]

    def parse_event_file(self):
        """gets the xml file retrieved from ibm and processes it"""

        self.event_type = self.fetch_xml_field_and_handle_error(['type'], 'No type for event')
        if self.event_type is not None:
            if self.event_type in ['SUBSCRIPTION_ORDER', 'SUBSCRIPTION_CHANGE', 'SUBSCRIPTION_CANCEL']:
                self.get_creator_and_proceed()
            elif self.event_type == 'SUBSCRIPTION_NOTICE':
                self.process_subscription_notice_event()
            else:
                log.error('Received event file with unknown event %s' % self.event_type)
                self.construct_response('false', 'unknown event type', 'INVALID_RESPONSE', response_code=401)

    def get_creator_and_proceed(self):
        """retrieves the creator of the event and sends the file for further processing"""

        self.email = self.fetch_xml_field_and_handle_error(['creator', 'email'], 'No creator field in the xml')
        if self.email is None:
            return
        self.open_id_url = self.fetch_xml_field_and_handle_error(['creator', 'openId'],
                                                                 'No open id url in the creator part of the xml')
        if self.open_id_url is None:
            return

        log.info('Open ID url of user is %s' % self.open_id_url)

        if self.event_type == 'SUBSCRIPTION_ORDER':
            self.process_subscription_order_event()
        elif self.event_type == 'SUBSCRIPTION_CHANGE':
            self.process_subscription_change_event()
        elif self.event_type == 'SUBSCRIPTION_CANCEL':
            self.process_subscription_cancel_event()

    def create_user(self, first_name, last_name, edition):
        """will try to create the user. if the user already exists an error will be returned"""
        try:
            log.info('Checking if there is a user with open id url %s' % self.open_id_url)
            user = mist.core.helpers.user_from_field('open_id_url', self.open_id_url)
            if user is not None:
                log.error(
                    'There is an existing user with open id url %s and email %s in the db. Aborting operation!' % (
                        user.open_id_url, user.email))
                self.construct_response('false', 'User with this email already exists', 'USER_ALREADY_EXISTS', response_code=401)
                return
        except UserNotFoundError:
            try:
                log.info('Checking if there is a user with email %s' % self.email)
                user = mist.core.helpers.user_from_field('email', self.email)
                if user is not None:
                    log.error(
                        'There is an existing user with open id url %s and email %s in the db. Aborting operation!' % (
                            user.open_id_url, user.email))
                    self.construct_response('false', 'User already exists', 'USER_ALREADY_EXISTS', response_code=401)
                    return
            except UserNotFoundError:
                log.info(
                    'Creating user with first name: %s, last name: %s, email: %s' % (first_name, last_name, self.email))
                user = User()

        user.first_name = first_name
        user.last_name = last_name
        user.email = self.email
        user.status = 'confirmed'
        # password is bla
        # user.password = '$pbkdf2-sha512$20000$0DoH4Nx7L0WIkRKCsJbSWg$x5n9fHewtrqYt5/TF5Rq7IM/EfLIsAG434Ri1tXeq5Amfd15MX1ikpk//o8e1RL9OBjpmc/fAYzi/Hxg4x1pSg'

        user.is_ibm_user = True
        user.registration_date = time()
        user.status = 'confirmed'
        user.password_set_token = ''
        user.open_id_url = self.open_id_url

        config_plan = translate_ibm_plan(edition)
        if config_plan is None:
            raise NotFoundError('No plan with title %s found' % edition)
        assign_user_to_plan(user, config_plan, isTrial=True, save=False)
        user.create()

        self.user = user
        self.account_identifier = str(self.user._dict['_id'])
        if self.account_identifier is None:
            log.error('Account identifier is None after saving new user in the db')
            self.construct_response('false', 'Could not create user in the database :(')
            raise ValueError
        else:
            log.info('Created user with email %s and account identifier %s'
                     % (self.user.email, self.account_identifier))

        log_event_kwargs = {
            'email': user.email,
            'request_method': self.original_request.method,
            'request_path': self.original_request.path,
            'request_ip': ip_from_request(self.original_request),
            'user_agent': self.original_request.user_agent,
            'event_type': 'request',
            'action': 'register',
            'authentication provider': 'IBM Marketplace',
            'error': ''
        }

        log_event(**log_event_kwargs)

        body = "one step closer to world domination!\n%s/%s confirmed from %s" \
            % (get_users_count(confirmed=True), get_users_count(), 'IBM Marketplace')
        subject = '[mist.io] new user: %s' % user.email,
        send_email(subject, body, 'we@mist.io')

    def find_user(self, field_value, error_code, field='email'):
        """ will try to fetch the user. if the user does not exist an error will be returned """
        log.info('Searching for key %s and value %s' % (field, str(field_value)))
        try:
            self.user = mist.core.helpers.user_from_field(field, field_value)
            log.info('User has been found and has email %s' % self.user.email)
        except UserNotFoundError, InvalidId:
            log.error('Could not find user with key %s and value %s in the database' % (field, field_value))
            self.construct_response('false', 'Could not locate account', error_code,
                                    response_code=401)
            self.user = None

    def process_subscription_order_event(self):
        """ processes an xml file for a new subscription order """

        flag = fetch_xml_field('flag', self.xml)

        if flag is not None and flag[0].lower() == 'STATELESS'.lower():
            log.info("A test order event has been sent")
            self.construct_response('true', 'Account creation successful for Fake Co. by Alice',
                                    self.account_identifier)
        else:
            edition = self.fetch_xml_field_and_handle_error(['payload', 'order', 'editionCode'],
                                                            'No edition in the xml')
            if edition is None:
                return

            first_name = self.fetch_xml_field_and_handle_error(['creator', 'firstName'], 'No first name in the xml')
            if first_name is None:
                return

            last_name = self.fetch_xml_field_and_handle_error(['creator', 'lastName'], 'No last name in the xml')
            if last_name is None:
                return

            company = self.fetch_xml_field_and_handle_error(['payload', 'company', 'name'],
                                                            'No company name in the xml')
            if company is None:
                return

            self.create_user(first_name, last_name, edition)
            if self.user is None:
                return
            log_event(self.user.email, 'request', action='ibm subscription order')
            self.construct_response('true', 'Account creation successful for %s by %s' % (company, first_name),
                                    self.account_identifier)

    def process_subscription_change_event(self):
        """ processes the subscription change event """

        flag = fetch_xml_field('flag', self.xml)

        if flag is not None and flag[0].lower() == 'STATELESS'.lower():
            log.info("A test change event has been sent")
            self.construct_response('true', 'Subscription change successful for Alice')
            return
        else:
            self.find_user(self.open_id_url, 'ACCOUNT_NOT_FOUND', 'open_id_url')
            if self.user is None:
                self.construct_response('false', 'No such user in the database')
                return

            self.account_identifier = str(self.user._dict['_id'])

            edition = self.fetch_xml_field_and_handle_error(['payload', 'order', 'editionCode'],
                                                            'No order element in the xml')
            if edition is None:
                return

            config_plan = translate_ibm_plan(edition)
            if config_plan is None:
                raise NotFoundError('No plan with title %s' % edition)

            with self.user.lock_n_load():
                assign_user_to_plan(self.user, config_plan)
        log_event(self.user.email, 'request', action='plan changed to %s' % config_plan['title'])
        self.construct_response('true', 'Subscription change successful for %s' % self.user.first_name)

    def process_subscription_notice_event(self):
        """ processes the periodic subscription event """

        flag = fetch_xml_field('flag', self.xml)

        if flag is not None and flag[0].lower() == 'STATELESS'.lower():
            log.info("A test change event has been sent")
        else:
            self.find_user(self.open_id_url, 'ACCOUNT_NOT_FOUND', 'open_id_url')
            if self.user is None:
                self.construct_response('false', 'No such user in the database')
                return

            self.account_identifier = str(self.user._dict['_id'])

            status = self.fetch_xml_field_and_handle_error(['payload', 'account', 'status'], 'No status in the xml')
            if status is None:
                return
            log.info('Status is %s' % status)

            type_element = self.fetch_xml_field_and_handle_error(['payload', 'notice', 'type'], 'No type in the xml')
            if type_element is None:
                return
            log.info('Type is %s' % type_element)

            if type_element.lower() == 'DEACTIVATED'.lower():
                new_plan = translate_ibm_plan('Lite')
                with self.user.lock_n_load():
                    assign_user_to_plan(self.user, new_plan)
                log_event(self.user.email, 'request', action='plan changed to %s' % new_plan['title'])
            elif type_element.lower() == 'REACTIVATED'.lower():
                if len(self.user.plans) > 0:
                    new_plan = find_plan_with_title(self.user.plans[-1].title)
                else:
                    new_plan = translate_ibm_plan('Lite')
                with self.user.lock_n_load():
                    assign_user_to_plan(self.user, new_plan)
                log_event(self.user.email, 'request', action='plan changed to %s' % new_plan['title'])
            elif type_element.lower() == 'CLOSED'.lower():
                self.user.delete()
            elif type_element.lower() == 'UPCOMING_INVOICE'.lower():
                log.info(
                    'Money are coming. Received UPCOMING INVOICE on %s' % str(date.fromtimestamp(time()).isoformat()))
                log_event(self.user.email, 'request', action='invoice from ibm received')

        self.construct_response('true', '', '')

    def process_subscription_cancel_event(self):
        """ processes the subscription cancelling event """

        flag = fetch_xml_field('flag', self.xml)

        if flag is not None and flag[0].lower() == 'STATELESS'.lower():
            log.info("A test change event has been sent")
            self.construct_response('true', 'Account cancellation successful for Alice')
            return
        else:
            self.find_user(self.open_id_url, 'ACCOUNT_NOT_FOUND', 'open_id_url')
            if self.user is None:
                self.construct_response('false', 'No such user in the database')
                return

            self.account_identifier = str(self.user._dict['_id'])
            log.info('Deleting user: %s, %s, %s, %s', self.user.first_name,
                     self.user.last_name, self.user.open_id_url, self.user.email)
            self.user.delete()

        self.construct_response('true',
                                'Account cancellation successful for %s',
                                self.user.first_name)

    def construct_response(self, success, message, error_code='UNKNOWN_ERROR',
                           response_code=200):
        """creates the response expected by ibm"""
        result = ParseXml.Element('result')
        success_element = ParseXml.SubElement(result, 'success')
        success_element.text = success
        if message is not None:
            message_element = ParseXml.SubElement(result, 'message')
            message_element.text = message
        identifier_element = ParseXml.SubElement(result, 'account_identifier')
        identifier_element.text = self.account_identifier if self.account_identifier \
                                                             is not None else ' '
        if success == 'false' and error_code is not None:
            error_code_element = ParseXml.SubElement(result, 'error_code')
            error_code_element.text = error_code

        self.xml_response = "<?xml version='1.0' encoding='UTF-8' standalone='yes'?>" \
                            + ParseXml.tostring(result)

        self.response_object = Response(self.xml_response)
        self.response_object.content_type = 'text/xml'
        if success == 'true':
            self.response_object.status = 200
        else:
            self.response_object.status = response_code


def get_plan_of_user(plans):
    """checks the users plans and returns the plan
    from the config file that matches the edition
    that he purchased from the IBM marketplace
    """
    # if user has no plans in his history he is in the Lite edition
    if len(plans) == 0:
        return find_plan_with_title('Lite')
    else:
        # user's last plan has expired which means that he now has a free edition
        if plans[-1].expiration < time():
            return find_plan_with_title('Lite')
        # else user has a plan other than Lite
        else:
            return find_plan_with_title(plans[-1].title)

def translate_ibm_plan(plan_title):
    if plan_title.lower() in ['Free'.lower(), 'Lite'.lower(), 'Lite+'.lower(),
                              'Lite +'.lower()]:
        return find_plan_with_title('Lite')
    else:
        return find_plan_with_title(plan_title)

def find_plan_with_title(title):
    for plan in config.PLANS:
        if plan['title'].lower() == title.lower():
            return plan
    return None

def assign_user_to_plan(user, plan, isTrial=False, save=True):
    """
    user will be assigned a new plan.
    it is the responsibillity of the calling method to lock the user if
    it is needed.
    :param user:
    :param plan: the new plan. it should be one of the standard plans from config.py
    :param save: if set to false user will not be saved after the changes
    """
    log.info('Adding new plan to user %s' % str(plan))
    # user will get the free plan
    if plan['title'].lower() == 'Lite'.lower():
        if len(user.plans) > 0 and (user.plans[-1].expiration is None or
                                            user.plans[-1].expiration == 0.0):
            user.plans[-1].expiration = time()
            if save:
                user.save()
    else:
        new_plan = Plan()
        new_plan.title = plan['title']
        new_plan.machine_limit = plan['machine_limit']
        new_plan.started = time()
        new_plan.isTrial = isTrial

        # if user already has an active plan then we expire it
        if len(user.plans) > 0 and (user.plans[-1].expiration is None or
                                            user.plans[-1].expiration == 0.0):
            user.plans[-1].expiration = time()
        # and then append the new plan
        user.plans.append(new_plan)
        if save:
            user.save()
    log.info('Current plans of the user are:\n')
    for p in user.plans:
        log.info('%s' % p)
