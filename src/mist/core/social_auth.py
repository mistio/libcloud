import logging

import ipdb

from mist.core.config import CORE_URI
from bson.objectid import ObjectId
from social.storage.base import UserMixin
from memcache import Client as MemcacheClient
from mist.core.model import User, UserNotFoundError
from mist.core.config import MEMCACHED_HOST
from social.utils import build_absolute_uri
from social.apps.pyramid_app.utils import get_helper
from social.strategies.pyramid_strategy import PyramidStrategy

log = logging.getLogger(__name__)

def login_user(backend, user, user_social_auth):
    backend.strategy.session_set('user_id', user.id)

def login_required(request):
    return getattr(request, 'user', None) is not None

class MistSocialUserMixin(UserMixin):

    ################################################################
    # Functions for creating and administering mist.core.model.Users
    ################################################################

    @classmethod
    def changed(cls, user):
        """The given user instance is ready to be saved"""
        # maybe there should be a wrapper that gets the values and these are flushed to the actual object
        ipdb.set_trace()
        log.info('Social auth library said that user %s, %s, %s should be saved' % (user.first_name, user.last_name, user.email))
        with user.lock_n_load():
            user.save()

    @classmethod
    def get_username(cls, user):
        """Return the username for given user"""
        ipdb.set_trace()
        log.info('Social auth library requested for the username. Returning: %s' % user.username)
        # raise NotImplementedError('Implement in subclass')
        return user.username

    @classmethod
    def user_model(cls, **kwargs):
        """Return the user model"""
        ipdb.set_trace()
        log.info('Social auth library requested for user model with args %s' % str(kwargs))
        return User()

    @classmethod
    def username_max_length(cls):
        """Return the max length for username. This is a random number large enough to make sure
        that there won't be any problems because StrField is a custom class in mist.io.dal that
        we have created and MongoDB doesn't have a specific threshold apart from the fact tha each
        document must not be larger than 16mb"""
        ipdb.set_trace()
        return 250

    @classmethod
    def allowed_to_disconnect(cls, user, backend_name, association_id=None):
        """Return if it's safe to disconnect the social account for the
        given user"""
        ipdb.set_trace()
        log.info("Social auth library asks if it's ok to disconnect user %s, %s, %s" % user.first_name, user.last_name, user.email)
        return True

    @classmethod
    def disconnect(cls, **kwargs):
        """Disconnect the social account for the given user"""
        log.info('Social auth library asked to disconnect user with args %s' % str(kwargs))

    @classmethod
    def user_exists(cls, *args, **kwargs):
        """
        Return True/False if a User instance exists with the given arguments.
        Arguments are directly passed to filter() manager method.
        """
        ipdb.set_trace()
        log.info('Social auth library asked if user exists with args: %s' % str(kwargs))
        if 'username' in kwargs:
            field = 'username'
            value = kwargs['username']
        elif 'email' in kwargs:
            field = 'email'
            value = kwargs['email']
        else:
            return False
        try:
            user = User()
            user.get_from_field(field, value)
        except UserNotFoundError:
            return False
        return True

    @classmethod
    def create_user(cls, username, email=None):
        """Create a user with given username and (optional) email"""
        ipdb.set_trace()
        log.info('Social auth library asked to create a user with email %s and username %s' % (email, username))
        if email is None:
            raise ValueError('email is none')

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
        return User().get_from_email(email)

    ##########################################################
    # Functions for creating and administering SocialAuthUsers
    ##########################################################

    @classmethod
    def get_social_auth(cls, provider, uid):
        """Return UserSocialAuth for given provider and uid"""
        ipdb.set_trace()
        log.info('Social auth library request Social auth user with %s and %s' % (provider, uid))
        return MemcacheClient(MEMCACHED_HOST).memcache.get('%s:%s' % (provider, uid))

    @classmethod
    def get_social_auth_for_user(cls, user, provider=None, id=None):
        """Return all the UserSocialAuth instances for given user"""
        ipdb.set_trace()
        log.info('Social auth library asked for the social auth for user %s, %s, %s')
        memcache_client = MemcacheClient(MEMCACHED_HOST)
        memcache_key = memcache_client.get(user.email)
        return memcache_client.get(memcache_key)

    @classmethod
    def create_social_auth(cls, user, uid, provider):
        """Create a UserSocialAuth instance for given user"""
        ipdb.set_trace()
        log.info('Social auth library requested to crete a SocialAuthUserModel with %s, %s, %s provider %s and uid %s' % (user.first_name, user.last_name, user.email, provider, uid))
        social_auth_user_model = SocialAuthUserModel()
        social_auth_user_model.uid = uid
        social_auth_user_model.provider = provider
        # we will not keep the user itself but a his id so that
        # the SocialAuthUserModel can be saved in memcache
        social_auth_user_model.user_mongo_id = str(user._dict['_id'])
        social_auth_user_model.user = None
        # saving the SocialAuthUserModel in memcache with key provider:uid
        # and the key itself will be saved with key email
        memcache_client = MemcacheClient(MEMCACHED_HOST)
        social_auth_user_memcache_key = '%s:%s' % (provider, uid)
        memcache_client.set(social_auth_user_memcache_key, social_auth_user_model)
        memcache_client.set(user.email, social_auth_user_memcache_key)
        return social_auth_user_model


class SocialAuthUserModel:

    user_mongo_id = None
    # __user = None
    provider = ''
    uid = None
    extra_data = None

    @property
    def user(self):
        if self.user_mongo_id is None:
            return None
        return User().get_from_field('_id', ObjectId(self.user_mongo_id))

    @user.setter
    def user(self, value):
        if value is None:
            self.user_mongo_id = None
        self.user_mongo_id = str(value._dict['_id'])


class BeakerStrategy(PyramidStrategy):
    """
    a class that overrides the PyramidStrategy and handles the integration with beaker session
    """

    def session_get(self, name, default=None):
        """Return session value for given key"""
        ipdb.set_trace()
        session = self.request.environ['beaker.session']
        value = session[name] if name is not None and name in session else default
        return value

    def session_set(self, name, value):
        """Set session value for given key"""
        ipdb.set_trace()
        if name is not None:
            session = self.request.environ['beaker.session']
            session[name] = value
            session.save()

    def session_pop(self, name):
        """Pop session value for given key"""
        ipdb.set_trace()
        session = self.request.environ['beaker.session']
        if name is not None and name in session:
            del session[name]
            session.save()

    def build_absolute_uri(self, path=None):
        """Build absolute URI with given (optional) path"""
        ipdb.set_trace()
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
