import time
import logging

from bson.objectid import ObjectId
from datetime import datetime, timedelta
from social.utils import build_absolute_uri
from social.backends.utils import get_backend
from memcache import Client as MemcachedClient
from mist.core.model import User, UserNotFoundError
from social.apps.pyramid_app.utils import get_helper
from mist.core.config import CORE_URI, MEMCACHED_HOST
from social.storage.base import UserMixin, BaseStorage
from social.strategies.utils import get_current_strategy
from social.strategies.pyramid_strategy import PyramidStrategy
from mist.core.helpers import user_from_field, user_from_request
from mist.core.exceptions import UserUnauthorizedError, RedirectError
from social.exceptions import AuthAlreadyAssociated, AuthException, \
                              AuthForbidden

import ipdb

log = logging.getLogger(__name__)

def auth_allowed(backend, details, response, *args, **kwargs):
    ipdb.set_trace()
    if 'request' not in kwargs:
        raise AuthException('Request not present in the pipeline args')
    try:
        user = user_from_request(kwargs['request'])
    except UserUnauthorizedError:
        pass
    else:
        if user is not None:
            raise RedirectError('/')
    email = details.get('email')
    if isinstance(email, unicode):
        email = email.encode('ascii', 'ignore')
    try:
        user = user_from_field('email', email)
        if user is None:
            raise AuthForbidden(backend)
        return {'user': user}
    except UserNotFoundError:
        raise AuthForbidden(backend)

def login_user(backend, user, user_social_auth):
    ipdb.set_trace()
    backend.strategy.session_set('user_id', user.id)


def login_required(request):
    ipdb.set_trace()
    return getattr(request, 'user', None) is not None


class MistUserMixin(UserMixin):

    social_auth_user = None

    ################################################################
    # Functions for creating and administering mist.core.model.Users
    ################################################################

    @classmethod
    def changed(cls, user):
        """The given user instance is ready to be saved"""
        ipdb.set_trace()
        log.info('Social auth library said that user %s, %s, %s should be saved' % (user.first_name,
                                                                                    user.last_name,
                                                                                    user.email))
        with user.lock_n_load():
            user.save()

    @classmethod
    def get_username(cls, user):
        """Return the username for given user"""
        ipdb.set_trace()
        log.info('Social auth library requested for the username. Returning: %s' % user.username)
        return user.username

    @classmethod
    def user_model(cls, **kwargs):
        """Return the user model"""
        ipdb.set_trace()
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
    def allowed_to_disconnect(cls, user, backend_name, association_id=None):
        """Return if it's safe to disconnect the social account for the
        given user"""
        ipdb.set_trace()
        log.info("Social auth library asks if it's ok to disconnect user %s, %s, %s" % user.first_name, user.last_name,
                 user.email)
        return True

    @classmethod
    def disconnect(cls, **kwargs):
        """Disconnect the social account for the given user"""
        ipdb.set_trace()
        log.info('Social auth library asked to disconnect user with args %s' % str(kwargs))

    @classmethod
    def user_exists(cls, *args, **kwargs):
        """
        Return True/False if a User instance exists with the given arguments.
        Arguments are directly passed to filter() manager method.
        This checks is a user with that username has already logged in so it checks the cache and
        not the database
        """
        ipdb.set_trace()
        log.info('Social auth library asked if user exists with args: %s' % str(kwargs))
        # TODO will need to check this code again when there are more than one providers
        if 'username' in kwargs:
            # field = 'username'
            value = kwargs['username']
        elif 'email' in kwargs:
            # field = 'email'
            value = kwargs['email']
        else:
            return False
        # if field is not None and isinstance(field, unicode):
        #     field = field.encode('ascii', 'ignore')
        if value is not None and isinstance(value, unicode):
            value = value.encode('ascii', 'ignore')
        return MemcachedClient(MEMCACHED_HOST).get(value) is not None

    @classmethod
    def create_user(cls, username, email=None):
        """
        Create a user with given username and (optional) email
        Actually it is used to return the User model that corresponds to a user with this username
        It doesn't create a new user in the database
        """
        ipdb.set_trace()
        log.info('Social auth library asked to create a user with email %s and username %s' % (email, username))
        if isinstance(username, unicode):
            username = username.encode('ascii', 'ignore')
        try:
            user = user_from_field('username', username)
            return user
        except UserNotFoundError:
            return None

    @classmethod
    def get_user(cls, pk):
        """Return user instance for given id"""
        ipdb.set_trace()
        log.info('Social auth library request user with pk %s' % pk)
        return None

    @classmethod
    def get_users_by_email(cls, email):
        """Return users instances for given email address"""
        ipdb.set_trace()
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
        ipdb.set_trace()
        log.info('Social auth library requested user with id %s from provider %s' % (uid, provider))
        user = None
        if provider == 'google-oauth2':
            user = SocialAuthUser.get_cached_social_auth_dict_for_provider_and_uid(provider, uid)
        return user

    @classmethod
    def get_social_auth_for_user(cls, user, provider=None, uid=None):
        """Return all the UserSocialAuth instances for given user"""
        ipdb.set_trace()
        log.info('Social auth library asked for the social auth for user %s, %s, %s')
        social_auth_user = SocialAuthUser.get_cached_social_auth_dict_for_mongodb_id(str(user._dict['_id']))
        return social_auth_user

    @classmethod
    def create_social_auth(cls, user, uid, provider):
        """Create a UserSocialAuth instance for given user"""
        ipdb.set_trace()
        log.info(
            'Social auth library requested to crete a SocialAuthUserModel '
            'with %s, %s, %s provider %s and uid %s' % (user.first_name, user.last_name, user.email, provider, uid))
        social_auth_user = SocialAuthUser(user=user, uid=uid, provider=provider)
        return social_auth_user


class SocialAuthUser:
    """
    This class is used instead of the UserMixin so that there is better control
    of what is changed and what not. Eventually all the changes are pushed to Memcached
    """

    def __init__(self, **kwargs):
        if 'existing' in kwargs:
            self.social_auth_user_dict = kwargs['existing']
        else:
            self.extra_data = None
            self.social_auth_user_dict = dict()
            self.social_auth_user_dict['mongodb_id'] = str(kwargs['user']._dict['_id'])
            self.social_auth_user_dict['is_provider_unicode'] = isinstance(kwargs['provider'], unicode)
            self.social_auth_user_dict['is_uid_unicode'] = isinstance(kwargs['uid'], unicode)
            if self.social_auth_user_dict['is_provider_unicode']:
                provider = kwargs['provider'].encode('ascii', 'ignore')
            else:
                provider = kwargs['provider']
            self.social_auth_user_dict['provider'] = provider
            if self.social_auth_user_dict['is_uid_unicode']:
                uid = kwargs['uid'].encode('ascii', 'ignore')
            else:
                uid = kwargs['uid']
            self.social_auth_user_dict['uid'] = uid
            self.social_auth_user_dict['access_token'] = ''
            self.social_auth_user_dict['extra_data'] = {}
            # there will be a second key holding the mongodb_id of the dict and a third for
            # searching with the username so that there are multiple way of retrieving it
            social_auth_user_secondary_key = '%s:%s' % (provider, uid)
            self.memcache_client = MemcachedClient(MEMCACHED_HOST)
            self.memcache_client.set(self.social_auth_user_dict['mongodb_id'], self.social_auth_user_dict)
            self.memcache_client.set(social_auth_user_secondary_key, str(kwargs['user']._dict['_id']))
            self.memcache_client.set(kwargs['user'].username, str(kwargs['user']._dict['_id']))

    def sync_and_get(self, name):
        """get the dict from memcache and then return the field"""
        mongodb_id = self.social_auth_user_dict['mongodb_id']
        self.social_auth_user_dict = SocialAuthUser.get_cached_social_auth_dict_for_mongodb_id(mongodb_id)
        return self.social_auth_user_dict[name]

    def set_and_cache(self, field, value):
        """set the new value and then cache the result"""
        mongodb_id = self.social_auth_user_dict['mongodb_id']
        self.social_auth_user_dict = SocialAuthUser.get_cached_social_auth_dict_for_mongodb_id(mongodb_id)
        self.social_auth_user_dict[field] = value
        self.flush_to_cache()

    def flush_to_cache(self):
        self.memcache_client.set(self.social_auth_user_dict['mongodb_id'], self.social_auth_user_dict)

    @staticmethod
    def get_cached_social_auth_dict_for_mongodb_id(mongodb_id):
        memcache_client = MemcachedClient(MEMCACHED_HOST)
        return memcache_client.get(mongodb_id)

    @staticmethod
    def delete_social_auth_form_cache(social_auth_user):
        # social_auth_user.memcache_client.delete()
        pass

    @staticmethod
    def get_cached_social_auth_dict_for_provider_and_uid(provider, uid):
        if isinstance(provider, unicode):
            provider = provider.encode('ascii', 'ignore')
        if isinstance(uid, unicode):
            uid = uid.encode('ascii', 'ignore')
        memcache_client = MemcachedClient(MEMCACHED_HOST)
        mongodb_id = memcache_client.get('%s:%s' % (provider, uid))
        social_auth_user = None
        if mongodb_id is not None:
            memcache_client.get(mongodb_id)
        return social_auth_user

    @property
    def access_token(self):
        log.info("Requested access token for user with id %s" % self.social_auth_user_dict['mongodb_id'])
        return self.social_auth_user_dict['access_token']

    @access_token.setter
    def access_token(self, value):
        log.info("Setting the access token %s for user with id %s" % (value, self.social_auth_user_dict['mongodb_id']))
        self.set_and_cache('access_token', value)

    @property
    def user(self):
        log.info("Requested access token for user with id %s" % self.social_auth_user_dict['mongodb_id'])
        mongodb_id = self.sync_and_get('mongodb_id')
        try:
            user = user_from_field('_id', ObjectId(mongodb_id))
            return user
        except UserNotFoundError:
            return None

    @property
    def provider(self):
        log.info("Requested provider for user with id %s" % self.social_auth_user_dict['mongodb_id'])
        provider = self.sync_and_get('provider')
        if self.social_auth_user_dict['is_provider_unicode']:
            provider = provider.encode('utf-8', 'ignore')
        return provider

    @provider.setter
    def provider(self, value):
        log.info("Setting the provider %s for user with id %s" % (value, self.social_auth_user_dict['mongodb_id']))
        if isinstance(value, unicode):
            value = value.encode('ascii', 'ignore')
            self.social_auth_user_dict['is_provider_unicode'] = True
        else:
            self.social_auth_user_dict['is_provider_unicode'] = False
        self.set_and_cache('provider', value)

    @property
    def uid(self):
        log.info("Requested uid for user with id %s" % self.social_auth_user_dict['mongodb_id'])
        uid = self.sync_and_get('uid')
        if self.social_auth_user_dict['is_uid_unicode']:
            uid = uid.encode('utf-8', 'ignore')
        return uid

    @uid.setter
    def uid(self, value):
        log.info("Setting the uid %s for user with id %s" % (value, self.social_auth_user_dict['mongodb_id']))
        if isinstance(value, unicode):
            value = value.encode('ascii', 'ignore')
            self.social_auth_user_dict['is_uid_unicode'] = True
        else:
            self.social_auth_user_dict['is_uid_unicode'] = False
        self.set_and_cache('uid', value)

    @property
    def extra_data(self):
        log.info("Requested extra data for user with email %s" % self.social_auth_user_dict['mongodb_id'])
        extra_data = self.sync_and_get('extra_data')
        return extra_data

    @extra_data.setter
    def extra_data(self, value):
        log.info("Setting the extra data %s for user with id %s" % (value, self.social_auth_user_dict['mongodb_id']))
        self.social_auth_user_dict['extra_data'].update(value)
        self.flush_to_cache()

    def get_backend(self, strategy=None):
        strategy = strategy or get_current_strategy()
        if strategy:
            return get_backend(strategy.get_backends(), self.provider)

    def refresh_token(self, strategy, *args, **kwargs):
        extra_data = self.sync_and_get('extra_data')
        token = extra_data.get('refresh_token') or extra_data.get('access_token')
        backend = self.get_backend(strategy)
        if token and backend and hasattr(backend, 'refresh_token'):
            backend = backend(strategy=strategy)
            response = backend.refresh_token(token, *args, **kwargs)
            access_token = response.get('access_token')
            refresh_token = response.get('refresh_token')

            if access_token or refresh_token:
                if access_token:
                    extra_data['access_token'] = access_token
                if refresh_token:
                    extra_data['refresh_token'] = refresh_token
                self.social_auth_user_dict['extra_data'].update(extra_data)
                self.flush_to_cache()

    def expiration_datetime(self):
        """Return provider session live seconds. Returns a timedelta ready to
        use with session.set_expiry().

        If provider returns a timestamp instead of session seconds to live, the
        timedelta is inferred from current time (using UTC timezone). None is
        returned if there's no value stored or it's invalid.
        """
        extra_data = self.sync_and_get('extra_data')
        if extra_data and 'expires' in extra_data:
            try:
                expires = int(extra_data.get('expires'))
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
        if extra_data is not None:
            self.extra_data = extra_data
        return True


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
