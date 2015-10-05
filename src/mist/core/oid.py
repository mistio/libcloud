import urllib
import logging
import openid

from time import time
from pyramid.response import Response
from mist.core.helpers import params_from_request, log_event, ip_from_request

from openid.consumer.consumer import Consumer
from openid.store.filestore import FileOpenIDStore
from mist.core.exceptions import RedirectError, OpenIdServiceNotFoundError, OpenIdFaillure

log = logging.getLogger(__name__)

class OpenIdAuthentication(object):
    def __init__(self, account_identifier, trust_root, host_url,
                 context_path, open_id_url, temporary_directory,
                 immediate, sessions={},
                 use_sreg=False, use_ax=False, use_pape=False):
        if account_identifier is None:
            raise ValueError("Account Identifier is None")
        if sessions is None or type(sessions) is not dict:
            raise TypeError("Sessions is None or not a dict")
        if trust_root is None:
            raise ValueError("Trust root is None")
        if host_url is None:
            raise ValueError("Host url is None")
        self.open_id_provider_url = open_id_url
        self.dir = file.name
        self.account_identifier = account_identifier
        self.use_sreg = use_sreg
        self.use_ax = use_ax
        self.use_pape = use_pape
        self.sessions = sessions
        self.trust_root = trust_root
        self.host_url = host_url
        self.creation_time = time()
        self.return_url = self.host_url + context_path + '?' + urllib.urlencode(
            {'accountIdentifier': self.account_identifier})
        self.immediate = immediate
        self.open_id_store = FileOpenIDStore(temporary_directory)

        if account_identifier not in sessions:
            sessions[account_identifier] = {}
        self.open_id_consumer = Consumer(self.sessions[self.account_identifier],
                                         self.open_id_store)

    def normalize_and_discover(self):
        """
            It handles the Initiation and Normalization procedures of the
            OpenID process
            throws consumer.DiscoveryFailure.
        """
        log.info("Visiting OpenId identity server for url %s",
                 self.open_id_provider_url)

        # Visiting the url of the OpenId identity server and if it exists
        # retrieving the XRDS document
        if type(self.open_id_provider_url) is unicode:
            request = self.open_id_consumer.begin(self.open_id_provider_url)
        else:
            request = self.open_id_consumer.begin(unicode(self.open_id_provider_url,
                                                          errors='ignore'))

        if request is None:
            raise OpenIdServiceNotFoundError
        else:
            # Then, ask the library to begin the authorization. Here we find out
            # the identity server that will verify the user's identity, and get
            # a token that allows us to communicate securely with the identity server.
            # The request object returned will be used to add extension arguments
            # to the request like sreg, ax or pape.

            if request is None:
                log.info("Response from OpenId identity server is None for url %s",
                         self.open_id_provider_url)
                raise TypeError("Request received from open id provider is None")
            else:
                log.info("Retrieved response from OpenID identity server: \n%s",
                         str(request.__dict__))
                log.info('Return url is %s' % self.return_url)
                # if self.use_sreg:
                #     self.requestRegistrationData(request)
                # if self.use_pape:
                #     self.requestPAPEDetails(request)
                # if self.use_ax:
                #     self.requestAXDetails(request)

                if request.shouldSendRedirect():
                    redirect_url = request.redirectURL(self.trust_root,
                                                       self.return_url,
                                                       self.immediate)
                    log.info("OpenID Provider requested a redirect to %s",
                             redirect_url)
                    raise RedirectError(redirect_url)
                else:
                    log.info("OpenID Provider requested a POST")

                    if self.immediate and self.return_url is None:
                        raise ValueError("Immediate is True however self.return_url is None")

                    form_html = request.htmlMarkup(self.trust_root,
                                                   self.return_url,
                                                   self.immediate,
                                                   form_tag_attrs={'id': 'openid_message'}
                                                   )
                    # this is for testing reasons and will load the post page
                    # but without the autoload function
                    # so that the POST form generated can be inspected

                    # form_html_without_load = "".join(form_html.split('onload="document.forms[0].submit();"', 1))

                    log.debug('Markup produced is: %s' % form_html)

                    return Response(form_html)

    def process_redirect(self, user, request):
        """
            Handle the redirect from the OpenID server.
        """
        log.info('Handling redirect for account identifier %s' % self.account_identifier)
        oidconsumer = self.open_id_consumer

        params = params_from_request(request)

        if 'openid.response_nonce' not in params:
            raise RequiredParameterMissingError("No nonce passed")
        oid_nonce = params['openid.response_nonce']
        log.info('Open id response nonce is %s' % oid_nonce)

        # Library checks the response that the server sent us. Status is a code
        # indicating the response type info is either None or a string
        # containing more information about the response type.
        query_dict = params_from_request(request)
        response = oidconsumer.complete(query_dict, self.return_url)

        # TODO add sreg, ax and pape stuff to the class
        # sreg_resp = None
        # pape_resp = None

        display_identifier = response.getDisplayIdentifier()

        if response.status == openid.consumer.consumer.FAILURE and display_identifier:
            raise OpenIdFaillure
        elif response.status == openid.consumer.consumer.SUCCESS:
            # Success means that the transaction completed without error.
            # If info is None, it means that the user cancelled the verification.
            log.info("Person with OpenId %s and email %s has been identified successfully",
                     display_identifier, user.email)

            session = request.environ['beaker.session']
            session.invalidate()
            session['email'] = user.email
            session['from_ibm'] = True
            session.save()
            with user.lock_n_load():
                user.last_login = time()
                user.user_agent = request.user_agent
                user.save()

            log.info('Session of identified user is: %s', str(session))
            log.info('Cookies after identifying user are: %s', str(request.cookies))

            log_event(email=session['email'],
                      request_method=request.method,
                      request_path=request.path,
                      request_ip=ip_from_request(request),
                      user_agent=request.user_agent,
                      event_type='request',
                      action='login',
                      provider='Open Id',
                      error='')
            # sreg_resp = sreg.SRegResponse.fromSuccessResponse(info)
            # pape_resp = pape.Response.fromSuccessResponse(info)

            if response.endpoint.canonicalID:
                # If user has a canonical id it is better to use that to authenticate him
                # for now ibm users don't seem to have that
                log.info("Success with canonical Id %s"
                         % response.endpoint.canonicalID)

            raise RedirectError('/')
        elif response.status == openid.consumer.consumer.CANCEL:
            # Open id procedure cancelled
            log.info('Verification cancelled')
            raise RedirectError('/')
        else:
            # Either we don't understand the code or there is no openid_url
            # included with the error. The library should
            # supply debug information in a log.
            log.info('Response is: %s' % str(response))
            raise BadRequestError('Verification failed.')

    # def request_registration_data(self, request):
    #     """ Will be used to get sreg data
    #     Eventually
    #     """
    #     if sreg.supportsSreg(request.endpoint):
    #         sreg_request = sreg.SRegRequest(required=['nickname'],
    #                                         optional=['fullname', 'email'])
    #         request.addExtension(sreg_request)
    #     else:
    #         raise SREGNotSupportedError

    # def request_PAPE_details(self, request):
    #     if pape.supportsPape(request.endpoint):
    #         pape_request = pape.Request([pape.AUTH_PHISHING_RESISTANT])
    #         request.addExtension(pape_request)
    #     else:
    #         raise PAPENotSupportedError

    # def request_AX_details():
