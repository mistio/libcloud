import logging
import oauth2
import mist.core.helpers

from enum import Enum
from time import time
from datetime import date
from bson.objectid import ObjectId
from pyramid.response import Response

from mist.core import config
from mist.core.model import User, Plan
from httplib2 import ServerNotFoundError
from mist.core.exceptions import UserNotFoundError, NotFoundError

import xml.etree.ElementTree as ParseXml

# TODO
# The user who creates a subscription for my app has a special role and cannot be removed. What should my app do when receiving a User Unassignment event targeting that user?
# Your app should return a result XML with success=false and errorCode=UNAUTHORIZED along with a message explaining the situation.  It should not crash or return 404/5XX HTTP error codes.

log = logging.getLogger(__name__)


class IbmSubscriptionStates(Enum):
    """possible states of an ibm subscription"""
    NONE = 0
    FREE_TRIAL = 1
    ACTIVE = 2
    FREE_TRIAL_EXPIRED = 3
    SUSPENDED = 4
    CANCELLED = 5


class IbmAccountStateManagement(object):
    """valid transitions of account state"""
    valid_subscription_transitions = {
        IbmSubscriptionStates.NONE: [IbmSubscriptionStates.FREE_TRIAL,
                                     IbmSubscriptionStates.ACTIVE],
        IbmSubscriptionStates.FREE_TRIAL: [IbmSubscriptionStates.ACTIVE,
                                           IbmSubscriptionStates.FREE_TRIAL_EXPIRED,
                                           IbmSubscriptionStates.CANCELLED],
        IbmSubscriptionStates.FREE_TRIAL_EXPIRED: [IbmSubscriptionStates.CANCELLED,
                                                   IbmSubscriptionStates.ACTIVE],
        IbmSubscriptionStates.ACTIVE: [IbmSubscriptionStates.SUSPENDED,
                                       IbmSubscriptionStates.CANCELLED],
        IbmSubscriptionStates.SUSPENDED: [IbmSubscriptionStates.CANCELLED,
                                          IbmSubscriptionStates.ACTIVE],
        IbmSubscriptionStates.CANCELLED: []
    }

    def is_transition_valid(self, initial_state, next_state):
        """checks if a transition is valid"""
        if initial_state is not None and next_state is not None:
            if isinstance(initial_state, IbmSubscriptionStates) and isinstance(next_state, IbmSubscriptionStates) \
                    and initial_state != next_state:
                if self.valid_subscription_transitions.get(initial_state).__contains__(next_state):
                    return True
        return False

        # current account state examples in methods.py line 174


class IbmSubscriptionApi(object):
    def __init__(self, url, get_file=True, original_request=None, respond=True):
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
        if config.VERIFY_IBM_REQUESTS and original_request is not None:
            log.info('Verifying Ibm request')
            # auth_header = {}
            if 'Authorization' not in original_request.headers:
                # auth_header = {'Authorization': original_request.headers['Authorization']}
                # else:
                self.construct_response('false', 'No encryption signature in the request')
                return
            log.info('Got authorization headers from the request: %s' % str(original_request.headers['Authorization']))
            req = oauth2.Request.from_request(
                original_request.method,
                original_request.url,
                headers=original_request.headers,
                query_string=original_request.query_string)

            try:
                log.info('Creating oauth Server object')
                server = oauth2.Server(oauth2.SignatureMethod_HMAC_SHA1)
                log.info('Verifying request')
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
        if respond:
            self.respond()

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

    def fetch_xml_field(self, route, xml_fragment=None):
        """ will traverse the xml along the route and return the text if it exists """
        if xml_fragment is None:
            xml_fragment = self.xml
        if xml_fragment is None:
            log.error('No xml file has been loaded to process')
            return None
        if type(route) is not list and type(route) is not str:
            log.error('Route(%s) given to fetch_xml_field is not valid(%s)' % (str(route), type(route)))
            return None
        elif type(route) is str:
            element = xml_fragment.find(route)
            if element is None:
                return None
            return element.text
        else:
            element = xml_fragment
            for el in route:
                if type(el) is str:
                    element = element.find(el)
                    if element is None:
                        log.error('Xml file has no element named %s' % el)
                        return None
                else:
                    log.error('Wrong route(%s) passed to the fetch_xml_field method' % str(route))
                    return None
            return element.text

    def fetch_xml_field_and_handle_error(self, route, xml_error_message, xml_fragment=None, error_code=None):
        value = self.fetch_xml_field(route, xml_fragment)
        if value is None:
            if error_code is None:
                self.construct_response('false', xml_error_message, response_code=401)
            else:
                self.construct_response('false', xml_error_message, error_code, response_code=401)
        return value

    def parse_event_file(self):
        """gets the xml file retrieved from ibm and processes it"""

        self.event_type = self.fetch_xml_field_and_handle_error(['type'], 'No type for event')
        if self.event_type is not None:
            self.url_to_answer = self.fetch_xml_field_and_handle_error(['returnUrl'], 'No url to return to')
            if self.url_to_answer is not None:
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

    def find_plan_with_title(self, title):
        for p in config.PLANS:
            if p['title'].lower() == title.lower():
                return p

        raise NotFoundError('Plan %s not found.' % title)

    def downgrade_user_to_free_plan(self):
        with self.user.lock_n_load:
            if len(self.user.plans) == 0 or (len(self.user.plans) > 1 and not self.user.plans[-1].isTrial):
                edition = 'Basic'
                config_plan = self.find_plan_with_title(edition)
                plan = Plan()
                plan.title = config_plan['title']
                plan.machine_limit = config_plan['machine_limit']
                plan.started = time()
                plan.isTrial = True
                plan.isExpired = False
                self.user.plans.append(plan)
                self.user.save()

    def create_user(self, first_name, last_name, edition):
        """will try to create the user. if the user already exists an error will be returned"""
        try:
            mist.core.helpers.user_from_email(self.email)
            log.error('There is an existing user with email %s in the db. Aborting operation!' % self.email)
            self.construct_response('false', 'unknown event type', 'USER_ALREADY_EXISTS', response_code=401)
            return
        except UserNotFoundError:
            log.info('Creating user with first name: %s, last name: %s, email: %s', (first_name, last_name, self.email))
            user = User()

        user.first_name = first_name
        user.last_name = last_name
        user.email = self.email
        user.status = 'confirmed'
        # password is bla
        user.password = '$pbkdf2-sha512$20000$0DoH4Nx7L0WIkRKCsJbSWg$x5n9fHewtrqYt5/TF5Rq7IM/EfLIsAG434Ri1tXeq5Amfd15MX1ikpk//o8e1RL9OBjpmc/fAYzi/Hxg4x1pSg'

        user.is_ibm_user = True
        user.registration_date = time()
        user.status = 'confirmed'
        user.password_set_token = ''
        user.open_id_url = self.open_id_url

        plan = Plan()
        if edition.lower() == 'Lite'.lower() or edition.lower() == 'Lite+'.lower() or edition.lower() == 'Lite +'.lower():
            config_plan = self.find_plan_with_title('Basic')
            plan.isTrial = True
        else:
            config_plan = self.find_plan_with_title(edition)
            plan.isTrial = False

        plan.title = config_plan['title']
        plan.machine_limit = config_plan['machine_limit']
        plan.started = time()
        plan.isExpired = False
        user.plans.append(plan)

        user.create()

        self.user = user
        self.account_identifier = str(self.user._dict['_id'])
        if self.account_identifier is None:
            log.error('Account identifier is None after saving new user in the db')
            self.construct_response('false', 'Could not create user in the database :(')
            raise ValueError

    def find_user(self, field_value, error_code, field='email'):
        """ will try to fetch the user. if the user does not exist an error will be returned """
        log.info('Searching for key %s and value %s' % (field, str(field_value)))
        try:
            self.user = mist.core.helpers.user_from_field(field, field_value)
            log.info('User has been found and has email %s' % self.user.email)
        except UserNotFoundError:
            log.error('Could not find user with key %s and value %s in the database' % (field, field_value))
            self.construct_response('false', 'unknown event type', 'No account identifier', error_code,
                                    response_code=401)
            self.user = None

    def process_subscription_order_event(self):
        """ processes an xml file for a new subscription order """

        edition = self.fetch_xml_field_and_handle_error(['payload', 'order', 'editionCode'], 'No edition in the xml')
        if edition is None:
            return

        # this should not be used because the application is single user for now
        # quantity = self.fetch_xml_field_and_handle_error(['payload', 'order', 'item', 'quantity'],
        #                                                  'No edition in the xml')
        # if quantity is None:
        #     return
        # log.info('quantity is %s' % quantity)
        # unit = self.fetch_xml_field_and_handle_error(['payload', 'order', 'item', 'unit'], 'No edition in the xml')
        # if unit is None:
        #     return
        # log.info('unit is %s' % unit)

        first_name = self.fetch_xml_field_and_handle_error(['creator', 'firstName'], 'No first name in the xml')
        if first_name is None:
            return

        last_name = self.fetch_xml_field_and_handle_error(['creator', 'lastName'], 'No last name in the xml')
        if last_name is None:
            return

        self.create_user(first_name, last_name, edition)
        if self.user is None:
            return

        self.construct_response('true', 'Account creation successful for Fake Co. by Alice', self.account_identifier)

    def process_subscription_change_event(self):
        """ processes the subscription change event """

        self.account_identifier = self.fetch_xml_field_and_handle_error(['payload', 'account', 'accountIdentifier'],
                                                                        'No account identifier in the xml')
        if self.account_identifier is None:
            return
        log.info('Looking for user with object id %s(%s)' % (
            str(ObjectId(self.account_identifier)), self.account_identifier))

        self.find_user(ObjectId(self.account_identifier), 'ACCOUNT_NOT_FOUND', '_id')
        if self.user is None:
            return

        edition = self.fetch_xml_field_and_handle_error(['payload', 'order', 'editionCode'],
                                                        'No order element in the xml')
        if edition is None:
            return

        # quantity = self.fetch_xml_field_and_handle_error(['payload', 'order', 'item', 'quantity'],
        #                                                  'No quantity in the xml')
        # if quantity is None:
        #     return
        # log.info('Quantity is %s' % quantity)
        # unit = self.fetch_xml_field_and_handle_error(['payload', 'order', 'item', 'unit'], 'No unit in the xml')
        # if unit is None:
        #     return
        # log.info('Unit is %s' % unit)

        config_plan = self.find_plan_with_title(edition)

        log.info('Current plans of the user are:')
        for p in self.user.plans:
            log.info('%s' % p)

        plan = Plan()
        plan.title = config_plan['title']
        plan.machine_limit = config_plan['machine_limit']
        plan.started = time()

        with self.user.lock_n_load():
            if config_plan['title'].lower() == self.user.plans[-1].title.lower():
                self.construct_response('false', 'User is already subscribed to this plan', response_code=401)
                return
            self.user.plans[-1].expiration = time()
            self.user.plans.append(plan)
            self.user.save()

        self.construct_response('true', 'Subscription change successful for Fake Co. by Alice', self.account_identifier)

    def process_subscription_notice_event(self):
        """ processes the periodic subscription event """

        self.account_identifier = self.fetch_xml_field_and_handle_error(['payload', 'account', 'accountIdentifier'],
                                                                        'No account identifier in the xml',
                                                                        error_code='ACCOUNT_NOT_FOUND')
        if self.account_identifier is None:
            return
        log.info('Looking for user with object id %s(%s)' % (
            str(ObjectId(self.account_identifier)), self.account_identifier))

        status = self.fetch_xml_field_and_handle_error(['payload', 'account', 'status'], 'No status in the xml')
        if status is None:
            return
        log.info('Status is %s' % status)

        type_element = self.fetch_xml_field_and_handle_error(['payload', 'notice', 'type'], 'No type in the xml')
        if type_element is None:
            return
        log.info('Type is %s' % type_element)

        if status.lower() == 'FREE_TRIAL_EXPIRED'.lower() and type_element.lower() == 'DEACTIVATED'.lower():
            # with self.user.lock_n_load:
            #     if len(self.user.plans.len) != 0 and not self.user.plans[-1].isTrial and self.user.plans[-1].expiration < time():
            #         log.info('User is in trial and his trial has expired. Leaving him as he is')
            #         self.user.plans[-1].expiration = time()
            #         self.user.save()
            #     elif len(self.user.plans.len) != 0:
            #         log.info('User is in trial and his trial has expired. Leaving him as he is')
            self.downgrade_user_to_free_plan()
        elif status.lower() == 'DEACTIVATED'.lower():
            self.downgrade_user_to_free_plan()
        elif type_element == 'REACTIVATED'.lower():
            # TODO need to check if this event is triggered when user pays invoice and changes plan at the same time and if the new plan is also inside the event file
            with self.user.lock_n_load:
                if self.user.plans[-1].isTrial and not self.user.plans[-1].expiration:
                    self.user.plans[-1].expiration = time()
                else:
                    self.construct_response('true', '', '', response_code=401)
        elif type_element == 'CLOSED'.lower():
            self.user.delete()
        elif type_element == 'UPCOMING_INVOICE'.lower():
            log.info('Money are coming. Received UPCOMING INVOICE on %s' % str(date.fromtimestamp(time()).isoformat()))

        self.construct_response('true', '', '', response_code=401)

    def process_subscription_cancel_event(self):
        """ processes the subscription cancelling event """

        self.account_identifier = self.fetch_xml_field_and_handle_error(['payload', 'account', 'accountIdentifier'],
                                                                        'No account identifier in the xml')
        if self.account_identifier is None:
            return
        log.info('Looking for user with object id %s(%s)' % (
            str(ObjectId(self.account_identifier)), self.account_identifier))

        self.find_user(ObjectId(self.account_identifier), 'ACCOUNT_NOT_FOUND', '_id')
        if self.user is None:
            return

        self.user.delete()

        self.construct_response('true', 'Account cancellation successful for Fake Co. by Alice',
                                self.account_identifier)

    def construct_response(self, success, message, error_code='UNKNOWN_ERROR', response_code=200):
        """creates the response expected by ibm"""
        result = ParseXml.Element('result')
        success_element = ParseXml.SubElement(result, 'success')
        success_element.text = success
        if message is not None:
            message_element = ParseXml.SubElement(result, 'message')
            message_element.text = message
        identifier_element = ParseXml.SubElement(result, 'account_identifier')
        identifier_element.text = self.account_identifier if self.account_identifier is not None else ' '
        if success == 'false' and error_code is not None:
            error_code_element = ParseXml.SubElement(result, 'error_code')
            error_code_element.text = error_code

        self.xml_response = "<?xml version='1.0' encoding='UTF-8' standalone='yes'?>" + ParseXml.tostring(result)

        self.response_object = Response(self.xml_response)
        self.response_object.content_type = 'text/xml'
        if success == 'true':
            self.response_object.status = 200
        else:
            self.response_object.status = response_code

    def respond(self):
        log.info('Responding to url: ' + self.url_to_answer)
        req = oauth2.Request('GET', self.url_to_answer)
        # Python-oauth2 Request.sign() does not include a timestamp or nonce by default
        req['oauth_timestamp'] = oauth2.Request.make_timestamp()
        req['oauth_nonce'] = oauth2.Request.make_nonce()
        sig_method = oauth2.SignatureMethod_HMAC_SHA1()
        consumer = oauth2.Consumer(config.IBM_CONSUMER_KEY, config.IBM_CONSUMER_SECRET)
        req.sign_request(sig_method, consumer, token=None)
        log.info(req.to_url())
