import mongoengine as me

from urllib2 import HTTPError

from time import time

import mist.core.config

import mist.core.user.models
import mist.core.user.methods

from mist.core.helpers import log_event
from mist.core.helpers import send_email

from mist.core.auth.methods import user_from_email
from mist.core.auth.methods import user_from_request
from mist.core.auth.methods import ip_from_request

from mist.core.exceptions import UserUnauthorizedError
from mist.core.exceptions import RedirectError

from social.utils import build_absolute_uri

from social.exceptions import AuthForbidden
from social.exceptions import AuthException
from social.exceptions import AuthAlreadyAssociated

from social.storage.base import UserMixin
from social.storage.base import BaseStorage

from social.strategies.pyramid_strategy import PyramidStrategy

from social.apps.pyramid_app.utils import get_helper

import logging

log = logging.getLogger(__name__)


class MistSocialAuthStorage(BaseStorage):
    user = MistUserMixin

    @classmethod
    def is_integrity_error(cls, exception):
        """Check if given exception flags an integrity error in the DB"""
        log.error("Received this exception: %s" % exception)
        if isinstance(exception, me.DoesNotExist) or \
                isinstance(exception, me.ValidationError):
            return True
        return False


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
                    email_address = fix_unicode_or_none(email)
                    if email.get('primary'):
                        verified_emails.insert(0, email_address)
                    else:
                        verified_emails.append(email_address)

        return_dict.update({'verified_emails': verified_emails})
        names = fix_unicode_or_none(kwargs['response'].get('name', '')).split(
            ' ', 1)
        company = fix_unicode_or_none(kwargs['response'].get('company', ''))
        github_url = fix_unicode_or_none(kwargs['response'].get('html_url', ''))
        return_dict.update({'first_name': names[0],
                            'last_name': names[1] if len(names) > 1 else '',
                            'company': company,
                            'github_url': github_url
                            })
    else:
        # Authenticating via google means that the user's email is verified
        if 'email' not in details:
            raise AuthForbidden("No email returned by the provider")

        verified_emails = [fix_unicode_or_none(details['email'])]
        first_name = kwargs['response'].get('name', {}).get('givenName', '')
        first_name = fix_unicode_or_none(first_name)
        last_name = kwargs['response'].get('name', {}).get('familyName', '')
        last_name = fix_unicode_or_none(last_name)
        g_plus_url = fix_unicode_or_none(kwargs['response'].get('url', ''))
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
                user = user_from_email(email)
                log.info('User with email %s has been found' % user.email)
                return {
                    'user': user
                }
            except me.DoesNotExist:
                pass
        log.info('User with one of %s has not been found' % verified_emails)

    return {
        'user': None
    }


def login_required(request):
    return getattr(request, 'user', None) is not None


class MistStrategy(PyramidStrategy):
    """
    a class that overrides the PyramidStrategy and handles the integration with
     beaker session
    """

    def __init__(self, storage, request, tpl=None):
        super(MistStrategy, self).__init__(storage, request, tpl)

    def session_get(self, name, default=None):
        """Return session value for given key"""
        if name:
            session = self.request.environ['session']
            return session.context.get(name, default)
        return default

    def session_set(self, name, value):
        """Set session value for given key"""
        if name:
            session = self.request.environ['session']
            session.context[name] = value
            session.save()

    def session_pop(self, name):
        """Pop session value for given key"""
        session = self.request.environ['session']
        if name and name in session.context:
            del session.context[name]
            session.save()

    def redirect(self, url):
        if url is None:
            raise ValueError('url is None')
        raise RedirectError(url)

    def build_absolute_uri(self, path=None):
        """Build absolute URI with given (optional) path"""
        log.info('Building absolute uri for host url %s and path %s' %
                 (mist.core.config.CORE_URI, path))
        host_url = mist.core.config.CORE_URI
        if path is not None and path != '':
            social_auth_prefix = get_helper("PREFIX")
            context_path = path.split(social_auth_prefix)
            if len(context_path) > 1:
                context_path = context_path[1]
            if not host_url.endswith('/'):
                host_url += '/'
            if social_auth_prefix.startswith('/'):
                social_auth_prefix = social_auth_prefix[1:]
            if social_auth_prefix.endswith('/') and context_path.startswith(
                    '/'):
                context_path = context_path[1:]
            host_url += social_auth_prefix + context_path
        return build_absolute_uri(host_url, None)


class MistUserMixin(UserMixin):
    @classmethod
    def changed(cls, user):
        """The given user instance is ready to be saved"""
        log.info('Social auth library said that user %s, %s, %s '
                 'should be saved' % (user.first_name,
                                      user.last_name,
                                      user.email))
        user.save()

    @classmethod
    def get_username(cls, user):
        """Return the username for given user"""
        log.info('Social auth library requested for the username. '
                 'Returning: %s' % user.username)
        return user.email

    @classmethod
    def user_model(cls, **kwargs):
        """Return the user model"""
        log.info('Social auth library requested for user model with args %s' %
                 str(kwargs))
        return mist.core.user.models.User

    @classmethod
    def username_max_length(cls):
        """
        Return the max length for username. This is a random number large
         enough to make sure that there won't be any problems because StrField
         is a custom class in mist.io.dal that we have created and MongoDB
          doesn't have a specific threshold apart from the fact tha each
        document must not be larger than 16mb
        """
        return 250

    @classmethod
    def user_exists(cls, *args, **kwargs):
        """
        Return True/False if a User instance exists with the given arguments.
        Arguments are directly passed to filter() manager method.
        """
        log.info('Social auth library asked if user exists with args: %s' %
                 str(kwargs))
        if 'username' in kwargs:
            try:
                return mist.core.user.models.User.objects(
                    email=kwargs['username'])
            except me.DoesNotExist:
                pass
        if 'email' in kwargs:
            try:
                return mist.core.user.models.User.objects(email=kwargs['email'])
            except me.DoesNotExist:
                pass
        if 'verified_emails' in kwargs:
            for email in kwargs['verified_emails']:
                try:
                    return mist.core.user.models.User.objects(email=email)
                except me.DoesNotExist:
                    pass
        log.info('User has not been found')
        return None

    @classmethod
    def create_user(cls, verified_emails, first_name, last_name,
                    request, backend, *args, **kwargs):
        email = verified_emails[0]
        log.info('Social auth library wants to create a new User '
                 'with email %s(from %s)' % (email, verified_emails))

        user = mist.core.user.models.User()
        user.email = email
        user.first_name = first_name
        user.last_name = last_name
        user.feedback.company_name = kwargs.get('company', '')
        user.username = kwargs.get('username', '')
        user.registration_date = time()
        user.activation_date = time()
        user.status = 'confirmed'

        plan = mist.core.user.models.Plan()
        plan.title = 'Startup'
        plan.machine_limit = 20
        plan.started = time()
        plan.expiration = time() + 60 * 60 * 24 * 15
        plan.isTrial = True
        user.plans.append(plan)
        user.save()

        user_url = ''
        if 'g_plus_url' in kwargs:
            user_url = kwargs['g_plus_url']

        if 'github_url' in kwargs:
            user_url = kwargs['github_url']

        log_event_kwargs = {
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'company': user.feedback.company_name,
            'request_method': request.method,
            'request_path': request.path,
            'request_ip': ip_from_request(request),
            'user_agent': request.user_agent,
            'event_type': 'request',
            'action': 'register',
            'authentication_provider': fix_unicode_or_none(backend.name),
            'error': '',
            'user_url': user_url
        }
        log_event(**log_event_kwargs)

        body = "one step closer to world domination!\n%s/%s confirmed from %s" \
               % (mist.core.user.methods.get_users_count(confirmed=True),
                  mist.core.user.methods.get_users_count(),
                  fix_unicode_or_none(backend.name))
        subject = '[mist.io] new user: %s' % user.email,
        send_email(subject, body, 'we@mist.io')

        return user

    @classmethod
    def get_users_by_email(cls, email):
        """Return users instances for given email address"""
        log.info('Social auth library requested users with email %s' % email)
        if email is None:
            raise ValueError('Email is None')
        try:
            return user_from_email(email)
        except me.DoesNotExist:
            pass
        return None

    @classmethod
    def get_social_auth(cls, provider, uid):
        """Return UserSocialAuth for given provider and uid"""
        log.info('Social auth library requested the social auth user with id %s'
                 ' from provider %s' % (uid, provider))
        provider = fix_unicode_or_none(provider)
        uid = fix_unicode_or_none(uid)
        try:
            return mist.core.user.models.SocialAuthUser.objects(
                provider=provider,
                provider_id=uid)
        except me.DoesNotExist:
            pass
        return None

    @classmethod
    def get_social_auth_for_user(cls, user, provider=None, uid=None):
        """Return all the UserSocialAuth instances for given user"""
        log.info('Social auth library requested the social auths for user %s,'
                 ' %s, %s' % (user.email, provider, uid))
        user_id = user.id
        social_auth_users = []
        query_args = {'user_id': user_id}
        if provider is not None:
            query_args.update({'provider': fix_unicode_or_none(provider)})
        if uid is not None:
            query_args.update({'provider_id': fix_unicode_or_none(uid)})

        for scu in mist.core.user.models.SocialAuthUser.objects(**query_args):
            social_auth_users.append(scu)
        log.info("Returning %s instances of SocialAuthUsers" % len(
            social_auth_users))
        return social_auth_users

    @classmethod
    def create_social_auth(cls, user, uid, provider):
        """Create a UserSocialAuth instance for given user"""
        log.info(
            'Social auth library requested to create a SocialAuthUserModel '
            'with %s, %s, %s provider %s and uid %s' % (user.first_name,
                                                        user.last_name,
                                                        user.email,
                                                        provider,
                                                        uid))

        provider = fix_unicode_or_none(provider)
        uid = fix_unicode_or_none(uid)

        if cls.get_social_auth(provider, uid) is not None:
            raise AuthAlreadyAssociated(
                "User with email %s is already associated with provider %s" %
                (user.email, provider))

        social_auth_user = mist.core.user.models.SocialAuthUser()
        social_auth_user.provider = provider
        social_auth_user.provider_id = uid
        social_auth_user.set_user(user)

        social_auth_user.save()

        log.info("Created new SocialAuthUserInstance %s" % str(
            social_auth_user.as_dict()))

        return social_auth_user
