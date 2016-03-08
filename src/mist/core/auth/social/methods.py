from urllib2 import HTTPError

from social.exceptions import AuthForbidden

import logging

log = logging.getLogger(__name__)


def get_user_info(backend, details, *args, **kwargs):
    """
    This function will try to extract as much information as possible from the
    response of the authentication provider
    """
    # import ipdb
    # ipdb.set_trace()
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
            # emails = backend._user_data(access_token, '/emails')
            emails = [{'email': 'pavlos.tzianos@gmail.com', 'verified': True, 'primary': False}, {'email': 'pauloculto@hotmail.com', 'verified': True, 'primary': 'True'}, {'email': 'pa'}]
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

