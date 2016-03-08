from urllib2 import HTTPError

from mist.core.auth.methods import user_from_email
from mist.core.auth.methods import user_from_request

from social.exceptions import AuthForbidden
from social.exceptions import AuthException

from mist.core.exceptions import RedirectError
from mist.core.exceptions import UserNotFoundError
from mist.core.exceptions import UserUnauthorizedError

import logging

log = logging.getLogger(__name__)


def get_user_info(backend, details, *args, **kwargs):
    """
    This function will try to extract as much information as possible from the
    response of the authentication provider
    """
    provider = backend.name
    log.info('Access token is %s for '
             'provider %s' % (kwargs['response']['access_token'], provider))

    if isinstance(provider, unicode):
        provider = provider.encode('ascii', 'ignore')

    return_dict = {}
    if provider == 'github':
        access_token = kwargs['response']['access_token']
        try:
            # first get all of the user's emails
            emails = backend._user_data(access_token, '/emails')
        except (HTTPError, ValueError, TypeError) as e:
            log.info('Could not get the emails of the github user. Error is %s'
                     % repr(e))
            emails = []

        verified_emails = []
        # then get the list of the verified emails and make sure that the
        # primary emails are put in the beginning of the list
        while len(emails) > 0:
            email = emails.pop()
            if isinstance(email, dict):
                if email.get('verified'):
                    email_address = email['email'].encode('ascii', 'ignore')
                    if email.get('primary'):
                        verified_emails.insert(0, email_address)
                    else:
                        verified_emails.append(email_address)

        return_dict.update({'verified_emails': verified_emails})
        names = kwargs['response'].get('name', '').split(' ', 1)
        return_dict.update({'first_name': names[0],
                            'last_name': names[1] if len(names) > 1 else '',
                            'company': kwargs['response'].get('company', ''),
                            'github_url': kwargs['response'].get('html_url', '')
                            })
    else:
        # Currently authenticating via google means that the user's email is
        # verified
        if 'email' not in details:
            raise AuthForbidden("No email returned by the provider")
        verified_emails = [details.get('email').encode('ascii', 'ignore')
                           if isinstance(details.get('email'), unicode)
                           else details.get('email')]
        first_name = str(kwargs.get('response', {}).get('name', {}).get('givenName', ''))
        last_name = str(kwargs.get('response', {}).get('name', {}).get('familyName', ''))
        g_plus_url = str(kwargs.get('response', {}).get('url', ''))
        return_dict.update({
            'verified_emails': verified_emails,
            'first_name': first_name,
            'last_name': last_name,
            'company': '',
            'g_plus_url': g_plus_url
        })
    # this is done to prevent duplicate emails being passed on to the rest of
    # the pipeline
    log.info('Details fetched for the user are the following: %s' % return_dict)
    return return_dict


def auth_allowed(backend, verified_emails, request=None, *args, **kwargs):
    log.info('Checking if authentication is allowed for user with email one of'
             ' these %s' % verified_emails)
    if not request:
        raise AuthException('Request not present in the pipeline args')
    try:
        user = user_from_request(request)
    # except UserUnauthorizedError:
    except:
        pass
    else:
        if user is not None:
            raise RedirectError('/')

    if verified_emails is not None and len(verified_emails) > 0:
        # Search in the database for user based on the verified emails
        for email in verified_emails:
            try:
                log.info('Looking for user with email %s' % email)
                user = user_from_email(email)
                log.info('User with email %s has been found' % user.email)
                return {
                    'user': user
                }
            except UserNotFoundError:
                pass
        log.info('User with one of %s has not been found' % verified_emails)

    return {
        'user': None
    }


def login_required(request):
    return getattr(request, 'user', None) is not None
