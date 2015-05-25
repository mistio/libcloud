import logging

# from Cookie import SimpleCookie
# import cgi
# import urlparse
# import cgitb
# import sys
#
# from openid.oidutil import appendArgs
# from openid.cryptutil import randomString
# from openid.fetchers import setDefaultFetcher, Urllib2Fetcher
# from openid.extensions import pape, sreg

from tempfile import mkdtemp
from pyramid.response import Response
from mist.core.exceptions import RedirectError

from openid.store.filestore import FileOpenIDStore
from openid.consumer.consumer import Consumer

log = logging.getLogger(__name__)
temporary_directory = mkdtemp()
log.info("Created temp dir with path %s" % temporary_directory)


class OpenIdAuthentication:
    def __init__(self, account_identifier, sessions, trust_root, base_url, open_id_url, immediate,
                 use_sreg=False, use_ax=False):
        if account_identifier is None:
            raise TypeError("Account Identifier is None")
        if sessions is None or type(sessions) is not dict:
            raise TypeError("Sessions is None or not a dict")
        if trust_root is None:
            raise TypeError("Trust root is None")
        if base_url is None:
            raise TypeError("Base url is None")
        log.info("Base url is %s and trust root is %s" % (base_url, trust_root))
        self.use_ax = use_ax
        self.open_id_provider_url = open_id_url
        self.dir = file.name
        self.account_identifier = account_identifier
        self.use_sreg = use_sreg
        self.sessions = sessions
        self.trust_root = trust_root
        self.base_url = base_url
        self.success_url = "/open_id_login/%s/success/" % str(account_identifier)
        self.return_url = self.base_url + self.success_url
        self.immediate = immediate
        # creating the temporary directory for open id filestore to function
        self.open_id_store = FileOpenIDStore(temporary_directory)

        if account_identifier not in sessions:
            sessions[account_identifier] = {}

    def normalize_and_discover(self):
        """Process the form submission, initiating OpenID verification.
           throws consumer.DiscoveryFailure.
           It handles the Initiation and Normalization procedures of the OpenID process
        """
        # use_sreg = 'use_sreg' in self.query
        # use_pape = 'use_pape' in self.query
        # use_stateless = 'use_stateless' in self.query

        log.info("Visiting url %s for OpenId authentication" % self.open_id_provider_url)
        log.info("Session before new consumer creation is: %s" % str(self.sessions[self.account_identifier]))

        open_id_consumer = Consumer(self.sessions[self.account_identifier], self.open_id_store)

        log.info("Session after new consumer creation is: %s" % str(self.sessions[self.account_identifier]))

        # visiting the url of the OpenId provider and if it exists retrieving the XRDS document
        if type(self.open_id_provider_url) is unicode:
            request = open_id_consumer.begin(self.open_id_provider_url)
        else:
            request = open_id_consumer.begin(unicode(self.open_id_provider_url, errors='ignore'))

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
                    return Response(form_html)

                    # this is for testing reasons and will load the post page but without the autoload function

                    # form_html_without_load = "".join(form_html.split('onload="document.forms[0].submit();"', 1))
                    # log.info("POST redirect html markup without auto load is: %s" % html_without_on_load)
                    # return Response(form_html_without_load)

                    # def doProcess(self):
                    #     """Handle the redirect from the OpenID server.
                    #     """
                    #     oidconsumer = self.getConsumer()
                    #
                    #     # Ask the library to check the response that the server sent
                    #     # us.  Status is a code indicating the response type. info is
                    #     # either None or a string containing more information about
                    #     # the return type.
                    #     url = 'http://'+self.headers.get('Host')+self.path
                    #     info = oidconsumer.complete(self.query, url)
                    #
                    #     sreg_resp = None
                    #     pape_resp = None
                    #     css_class = 'error'
                    #     display_identifier = info.getDisplayIdentifier()
                    #
                    #     if info.status == consumer.FAILURE and display_identifier:
                    #         # In the case of failure, if info is non-None, it is the
                    #         # URL that we were verifying. We include it in the error
                    #         # message to help the user figure out what happened.
                    #         fmt = "Verification of %s failed: %s"
                    #         message = fmt % (cgi.escape(display_identifier),
                    #                          info.message)
                    #     elif info.status == consumer.SUCCESS:
                    #         # Success means that the transaction completed without
                    #         # error. If info is None, it means that the user cancelled
                    #         # the verification.
                    #         css_class = 'alert'
                    #
                    #         # This is a successful verification attempt. If this
                    #         # was a real application, we would do our login,
                    #         # comment posting, etc. here.
                    #         fmt = "You have successfully verified %s as your identity."
                    #         message = fmt % (cgi.escape(display_identifier),)
                    #         sreg_resp = sreg.SRegResponse.fromSuccessResponse(info)
                    #         pape_resp = pape.Response.fromSuccessResponse(info)
                    #         if info.endpoint.canonicalID:
                    #             # You should authorize i-name users by their canonicalID,
                    #             # rather than their more human-friendly identifiers.  That
                    #             # way their account with you is not compromised if their
                    #             # i-name registration expires and is bought by someone else.
                    #             message += ("  This is an i-name, and its persistent ID is %s"
                    #                         % (cgi.escape(info.endpoint.canonicalID),))
                    #     elif info.status == consumer.CANCEL:
                    #         # cancelled
                    #         message = 'Verification cancelled'
                    #     elif info.status == consumer.SETUP_NEEDED:
                    #         if info.setup_url:
                    #             message = '<a href=%s>Setup needed</a>' % (
                    #                 quoteattr(info.setup_url),)
                    #         else:
                    #             # This means auth didn't succeed, but you're welcome to try
                    #             # non-immediate mode.
                    #             message = 'Setup needed'
                    #     else:
                    #         # Either we don't understand the code or there is no
                    #         # openid_url included with the error. Give a generic
                    #         # failure message. The library should supply debug
                    #         # information in a log.
                    #         message = 'Verification failed.'
                    #
                    #     self.render(message, css_class, display_identifier,
                    #                 sreg_data=sreg_resp, pape_data=pape_resp)
                    #
                    # def requestRegistrationData(self, request):
                    #     sreg_request = sreg.SRegRequest(
                    #         required=['nickname'], optional=['fullname', 'email'])
                    #     request.addExtension(sreg_request)
                    #
                    #
                    # auth_req = consumer.begin('http://example.com/joe')

                    # from openid.extensions import sreg
                    #
                    # def bla:
                    #     if sreg.supportsSreg(auth_req.endpoint):
                    #         sreg_request = sreg.SRegRequest(required=['nickname','email'])
                    #         auth_req.addExtension(sreg_request)
                    #     else:
                    #         maybe AX, maybe something else...
                    # print "bla"
