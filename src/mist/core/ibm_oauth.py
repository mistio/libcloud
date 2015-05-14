import logging
import requests
import oauth2

from enum import Enum
from time import time
from mist.core.model import User

import xml.etree.ElementTree as xml

consumer_key = 'Dummy'
consumer_secret = 'secret'
request_url = "https://www.appdirect.com/AppDirect/rest/api/events/dummyChange"

# import random
# import jwt
#
# from mist.core import config
#
# from mist.core.exceptions import BadRequestError
# from mist.core.exceptions import UnauthorizedError
# from mist.core.exceptions import RequiredParameterMissingError

# TODO
# Can I reliably identify an AppDirect user with a user email address?
# No. Email addresses are not always reliable because users can update them. Instead, use OpenID URLs to identify users in AppDirect and map them to users in your app.

# TODO
# The user who creates a subscription for my app has a special role and cannot be removed. What should my app do when receiving a User Unassignment event targeting that user?
# Your app should return a result XML with success=false and errorCode=UNAUTHORIZED along with a message explaining the situation.  It should not crash or return 404/5XX HTTP error codes.

# TODO
# My app occasionally receives notifications from AppDirect for "dummy" events with tokens like dummyOrder, dummyAssign, etc. Is this normal?
# Yes. We have an automated test process that periodically sends these messages to app endpoints to verify they are up and running. When you receive such an event notification (or a notification for a event that has a STATELESS flag in its XML), please return a valid result XML (with success=true). You don't have to do anything else on your end.

# TODO
# add a field in the user that tells if the user is a customer from ibm to make sure that he is not able to manage subscription from
# inside mist.io but he is redirected to ibm's marketplace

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


class IbmAccountManagement(object):
    # set the necessary urls and start the account management process
    def __init__(self, url):
        if url is None:
            log.error("No url provided when creating new IbmAccountManagement object")
        self.url_to_visit_event_xml = url
        self.url_to_answer = ""
        self.fetch_event_file()
        self.account_identifier = None
        self.open_id_url = None
        self.email = None

    def fetch_event_file(self):
        log.info("Fetching xml event file from url " + self.url_to_visit_event_xml)
        # resp = requests.get(url)
        # log.info("Response received is: " + resp.text)
        # xml_string_payload = resp.text

        # Create your consumer with the proper key/secret.
        consumer = oauth2.Consumer(consumer_key, consumer_secret)

        # Create our client.
        client = oauth2.Client(consumer)

        # The OAuth Client request works just like httplib2 for the most part.
        resp, content = client.request(self.url_to_visit_event_xml)
        print resp
        print content
        log.info("Fetched the response: " + resp)
        log.info("Fetched content: " + content)
        # after it is tested it will continue to the parse_event_file method

    def parse_event_file(self, xml_file_contents):
        """gets the xml file retrieved from ibm and processes it"""
        root = xml.fromstring(xml_file_contents)
        if not root.tag == 'Event' and not root.tag == 'event':
            return self.formulate_response('false', 'No event type in the xml', 'the Dude')
        else:
            type_element = root.find('type')
            if type_element is None:
                return self.formulate_response('false', 'No type for event', 'no account identifier')
            event_type = type_element.text
            if event_type is None:
                return self.formulate_response('false', 'No type for event', 'no account identifier')
            if event_type == 'SUBSCRIPTION_ORDER' or event_type == 'SUBSCRIPTION_CHANGE' \
                    or event_type == 'SUBSCRIPTION_CANCEL':
                return self.get_creator_and_proceed(event_type, root)
            elif event_type == 'SUBSCRIPTION_NOTICE':
                return self.process_subscription_notice_event(root)
            else:
                return self.formulate_response('false', 'unknown event type', 'INVALID_RESPONSE')

    def get_creator_and_proceed(self, event_type, xml_fragment):
        """retrieves the creator of the event and sends the file for further processing"""
        creator_element = xml_fragment.find('creator')
        if creator_element is None:
            return self.formulate_response('false', 'No creator field in the xml', 'no account identifier')

        email_element = creator_element.find('email')
        if email_element is None:
            return self.formulate_response('false', 'No email in the creator part of the xml', 'no account identifier')
        email = email_element.text
        if email is None:
            return self.formulate_response('false', 'No email in the creator part of the xml', 'no account identifier')

        open_id_element = creator_element.find('openId')
        if open_id_element is None:
            return self.formulate_response('false', 'No open id url in the creator part of the xml',
                                           'no account identifier')
        open_id = open_id_element.text
        if open_id is None:
            return self.formulate_response('false', 'No open id url in the creator part of the xml',
                                           'no account identifier')
        print(open_id)

        # TODO
        # verify open id before proceeding

        if event_type == 'SUBSCRIPTION_ORDER':
            return self.process_subscription_order_event(xml_fragment)
        elif event_type == 'SUBSCRIPTION_CHANGE':
            return self.process_subscription_change_event(xml_fragment)
        elif event_type == 'SUBSCRIPTION_CANCEL':
            return self.process_subscription_cancel_event(xml_fragment)

    def create_user(self, first_name, last_name, email):
        """will try to create the user. if the user already exists an error will be returned"""
        print "Trying to create user"
        user = User.get_from_email(email)
        if user is None:
            log.info("There is no user with email %s.Creating a new one!" % email)
        else:
            log.error("There is an existing user with email %s in the db. Aborting operation!" % email)
            return self.formulate_response('false', 'unknown event type', 'no account identifier'
                                           , 'USER_ALREADY_EXISTS')

        if type(email) != 'str' or email.find('@') == -1:
            return self.formulate_response('false', 'Email supplied is not correct', None)

        host, domain = email.split('@', 1)

        log.info("Creating user with first name: %s, last name: %s, email: %s", )

        user = User()
        user.first_name = first_name
        user.last_name = last_name
        user.email = "%s@%s" % (host, domain)
        user.status = "confirmed"
        user.registration_date = time()
        user.create()
        self.account_identifier = email

    def find_user(self, email, error_code):  # USER_NOT_FOUND in cancel ACCOUNT_NOT_FOUND everywhere else
        """ will try to fetch the user. if the user does not exist an error will be returned """
        print "Searching for user"
        user = User.get_from_email(email)
        if user is None:
            log.error("Could not find user with email %s in the database" % email)
            return self.formulate_response('false', 'unknown event type', email, error_code)

    def process_subscription_order_event(self, xml_fragment):
        """ processes an xml file for a new subscription order """
        payload_element = xml_fragment.find('payload')
        if payload_element is None:
            return self.formulate_response('false', 'No payload element in the xml', self.account_identifier)

        order_element = payload_element.find('order')
        if order_element is None:
            return self.formulate_response('false', 'No order element in the xml', 'no account identifier')

        edition_element = order_element.find('editionCode')
        if edition_element is None:
            return self.formulate_response('false', 'No edition in the xml', 'no account identifier')
        edition = edition_element.text
        if edition is None:
            return self.formulate_response('false', 'No edition in the xml', 'no account identifier')
        print edition

        quantity_element = order_element.find('item').find('quantity')
        if quantity_element is None:
            return self.formulate_response('false', 'No quantity in the xml', 'no account identifier')
        quantity = quantity_element.text
        if quantity is None:
            return self.formulate_response('false', 'No quantity in the xml', 'no account identifier')
        print quantity

        unit_element = order_element.find('item').find('unit')
        if unit_element is None:
            return self.formulate_response('false', 'No unit in the xml', 'no account identifier')
        unit = unit_element.text
        if unit is None:
            return self.formulate_response('false', 'No unit in the xml', 'no account identifier')
        print unit

        # create a new account for the user
        # create a good password if everything is valid until now

        return self.formulate_response('true', 'Account creation successful for Fake Co. by Alice',
                                       'new account identifier')

    def process_subscription_cancel_event(self, xml_fragment):
        """ processes the subscription cancelling event """
        payload_element = xml_fragment.find('payload')
        if payload_element is None:
            return self.formulate_response('false', 'No payload element in the xml', 'no account identifier')

        account_identifier_element = payload_element.find('account')
        if account_identifier_element is None:
            return self.formulate_response('false', 'No account in the xml', 'no account identifier')
        account_identifier_element = account_identifier_element.find('accountIdentifier')
        if account_identifier_element is None:
            return self.formulate_response('false', 'No account identifier in the xml', 'no account identifier')
        account_identifier = account_identifier_element.text
        if account_identifier is None:
            return self.formulate_response('false', 'No account identifier in the xml', 'no account identifier')
        print(account_identifier)

        return self.formulate_response('true', 'Account creation successful for Fake Co. by Alice', account_identifier)

    def process_subscription_change_event(self, xml_fragment):
        """ processes the subscription change event """
        payload_element = xml_fragment.find('payload')
        if payload_element is None:
            return self.formulate_response('false', 'No payload element in the xml', 'no account identifier')

        account_identifier_element = payload_element.find('account')
        if account_identifier_element is None:
            return self.formulate_response('false', 'No account in the xml', 'no account identifier')
        account_identifier_element = account_identifier_element.find('accountIdentifier')
        if account_identifier_element is None:
            return self.formulate_response('false', 'No account identifier in the xml', 'no account identifier')
        account_identifier = account_identifier_element.text
        if account_identifier is None:
            return self.formulate_response('false', 'No account identifier in the xml', 'no account identifier')
        print(account_identifier)

        order_element = payload_element.find('order')
        if order_element is None:
            return self.formulate_response('false', 'No order element in the xml', 'no account identifier')

        edition_element = order_element.find('editionCode')
        if edition_element is None:
            return self.formulate_response('false', 'No edition in the xml', 'no account identifier')
        edition = edition_element.text
        if edition is None:
            return self.formulate_response('false', 'No edition in the xml', 'no account identifier')
        print edition

        quantity_element = order_element.find('item').find('quantity')
        if quantity_element is None:
            return self.formulate_response('false', 'No quantity in the xml', 'no account identifier')
        quantity = quantity_element.text
        if quantity is None:
            return self.formulate_response('false', 'No quantity in the xml', 'no account identifier')
        print quantity

        unit_element = order_element.find('item').find('unit')
        if unit_element is None:
            return self.formulate_response('false', 'No unit in the xml', 'no account identifier')
        unit = unit_element.text
        if unit is None:
            return self.formulate_response('false', 'No unit in the xml', 'no account identifier')
        print unit

        return self.formulate_response('true', 'Account creation successful for Fake Co. by Alice', account_identifier)

    def process_subscription_notice_event(self, xml_fragment):
        """ processes the periodic subscription event """
        payload_element = xml_fragment.find('payload')
        if payload_element is None:
            return self.formulate_response('false', 'No payload element in the xml', 'no account identifier')

        account_identifier_element = payload_element.find('account')
        if account_identifier_element is None:
            return self.formulate_response('false', 'No account in the xml', 'no account identifier')
        account_identifier_element = account_identifier_element.find('accountIdentifier')
        if account_identifier_element is None:
            return self.formulate_response('false', 'No account identifier in the xml', 'no account identifier')
        account_identifier = account_identifier_element.text
        if account_identifier is None:
            return self.formulate_response('false', 'No account identifier in the xml', 'no account identifier')
        print(account_identifier)

        status_element = payload_element.find('status')
        if status_element is None:
            return self.formulate_response('false', 'No status in the xml', 'no account identifier')
        status = status_element.text
        if status is None:
            return self.formulate_response('false', 'No status in the xml', 'no account identifier')
        print(account_identifier)

        type_element = xml_fragment.find('type')
        if type_element is None:
            return self.formulate_response('false', 'No type in the xml', 'no account identifier')
        type_text = type_element.text
        if type_text is None:
            return self.formulate_response('false', 'No type in the xml', 'no account identifier')
        print type_text

        return self.formulate_response('true', '', account_identifier)

    def formulate_response(self, success, message, error_code='UNKNOWN_ERROR'):
        """creates the response expected by ibm"""
        result = xml.Element('result')
        success_element = xml.SubElement(result, 'success')
        success_element.text = success
        message_element = xml.SubElement(result, 'message')
        message_element.text = message
        identifier_element = xml.SubElement(result, 'account_identifier')
        identifier_element.text = self.account_identifier if self.account_identifier is not None else "no account identifier"
        if success == 'false' and error_code is not None:
            error_code_element = xml.SubElement(result, 'error_code')
            error_code_element.text = error_code

        xml_response = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' + xml.tostring(result)

        req = oauth2.Request("GET", request_url)
        # Python-oauth22 Request.sign() does not include a timestamp or nonce by default
        req['oauth_timestamp'] = oauth2.Request.make_timestamp()
        req['oauth_nonce'] = oauth2.Request.make_nonce()
        sig_method = oauth2.SignatureMethod_HMAC_SHA1()
        consumer = oauth2.Consumer(consumer_key, consumer_secret)
        req.sign_request(sig_method, consumer, token=None)
        print req.to_url()

        return xml_response


# def test_file_parser(file_name):
# with open(file_name, 'r') as my_file:
# data = my_file.read().replace('\n', '')
# print IbmAccountManagement.parse_event_file(data)
#
#
# def do_multiple_tests():
#     test_file_parser('./subscription_order_event.xml')
#     print "\n"
#     test_file_parser('./subscription_cancel_event.xml')
#     print "\n"
#     test_file_parser('./subscription_change_event.xml')
#     print "\n"
#     test_file_parser('./subscription_notice_event.xml')
