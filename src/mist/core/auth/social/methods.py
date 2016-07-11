from time import time
from urllib2 import HTTPError
from mongoengine import DoesNotExist

from mist.core import config

from mist.core.helpers import log_event

from mist.core.helpers import ip_from_request

from mist.core.auth.methods import user_from_request
from mist.core.auth.methods import session_from_request
from mist.core.auth.methods import reissue_cookie_session

from mist.core.exceptions import UserUnauthorizedError
from mist.core.exceptions import RedirectError
from mist.core.exceptions import NotFoundError

from social.exceptions import AuthForbidden
from social.exceptions import AuthException
from social.exceptions import NotAllowedToDisconnect
from social.exceptions import MissingBackend

from social.backends.google import GoogleOAuth2
from social.backends.github import GithubOAuth2

from mist.core.auth.social.backends.intralot import IntralotOAuth2

from mist.core.user.models import Team, User, Organization

import logging

log = logging.getLogger(__name__)


def fix_unicode_or_none(s):
    if s is None:
        return ''
    if isinstance(s, unicode):
        return s.encode('ascii', 'ignore').lower()
    if not isinstance(s, str):
        return str(s)
    return s.lower()


def get_user_info(backend, details, *args, **kwargs):
    """
    This function will try to extract as much information as possible from the
    response of the authentication provider
    """
    provider = fix_unicode_or_none(backend.name)
    log.info('Access token is %s for '
             'provider %s' % (kwargs['response']['access_token'], provider))
    return_dict = {}
    if backend.name == GithubOAuth2.name:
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
                    email_address = fix_unicode_or_none(email['email'])
                    if email.get('primary'):
                        verified_emails.insert(0, email_address)
                    else:
                        verified_emails.append(email_address)

        if len(verified_emails) == 0:
            raise NotFoundError('User has no verified emails in his Github '
                                'account')

        return_dict.update({'verified_emails': verified_emails})
        names = fix_unicode_or_none(kwargs['response'].get('name', '')).split(
            ' ', 1)
        return_dict.update({
            'first_name': names[0],
            'last_name': names[1] if len(names) > 1 else '',
        })
    elif backend.name == GoogleOAuth2.name:
        # Authenticating via google means that the user's email is verified
        if 'email' not in details:
            raise AuthForbidden("No email returned by the provider")

        verified_emails = [fix_unicode_or_none(details['email'])]
        first_name = kwargs['response'].get('name', {}).get('givenName', '')
        first_name = fix_unicode_or_none(first_name)
        last_name = kwargs['response'].get('name', {}).get('familyName', '')
        last_name = fix_unicode_or_none(last_name)
        return_dict.update({
            'verified_emails': verified_emails,
            'first_name': first_name,
            'last_name': last_name,
        })
    elif backend.name == IntralotOAuth2.name:
        user_teams = []
        authorities = details['authorities']
        for authority in authorities:
            user_teams.append(('_'.join(reversed(authority['name'].split('@'))) + 's').lower())
        return_dict.update({
            'verified_emails': [details['email']],
            'user_teams': user_teams,
            'username': details['username'],
            'expires': kwargs['response']['jwt_data']['exp']
        })
    else:
        raise MissingBackend('The provider %s is not supported by '
                             'mist.io' % provider)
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
    except UserUnauthorizedError:
        pass
    else:
        if user is not None:
            raise RedirectError('/')

    if verified_emails is not None and len(verified_emails) > 0:
        # Search in the database for user based on the verified emails
        for email in verified_emails:
            try:
                log.info('Looking for user with email %s' % email)
                user = User.objects.get(email=email)
                log.info('User with email %s has been found' % user.email)
                return {
                    'user': user
                }
            except DoesNotExist:
                pass
        log.info('User with one of %s has not been found' % verified_emails)

    return {
        'user': None
    }


def login_required(request):
    try:
        user_from_request(request)
        return False
    except UserUnauthorizedError:
        pass
    return True


def monadic_login_user(request):
    def login_user(backend, user, social_user):
        log.info("Logging in user for request: %s\nwith email: "
                 "%s" % (request, user.email))
        if user is None or social_user is None:
            raise ValueError

        session_args = {
            'request': request,
            'user_id': user if user else social_user.user,
            'social_auth_backend': backend.name
        }
        if backend.name == IntralotOAuth2.name:
            session_args['timeout'] = config.INTRALOT_OAUTH2_MAX_SESSION_DURATION
            try:
                session_args['org'] = Organization.objects.get(name=config.INTRALOT_ORG_NAME)
            except DoesNotExist:
                raise NotFoundError('No organization with name %s in db'
                                    % config.INTRALOT_ORG_NAME)

        reissue_cookie_session(**session_args)

        user.last_login = time()
        user.user_agent = request.user_agent
        user.save()

        social_user.logged_in = True
        social_user.save()

        if backend.name != "google-oauth2":
            authentication_provider = backend.name
        else:
            authentication_provider = "google"
        log_event(owner_id=user.id,
                  user_id=user.id,
                  request_method=request.method,
                  request_path=request.path,
                  request_ip=ip_from_request(request),
                  user_agent=request.user_agent,
                  event_type='request',
                  action='login',
                  authentication_provider=authentication_provider,
                  error='')

    if request is None:
        raise ValueError('Request is None. I am so disappointed with you!!!')
    return login_user


def user_details(*args, **kwargs):
    log.info("Updating user details if there are any to be updated "
             "%s" % kwargs.keys())
    social_user = kwargs['social']
    backend = kwargs['backend']
    if backend.name == GithubOAuth2.name:
        social_user.user_data.update({
            'github_url': kwargs.get('response', {}).get('html_url', ''),
            'avatar_url': kwargs.get('response', {}).get('avatar_url', ''),
            'company': kwargs.get('response', {}).get('company', ''),
            'verified_emails': kwargs.get('verified_emails', [])
        })
    elif backend.name == GoogleOAuth2.name:
        if kwargs.get('response', {}).get('isPlusUser', False):
            social_user.user_data.update({
                'g_plus_id': kwargs.get('response', {}).get('id', ''),
                'g_plus_url': kwargs.get('response', {}).get('url', '')
            })
        social_user.user_data.update({
            'image': kwargs.get('response', {}).get('image', {}).get('url', ''),
            'name': kwargs.get('response', {}).get('displayName', ''),
        })


def fix_user_groups(backend, user, *args, **kwargs):
    """
    If there are teams that do not exist, create them and add the user
    If user is in a team that is not listed then remove him from said team
    Then ensure that the user is added to all the teams
    """
    user_teams = kwargs.get('user_teams', [])
    if backend.name == IntralotOAuth2.name:
        if 'Owners' in user_teams:
            user_teams.remove('Owners')
        try:
            organization = Organization.objects.get(
                name=config.INTRALOT_ORG_NAME)
        except DoesNotExist:
            raise AuthException('Organization of Intralot does not exist in'
                                ' the database')
        # Remove or add user to existing teams
        remove_user = config.INTRALOT_AUTOREMOVE_USER_FROM_TEAMS
        add_user = config.INTRALOT_AUTOUPDATE_USERS_TEAMS
        for team in organization.teams:

            if team.name != 'Owners':
                if team.name not in user_teams and user in team.members:
                    if remove_user:
                        organization.remove_member_from_team_by_id(team.id, user)
                        continue

                if team.name in user_teams:
                    if user not in team.members:
                        if add_user:
                            organization.add_member_to_team_by_id(team.id, user)
                    user_teams.remove(team.name)

        # Create the user's teams that are not in the organization and add
        # the user to the them
        new_teams = []
        for team_name in user_teams:
            new_team = Team()
            new_team.name = team_name
            new_team.members.append(user)
            new_teams.append(new_team)

        organization.teams.extend(new_teams)
        if user not in organization.members:
            organization.members.append(user)
        organization.save()


def allowed_to_disconnect(user, association_id=None, *args, **kwargs):
    """Disconnect the social account for the given user"""
    log.info('Social auth library asked to disconnect user with association '
             'id %s and kwargs %s' % (association_id, str(kwargs)))
    if 'request' in kwargs:
        request = kwargs['request']
        session = session_from_request(request)
        if not session.is_valid():
            raise NotAllowedToDisconnect("User session is invalid")
    else:
        raise NotAllowedToDisconnect('User has no session associated with him')


def finalize_disconnect(user, *args, **kwargs):
    from mist.core.auth.social.storage import MistUserMixin
    social_users = MistUserMixin.get_social_auth_for_user(user)
    for social_user in social_users:
        social_user.logged_in = False
        social_user.save()
