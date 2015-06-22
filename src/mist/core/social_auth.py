import logging

import time
import hashlib
from urllib2 import HTTPError
from bson.objectid import ObjectId
from mist.core.config import CORE_URI
from datetime import datetime, timedelta
from social.utils import build_absolute_uri
from mist.io.exceptions import NotFoundError
from social.backends.utils import get_backend
from social.apps.pyramid_app.utils import get_helper
from social.storage.base import UserMixin, BaseStorage
from social.strategies.utils import get_current_strategy
from social.strategies.pyramid_strategy import PyramidStrategy
from mist.core.helpers import user_from_field, user_from_request
from mist.core.model import User, UserNotFoundError, SocialAuthUser
from social.pipeline.user import create_user as pipeline_create_user
from mist.core.exceptions import UserUnauthorizedError, RedirectError
from social.exceptions import AuthAlreadyAssociated, AuthException, AuthForbidden, NotAllowedToDisconnect

log = logging.getLogger(__name__)


def auth_allowed(backend, details, verified_emails, response, *args, **kwargs):
    if 'request' not in kwargs:
        raise AuthException('Request not present in the pipeline args')
    try:
        user = user_from_request(kwargs['request'])
    except UserUnauthorizedError:
        pass
    else:
        if user is not None:
            raise RedirectError('/')
    provider = backend.name
    provider = provider.encode('ascii', 'ignore') if isinstance(provider, unicode) else provider
    session = kwargs['request'].environ['beaker.session']
    register_user = 'register_user' in session and session['register_user']
    del session['register_user']
    if not verified_emails or len(verified_emails) == 0:
        if provider == 'github':
            # Search based on the user id of the github user id
            # This should be used as the last resort for a user that has already been connected with an existing account
            uid = kwargs['uid']
            try:
                social_auth_user = SocialAuthUser()
                social_auth_user.get_from_multiple_fields({'provider_str': provider, 'uid_str': uid})
                try:
                    user = user_from_field('_id', ObjectId(social_auth_user.mongodb_user_id))
                    return {
                        'user': user,
                        'register_user': register_user
                    }
                except UserNotFoundError:
                    pass
            except NotFoundError:
                pass
            if register_user:
                raise AuthForbidden("Can't register user that has no emails verified in github")
            else:
                raise AuthForbidden("Can't login user because no user found connected with uid supplied by github has "
                                    "been found")
        else:
            # Search based on the uid is allowed for now only for github users. Otherwise an exception is raised
            raise AuthForbidden('No verified emails given by the provider')
    else:
        # Else based on the verified emails
        for email in verified_emails:
            try:
                user = user_from_field('email', email)
                if not register_user:
                    # if we are not trying to register a user then the user that we found is returned
                    return {
                        'user': user,
                        'register_user': register_user
                    }
                else:
                    raise AuthForbidden('There is already a user with email %s in the database. '
                                        'Can not register please sign in' % email)
            except UserNotFoundError:
                pass
        if register_user:
            return {
                'user': None,
                'register_user': register_user
            }
        raise AuthForbidden('No user found with one of the emails given by the provider')


def monadic_login_user(request):
    def login_user(backend, user, social_user):
        log.info("Logging in user for request: %s\nwith email: %s" % (request, user.email))
        if user is None or social_user is None:
            raise ValueError
        session = request.environ['beaker.session']
        session['email'] = user.email
        session['using_external_auth'] = True
        session['backend'] = backend.name
        session['association_id'] = social_user.social_auth_user.secondary_id
        session.save()

    if request is None:
        raise ValueError('Request is None. I am so disappointed with you!!!')
    return login_user


def allowed_to_disconnect(strategy, user, name, user_storage, association_id=None, *args, **kwargs):
    """Disconnect the social account for the given user"""
    log.info('Social auth library asked to disconnect user with args %s' % str(kwargs))
    if 'request' in kwargs:
        request = kwargs['request']
        session = request.environ['beaker.session']
        if 'email' in session:
            email = session['email']
            if not email or user.email != email:
                raise NotAllowedToDisconnect("User's email and email in session do not match!")
        else:
            raise NotAllowedToDisconnect('User has no session associated with him')
    else:
        raise NotAllowedToDisconnect('User has no session associated with him')


def disconnect(strategy, entries, user_storage, *args, **kwargs):
    request = kwargs['request']
    session = request.environ['beaker.session']
    session.delete()


def create_user(strategy, details, register_user, user=None, *args, **kwargs):
    if user:
        return {'is_new': False}

    if register_user:
        return pipeline_create_user(strategy, details, None, args, kwargs)
    else:
        raise AuthForbidden("No such user in the database")


def login_required(request):
    return getattr(request, 'user', None) is not None


def get_verified_emails(backend, details, *args, **kwargs):
    """
    If the provider is GitHub then the method will try to fetch the verfied emails and build a list
    with them otherwise the list of verified emails is going to be the email sent by Google
    :param backend: the backend used for authentication
    :return: a list of all the verified emails for the user
    """
    log.info('Access token is %s for provider %s' % (kwargs['response']['access_token'], backend.name))
    provider = backend.name
    provider = provider.encode('ascii', 'ignore') if isinstance(provider, unicode) else provider
    if provider == 'github':
        try:
            verified_emails = map(lambda x: x['email'].encode('ascii', 'ignore'),
                                  filter(lambda x: x['verified'],
                                         backend._user_data(kwargs['response']['access_token'], '/emails')
                                         )
                                  )
        except HTTPError:
            log.info('Could not get the emails of the github user. Error is %s' % HTTPError.msg)
            verified_emails = []
    else:
        # Currently authenticating via google means that the user's email is verified
        if 'email' not in details:
            raise AuthForbidden("No email returned by the provider")
        verified_emails = [details.get('email').encode('ascii', 'ignore') if isinstance(details.get('email'), unicode)
                           else details.get('email')]
    log.info('Verified emails are: %s' % verified_emails)
    return {'verified_emails': verified_emails}


class MistUserMixin(UserMixin):
    ################################################################
    # Functions for creating and administering mist.core.model.Users
    ################################################################

    @classmethod
    def changed(cls, user):
        """The given user instance is ready to be saved"""
        log.info('Social auth library said that user %s, %s, %s should be saved' % (user.first_name,
                                                                                    user.last_name,
                                                                                    user.email))
        user.save()

    @classmethod
    def get_username(cls, user):
        """Return the username for given user"""
        log.info('Social auth library requested for the username. Returning: %s' % user.username)
        return user.username

    @classmethod
    def user_model(cls, **kwargs):
        """Return the user model"""
        log.info('Social auth library requested for user model with args %s' % str(kwargs))
        return User

    @classmethod
    def username_max_length(cls):
        """Return the max length for username. This is a random number large enough to make sure
        that there won't be any problems because StrField is a custom class in mist.io.dal that
        we have created and MongoDB doesn't have a specific threshold apart from the fact tha each
        document must not be larger than 16mb"""
        return 250

    @classmethod
    def user_exists(cls, *args, **kwargs):
        """
        Return True/False if a User instance exists with the given arguments.
        Arguments are directly passed to filter() manager method.
        """
        log.info('Social auth library asked if user exists with args: %s' % str(kwargs))
        if 'email' in kwargs:
            field = 'email'
            value = kwargs['email']
        elif 'username' in kwargs:
            field = 'username'
            value = kwargs['username']
        else:
            raise AuthException('No username or email returned by the provider')
        if value is not None and isinstance(value, unicode):
            value = value.encode('ascii', 'ignore')
        try:
            user = User().get_from_field(field, value)
            return user
        except UserNotFoundError:
            return None

    @classmethod
    def create_user(cls, *args, **kwargs):
        if 'email' in kwargs and kwargs['email']:
            log.info('Social auth library wants to create a new User with email %s' % kwargs['email'])
            if 'username' in kwargs:
                username = kwargs['username']
            else:
                username = ''
            user = User()
            user.email = kwargs['email'].lower()
            if 'name' in kwargs['email']:
                name = kwargs['name']
                user.first_name = name[0]
                user.last_name = name[1] if len(name) > 1 else ''
            if 'first_name' in kwargs:
                user.first_name = kwargs['first_name']
            if 'firstname' in kwargs:
                user.first_name = kwargs['firstname']
            if 'last_name' in kwargs:
                user.last_name = kwargs['last_name']
            if 'lastname' in kwargs:
                user.last_name = kwargs['lastname']
            user.username = username
            user.registration_date = time.time()
            user.status = 'confirmed'
            user.create()
            return user
        else:
            raise ValueError('No email supplied from the authentication provider to create the user')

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
        log.info('Social auth library requested the social auth user with id %s from provider %s' % (uid, provider))
        social_auth_user_wrapper = None
        if provider is not None and isinstance(provider, unicode):
            provider = provider.encode('ascii', 'ignore')
        if uid is not None and isinstance(uid, unicode):
            uid = uid.encode('ascii', 'ignore')
        else:
            uid = str(uid)
        try:
            social_auth_user = SocialAuthUser()
            social_auth_user.get_from_multiple_fields({'provider_str': provider, 'uid_str': uid})
            social_auth_user_wrapper = SocialAuthUserWrapper(social_auth_user)
        except NotFoundError:
            pass
        return social_auth_user_wrapper

    @classmethod
    def get_social_auth_for_user(cls, user, provider=None, uid=None):
        """Return all the UserSocialAuth instances for given user"""
        log.info('Social auth library requested the social auths for user %s, %s, %s' % (user.email, provider, uid))
        try:
            social_auth_users = SocialAuthUser.get_all_social_auth_instances_for_user(str(user._dict['_id']))
            social_auth_user_wrappers = [SocialAuthUserWrapper(social_auth_user) for social_auth_user in
                                         social_auth_users]
        except NotFoundError:
            social_auth_user_wrappers = []
        return social_auth_user_wrappers

    @classmethod
    def create_social_auth(cls, user, uid, provider):
        """Create a UserSocialAuth instance for given user"""
        log.info(
            'Social auth library requested to create a SocialAuthUserModel '
            'with %s, %s, %s provider %s and uid %s' % (user.first_name, user.last_name, user.email, provider, uid))

        try:
            SocialAuthUser().get_from_multiple_fields({
                'provider_str': provider.encode('ascii', 'ignore') if isinstance(provider, unicode) else str(provider),
                'uid_str': uid.encode('ascii', 'ignore') if isinstance(uid, unicode) else str(uid)
            })
        except NotFoundError:
            pass
        else:
            raise AuthAlreadyAssociated(
                "User with email %s is already associated with provider %s" % (user.email, provider))
        social_auth_user = SocialAuthUser()
        hash_object = hashlib.sha256("%s,%s,%s" % (user.username, user.email, uid))
        hex_dig = hash_object.hexdigest()
        social_auth_user.secondary_id = hex_dig
        social_auth_user_wrapper = SocialAuthUserWrapper(social_auth_user)
        social_auth_user_wrapper.user = user
        social_auth_user_wrapper.provider = provider
        social_auth_user_wrapper.uid = uid
        social_auth_user.save()
        return social_auth_user_wrapper


class MistSocialAuthStorage(BaseStorage):
    user = MistUserMixin

    @classmethod
    def is_integrity_error(cls, exception):
        """Check if given exception flags an integrity error in the DB"""
        log.error("Received this exception: %s" % exception)


class BeakerStrategy(PyramidStrategy):
    """
    a class that overrides the PyramidStrategy and handles the integration with beaker session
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
        log.info('Building absolute uri for host url %s and path %s' % (CORE_URI, path))
        host_url = CORE_URI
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

    def __init__(self, social_auth_user):
        self.social_auth_user = social_auth_user

    @property
    def user(self):
        if self.social_auth_user.mongodb_user_id is None:
            return None
        try:
            user = user_from_field('_id', ObjectId(self.social_auth_user.mongodb_user_id))
            return user
        except UserNotFoundError:
            return None

    @user.setter
    def user(self, user):
        if user is None or not isinstance(user, User):
            self.social_auth_user.mongodb_user_id = None
        else:
            self.social_auth_user.mongodb_user_id = str(user._dict['_id'])
            log.info('Set mongo id %s in SocialAuthUser' % self.social_auth_user.mongodb_user_id)

    @property
    def provider(self):
        provider = self.social_auth_user.provider_str
        if provider is None:
            return ''
        return provider

    @provider.setter
    def provider(self, value):
        log.info('Setting value %s as provider in SocialAuthUser' % value)
        self.social_auth_user.provider_str = '' if value is None else value.encode('ascii', 'ignore') if isinstance(
            value, unicode) else value

    @property
    def uid(self):
        uid = self.social_auth_user.uid_str
        if uid is None:
            return ''
        return uid

    @uid.setter
    def uid(self, value):
        log.info('Setting value %s as uid in SocialAuthUser' % value)
        self.social_auth_user.uid_str = value.encode('ascii', 'ignore') if isinstance(value, unicode) else str(value)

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
