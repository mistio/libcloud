import logging

import time
import hashlib
from urllib2 import HTTPError
from mist.core import config
from datetime import datetime, timedelta
from social.utils import build_absolute_uri
from social.backends.utils import get_backend
from social.actions import do_disconnect, do_auth
from social.apps.pyramid_app.utils import get_helper
from social.storage.base import UserMixin, BaseStorage
from social.strategies.utils import get_current_strategy
from social.strategies.pyramid_strategy import PyramidStrategy
from mist.core.exceptions import UserUnauthorizedError, RedirectError
from mist.core.model import User, UserNotFoundError, SocialAuthUser, Plan, \
    get_users_count
from mist.core.helpers import user_from_field, user_from_request, \
    user_from_email, log_event, ip_from_request, send_email
from social.exceptions import AuthAlreadyAssociated, AuthException, \
    AuthForbidden, NotAllowedToDisconnect

log = logging.getLogger(__name__)


def deferred_do_auth_call(request):
    """
    this function is used so that the name backend is not mentioned in views.py
    with any meaning other than the one used by mist.io so that the are no
    semantic conflicts
    :param request:
    :return:
    """
    return do_auth(backend=request.backend, redirect_name=None)


def get_user_info(backend, details, *args, **kwargs):
    """
    If the provider is GitHub then the method will try to fetch the verfied
    emails and build a list
    with them otherwise the list of verified emails is going to be the email
     sent by Google
    :param backend: the backend used for authentication
    :return: a list of all the verified emails for the user
    """
    log.info('Access token is %s for provider %s' % (
    kwargs['response']['access_token'], backend.name))
    provider = backend.name
    provider = provider.encode('ascii', 'ignore') if isinstance(provider,
                                                                unicode) else provider
    first_name = ''
    last_name = ''
    company = ''
    g_plus_url = ''
    github_url = ''
    if provider == 'github':
        try:
            verified_emails = map(
                lambda x: x['email'].encode('ascii', 'ignore'),
                filter(lambda x: x['verified'],
                       backend._user_data(kwargs['response']['access_token'],
                                          '/emails')
                       )
                )
        except HTTPError:
            log.info('Could not get the emails of the github user. Error is %s'
                     % HTTPError.msg)
            verified_emails = []
        names = str(kwargs.get('response', {}).get('name', '')).split(' ')
        first_name = names[0]
        last_name = names[1] if len(names) > 1 else ''
        company = str(kwargs.get('response', {}).get('company', ''))
        github_url = str(kwargs.get('response', {}).get('html_url', ''))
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
        company = ''
        g_plus_url = str(kwargs.get('response', {}).get('url', ''))
    # this is done to prevent duplicate emails being passed on to the rest of
    # the pipeline
    verified_emails = list(set(verified_emails))
    log.info('User has %s verified emails: %s' % (len(verified_emails),
                                                  verified_emails))
    return {
        'verified_emails': verified_emails,
        'first_name': first_name,
        'last_name': last_name,
        'company': company,
        'g_plus_url': g_plus_url,
        'github_url': github_url
    }


def auth_allowed(backend, verified_emails, request=None, *args, **kwargs):
    log.info('Checking if authentication is allowed for user with verified'
             ' email %s' % verified_emails)
    if not request:
        raise AuthException('Request not present in the pipeline args')
    try:
        user = user_from_request(request)
    except UserUnauthorizedError:
        pass
    else:
        if user is not None:
            raise RedirectError('/')
    provider = backend.name.encode('ascii', 'ignore') \
        if isinstance(backend.name, unicode) else backend.name

    if verified_emails and len(verified_emails) > 0:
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

    if provider == 'github' and 'uid' in kwargs:
        # Search based on the user id of the github user
        # This should be used as the last resort for a user that has already
        # been connected with an existing account
        uid = kwargs['uid']
        uid = uid.encode('ascii', 'ignore') if isinstance(uid, unicode) else str(uid)
        try:
            user = SocialAuthUser.get_user_with_social_auth_creds(uid=uid, provider='github')
            return {
                'user': user
            }
        except UserNotFoundError:
            log.info('No User with external authentication uid %s has been '
                     'found' % uid)

    if not verified_emails or len(verified_emails) == 0:
        log.info('User has not been found in the database and has no verified '
                 'emails')
        raise AuthForbidden("No emails provided and no user with that uid "
                            "found in the database")

    return {
        'user': None
    }


def login_required(request):
    return getattr(request, 'user', None) is not None


def monadic_login_user(request):
    def login_user(backend, user, social_user):
        log.info("Logging in user for request: %s\nwith email: %s" % (request,
                                                                      user.email))
        if user is None or social_user is None:
            raise ValueError
        session = request.environ['beaker.session']
        session['email'] = user.email
        session.save()
        if backend.name != "google-oauth2":
            authentication_provider = backend.name
        else:
            authentication_provider = "google"
        log_event(email=user.email,
                  request_method=request.method,
                  request_path=request.path,
                  request_ip=ip_from_request(request),
                  user_agent=request.user_agent,
                  event_type='request',
                  action='login',
                  authentication_provider=authentication_provider,
                  error='')
        # this will revoke all the tokens sent by the provider
        do_disconnect(backend, user, social_user.social_auth_user.secondary_id,
                      redirect_name='/', request=request)

    if request is None:
        raise ValueError('Request is None. I am so disappointed with you!!!')
    return login_user


def allowed_to_disconnect(user, association_id=None, *args, **kwargs):
    """Disconnect the social account for the given user"""
    log.info('Social auth library asked to disconnect user with args %s'
             % str(kwargs))
    if 'request' in kwargs:
        request = kwargs['request']
        session = request.environ['beaker.session']
        if 'email' in session:
            email = session['email']
            if not email or user.email != email:
                raise NotAllowedToDisconnect("User's email and email in "
                                             "session do not match!")
        else:
            raise NotAllowedToDisconnect('User has no session associated with'
                                         ' him')
    else:
        raise NotAllowedToDisconnect('User has no session associated with him')


def disconnect(strategy, entries, user_storage, *args, **kwargs):
    pass


class MistUserMixin(UserMixin):
    ################################################################
    # Functions for creating and administering mist.core.model.Users
    ################################################################

    @classmethod
    def changed(cls, user):
        """The given user instance is ready to be saved"""
        log.info('Social auth library said that user %s, %s, %s '
                 'should be saved' % (user.first_name, user.last_name, user.email))
        user.save()

    @classmethod
    def get_username(cls, user):
        """Return the username for given user"""
        log.info('Social auth library requested for the username. '
                 'Returning: %s' % user.username)
        return user.username

    @classmethod
    def user_model(cls, **kwargs):
        """Return the user model"""
        log.info('Social auth library requested for user model with args %s' %
                 str(kwargs))
        return User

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
                user = user_from_field('username', kwargs['username'])
                return user
            except UserNotFoundError:
                pass
        elif 'email' in kwargs:
            try:
                user = user_from_email(kwargs['email'])
                return user
            except UserNotFoundError:
                pass
        elif 'verified_emails' in kwargs:
            for email in kwargs['verified_emails']:
                try:
                    user = user_from_email(email)
                    return user
                except UserNotFoundError:
                    pass
        log.info('User has not been found')
        return None

    @classmethod
    def create_user(cls, verified_emails, first_name, last_name, company,
                    request, backend, github_url, g_plus_url, *args, **kwargs):
        email = verified_emails[0]
        log.info('Social auth library wants to create a new User '
                 'with email %s(from %s)' % (email, verified_emails))
        if 'username' in kwargs:
            username = kwargs['username']
        else:
            username = ''
        user = User()
        user.email = email.lower()
        user.first_name = first_name
        user.last_name = last_name
        user.feedback.company_name = company
        user.username = username
        user.registration_date = time.time()
        user.activation_date = time.time()
        user.status = 'confirmed'
        user.g_plus_url = g_plus_url
        user.github_url = github_url

        plan = Plan()
        plan.title = 'Startup'
        plan.machine_limit = 20
        plan.started = time.time()
        plan.expiration = time.time() + 60 * 60 * 24 * 15
        plan.isTrial = True
        user.plans = []
        user.plans.append(plan)
        user.create()

        if config.SSO_TEST_EMAIL == user.email:
            user.set_password(config.SSO_TEST_PASSWORD)
        else:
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
                'authentication_provider': backend.name,
                'error': '',
                'user_url': github_url if github_url else
                            g_plus_url if g_plus_url else ''
            }
            log_event(**log_event_kwargs)

        body = "one step closer to world domination!\n%s/%s confirmed from %s" \
            % (get_users_count(confirmed=True), get_users_count(), backend.name)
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
            user = user_from_field('email', email)
            return user
        except UserNotFoundError:
            return None

    ##########################################################
    # Functions for creating and administering SocialAuthUsers
    ##########################################################

    @classmethod
    def get_social_auth(cls, provider, uid):
        """Return UserSocialAuth for given provider and uid"""
        log.info('Social auth library requested the social auth user with id %s'
                 ' from provider %s' % (uid, provider))
        if isinstance(provider, unicode):
            provider = provider.encode('ascii', 'ignore')
        if isinstance(uid, unicode):
            uid = uid.encode('ascii', 'ignore')
        else:
            uid = str(uid)

        try:
            user = SocialAuthUser.get_user_with_social_auth_creds(provider, uid)
            social_auth_user_wrappers = map(
                lambda social_auth_user: SocialAuthUserWrapper(social_auth_user,
                                                               user),
                filter(
                    lambda
                        creds: creds.provider_str == provider and creds.uid_str == uid,
                    map(lambda pr: user.social_auth_users[pr],
                        user.social_auth_users)))
            if not social_auth_user_wrappers:
                return None
            elif len(social_auth_user_wrappers) > 1:
                raise ValueError('More than one entries exists for user with '
                                 'uid %s and provider %s' % (uid, provider))
            else:
                return social_auth_user_wrappers[0]
        except UserNotFoundError:
            return None

    @classmethod
    def get_social_auth_for_user(cls, user, provider=None, uid=None):
        """Return all the UserSocialAuth instances for given user"""
        log.info('Social auth library requested the social auths for user %s,'
                 ' %s, %s' % (user.email, provider, uid))
        return map(lambda pr:
                   SocialAuthUserWrapper(user.social_auth_users[pr], user),
                   user.social_auth_users)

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

        social_auth_user_wrapper = cls.get_social_auth(provider, uid)
        if social_auth_user_wrapper is not None:
            raise AuthAlreadyAssociated(
                "User with email %s is already associated with provider %s" %
                (user.email, provider))

        social_auth_user = SocialAuthUser()
        hash_object = hashlib.sha256("%s,%s,%s" % (user.username,
                                                   user.email,
                                                   uid))
        hex_dig = hash_object.hexdigest()

        social_auth_user.secondary_id = hex_dig
        social_auth_user_wrapper = SocialAuthUserWrapper(social_auth_user, user)
        social_auth_user_wrapper.provider = provider
        social_auth_user_wrapper.uid = uid
        with user.lock_n_load():
            user.social_auth_users[social_auth_user.provider_str] = social_auth_user
            user.save()

        return social_auth_user_wrapper


class MistSocialAuthStorage(BaseStorage):
    user = MistUserMixin

    @classmethod
    def is_integrity_error(cls, exception):
        """Check if given exception flags an integrity error in the DB"""
        log.error("Received this exception: %s" % exception)


class BeakerStrategy(PyramidStrategy):
    """
    a class that overrides the PyramidStrategy and handles the integration with
     beaker session
    """

    def session_get(self, name, default=None):
        """Return session value for given key"""
        session = self.request.environ['beaker.session']
        value = session[name] if name is not None and name in session else default
        return value

    def session_set(self, name, value):
        """Set session value for given key"""
        if name is not None:
            session = self.request.environ['beaker.session']
            session[name] = value
            session.save()

    def session_pop(self, name):
        """Pop session value for given key"""
        session = self.request.environ['beaker.session']
        if name is not None and name in session:
            del session[name]
            session.save()

    def redirect(self, url):
        if url is None:
            raise ValueError('url is None')
        raise RedirectError(url)

    def build_absolute_uri(self, path=None):
        """Build absolute URI with given (optional) path"""
        log.info('Building absolute uri for host url %s and path %s' %
                 (config.CORE_URI, path))
        host_url = config.CORE_URI
        if path is not None and path != '':
            social_auth_prefix = get_helper("PREFIX")
            context_path = path.split(social_auth_prefix)
            if len(context_path) > 1:
                context_path = context_path[1]
            if not host_url.endswith('/'):
                host_url += '/'
            if social_auth_prefix.startswith('/'):
                social_auth_prefix = social_auth_prefix[1:]
            if social_auth_prefix.endswith('/') and context_path.startswith('/'):
                context_path = context_path[1:]
            host_url += social_auth_prefix + context_path
        return build_absolute_uri(host_url, None)


class SocialAuthUserWrapper(object):
    social_auth_user = None

    def __init__(self, social_auth_user, user):
        self.social_auth_user = social_auth_user
        self.user = user

    @property
    def provider(self):
        provider = self.social_auth_user.provider_str
        if provider is None:
            return ''
        return provider

    @provider.setter
    def provider(self, value):
        log.info('Setting value %s as provider in SocialAuthUser' % value)
        self.social_auth_user.provider_str = '' if value is None \
            else value.encode('ascii', 'ignore') if isinstance(value, unicode) \
            else value

    @property
    def uid(self):
        uid = self.social_auth_user.uid_str
        if uid is None:
            return ''
        return uid

    @uid.setter
    def uid(self, value):
        log.info('Setting value %s as uid in SocialAuthUser' % value)
        self.social_auth_user.uid_str = value.encode('ascii', 'ignore') \
            if isinstance(value, unicode) else str(value)

    def get_backend(self, strategy=None):
        strategy = strategy or get_current_strategy()
        if strategy:
            return get_backend(strategy.get_backends(), self.provider)

    def refresh_token(self, strategy, *args, **kwargs):
        token = self.social_auth_user.extra_data['refresh_token'] or self.social_auth_user.extra_data['access_token']
        backend = self.social_auth_user.get_backend(strategy)
        if token and backend and hasattr(backend, 'refresh_token'):
            backend = backend(strategy=strategy)
            response = backend.refresh_token(token, *args, **kwargs)
            access_token = response.get('access_token')
            refresh_token = response.get('refresh_token')

            if access_token or refresh_token:
                if access_token:
                    self.social_auth_user.extra_data['access_token'] = access_token
                if refresh_token:
                    self.social_auth_user.extra_data['refresh_token'] = refresh_token

    def expiration_datetime(self):
        """Return provider session live seconds. Returns a timedelta ready to
        use with session.set_expiry().

        If provider returns a timestamp instead of session seconds to live, the
        timedelta is inferred from current time (using UTC timezone). None is
        returned if there's no value stored or it's invalid.
        """
        if self.social_auth_user.extra_data and 'expires' in self.social_auth_user.extra_data:
            try:
                expires = int(self.social_auth_user.extra_data.get('expires'))
            except (ValueError, TypeError):
                return None

            now = datetime.utcnow()

            # Detect if expires is a timestamp
            if expires > time.mktime(now.timetuple()):
                # expires is a datetime
                return datetime.fromtimestamp(expires) - now
            else:
                # expires is a timedelta
                return timedelta(seconds=expires)

    def set_extra_data(self, extra_data=None):
        if self.social_auth_user.extra_data is None:
            self.social_auth_user.extra_data = extra_data
        else:
            self.social_auth_user.extra_data.update(extra_data)
        return True
