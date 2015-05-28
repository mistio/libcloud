import urllib
import logging
import openid

# from openid.oidutil import appendArgs
# from openid.cryptutil import randomString
# from openid.fetchers import setDefaultFetcher, Urllib2Fetcher
# from openid.extensions import pape, sreg

from tempfile import mkdtemp
from pyramid.response import Response
from mist.core.helpers import params_from_request
from mist.core.exceptions import RedirectError

from openid.store.filestore import FileOpenIDStore
from openid.consumer.consumer import Consumer

log = logging.getLogger(__name__)
temporary_directory = mkdtemp()
log.info("Created temp dir with path %s" % temporary_directory)


class OpenIdAuthentication:
    def __init__(self, account_identifier, sessions, trust_root, host_url, open_id_url, context_path, immediate,
                 use_sreg=False, use_ax=False):
        if account_identifier is None:
            raise ValueError("Account Identifier is None")
        if sessions is None or type(sessions) is not dict:
            raise TypeError("Sessions is None or not a dict")
        if trust_root is None:
            raise ValueError("Trust root is None")
        if host_url is None:
            raise ValueError("Host url is None")
        self.use_ax = use_ax
        self.open_id_provider_url = open_id_url
        self.dir = file.name
        self.account_identifier = account_identifier
        self.use_sreg = use_sreg
        self.sessions = sessions
        self.trust_root = trust_root
        self.host_url = host_url
        self.return_url = self.host_url + context_path + '?' + urllib.urlencode(
            {'accountIdentifier': self.account_identifier})
        self.immediate = immediate
        self.open_id_store = FileOpenIDStore(temporary_directory)

        if account_identifier not in sessions:
            sessions[account_identifier] = {}
        log.info("Session before new consumer creation is: %s" % str(self.sessions[self.account_identifier]))
        self.open_id_consumer = Consumer(self.sessions[self.account_identifier], self.open_id_store)
        log.info("Session after new consumer creation is: %s" % str(self.sessions[self.account_identifier]))
        log.info("Return url is %s" % self.return_url)

    def normalize_and_discover(self):
        """Process the form submission, initiating OpenID verification.
           throws consumer.DiscoveryFailure.
           It handles the Initiation and Normalization procedures of the OpenID process
        """
        log.info("Visiting url %s for OpenId authentication" % self.open_id_provider_url)

        # visiting the url of the OpenId provider and if it exists retrieving the XRDS document
        if type(self.open_id_provider_url) is unicode:
            request = self.open_id_consumer.begin(self.open_id_provider_url)
        else:
            request = self.open_id_consumer.begin(unicode(self.open_id_provider_url, errors='ignore'))

        if request is None:
            # msg = 'No OpenID services found for <code>%s</code>' % (
            #     cgi.escape(openid_url),)
            # self.render(msg, css_class='error', form_contents=openid_url)
            return None
        else:
            # Then, ask the library to begin the authorization.
            # Here we find out the identity server that will verify the
            # user's identity, and get a token that allows us to
            # communicate securely with the identity server.
            # The request object returned will be used to add extension arguments to the request
            # like sreg and ax.

            if request is None:
                log.info("Request received for url %s id None" % self.open_id_provider_url)
                raise TypeError("Request received from open id provider is None")
            else:
                log.info("Retrieved request from OpenID provider: \n%s" % str(request.__dict__))

                # if use_sreg:
                #     self.requestRegistrationData(request)
                #
                # if use_pape:
                #     self.requestPAPEDetails(request)

                log.info("ShouldRedirect is %s" % str(request.shouldSendRedirect()))
                if request.shouldSendRedirect():
                    redirect_url = request.redirectURL(self.trust_root, self.return_url, self.immediate)
                    log.info("OpenID Provider %s requested a redirect and the url is %s" % (
                        self.open_id_provider_url, redirect_url))
                    # self.send_response(302)
                    # self.send_header('Location', redirect_url)
                    # self.writeUserHeader()
                    # self.end_headers()
                    log.info("Sessions before redirecting is: %s" % str(self.sessions))
                    raise RedirectError(redirect_url)
                else:
                    log.info("OpenID Provider %s requested a POST" % self.open_id_provider_url)

                    if self.immediate and self.return_url is None:
                        raise ValueError("Immediate is True however self.return_url is None")

                    log.info("urls passed to markup are %s and %s" % (self.trust_root, self.return_url))
                    form_html = request.htmlMarkup(self.trust_root,
                                                   self.return_url,
                                                   self.immediate,
                                                   form_tag_attrs={'id': 'openid_message'}
                                                   )
                    log.info('Markup produced is: %s' % form_html)
                    log.info("Sessions before responding is: %s" % str(self.sessions))
                    return Response(form_html)

                    # this is for testing reasons and will load the post page but without the autoload function

                    # form_html_without_load = "".join(form_html.split('onload="document.forms[0].submit();"', 1))
                    # log.info("POST redirect html markup without auto load is: %s" % html_without_on_load)
                    # return Response(form_html_without_load)

    def process_redirect(self, request):
        """Handle the redirect from the OpenID server.
        """
        log.info('Handling redirect for account identifier %s' % self.account_identifier)
        oidconsumer = self.open_id_consumer

        # Ask the library to check the response that the server sent
        # us.  Status is a code indicating the response type. info is
        # either None or a string containing more information about
        # the return type.
        query_dict = params_from_request(request)
        log.info('Query dict is %s' % str(query_dict))
        info = oidconsumer.complete(query_dict, self.return_url)
        log.info('Received info from OpenId provider %s' % str(info))

        # sreg_resp = None
        # pape_resp = None
        display_identifier = info.getDisplayIdentifier()

        if info.status == openid.consumer.consumer.FAILURE and display_identifier:
            # In the case of failure, if info is non-None, it is the
            # URL that we were verifying. We include it in the error
            # message to help the user figure out what happened.
            raise BadRequestError("Verification of url %s failed" % url)
        elif info.status == openid.consumer.consumer.SUCCESS:
            # Success means that the transaction completed without
            # error. If info is None, it means that the user cancelled
            # the verification.
            # This is a successful verification attempt. If this
            # was a real application, we would do our login,
            # comment posting, etc. here.
            # fmt = "You have successfully verified %s as your identity."
            # message = fmt % (cgi.escape(display_identifier),)
            log.info("Person with identifier %s has been identified" % display_identifier)
            # sreg_resp = sreg.SRegResponse.fromSuccessResponse(info)
            # pape_resp = pape.Response.fromSuccessResponse(info)
            if info.endpoint.canonicalID:
                # You should authorize i-name users by their canonicalID,
                # rather than their more human-friendly identifiers.  That
                # way their account with you is not compromised if their
                # i-name registration expires and is bought by someone else.
                # message += ("  This is an i-name, and its persistent ID is %s"
                #             % (cgi.escape(info.endpoint.canonicalID),))
                log.info("Success with canonical Id %s" % info.endpoint.canonicalID)
                log.info("Session object is %s" % str(self.sessions[self.account_identifier]))
                # login in views 687
        elif info.status == openid.consumer.consumer.CANCEL:
            # cancelled
            log.info('Verification cancelled')
            raise RedirectError('/')
            # elif info.status == openid.consumer.consumer.SETUP_NEEDED:
            # if info.setup_url:
            #     message = '<a href=%s>Setup needed</a>' % (
            #         quoteattr(info.setup_url),)
            # else:
            # This means auth didn't succeed, but you're welcome to try
            # non-immediate mode.
            # message = 'Setup needed'
        else:
            # Either we don't understand the code or there is no
            # openid_url included with the error. Give a generic
            # failure message. The library should supply debug
            # information in a log.
            raise BadRequestError('Verification failed.')

            # self.render(message, css_class, display_identifier,
            #             sreg_data=sreg_resp, pape_data=pape_resp)

            # def requestRegistrationData(self, request):
            #     sreg_request = sreg.SRegRequest(
            #         required=['nickname'], optional=['fullname', 'email'])
            #     request.addExtension(sreg_request)
            #
            #
            # auth_req = consumer.begin('http://example.com/joe')
            #
            # from openid.extensions import sreg
            #
            # def bla:
            #     if sreg.supportsSreg(auth_req.endpoint):
            #         sreg_request = sreg.SRegRequest(required=['nickname','email'])
            #         auth_req.addExtension(sreg_request)
            #     else:
            #         maybe AX, maybe something else...
            # print "bla"
