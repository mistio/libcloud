import logging


from social.utils import build_absolute_uri
from memcache import Client as MemcachedClient
from mist.core.model import User, UserNotFoundError, SocialAuthUser
from social.apps.pyramid_app.utils import get_helper
from mist.core.config import CORE_URI, MEMCACHED_HOST
from social.storage.base import UserMixin, BaseStorage
from social.strategies.pyramid_strategy import PyramidStrategy
from mist.core.helpers import user_from_field, user_from_request
from mist.core.exceptions import UserUnauthorizedError, RedirectError
from mist.io.exceptions import NotFoundError
from social.exceptions import AuthAlreadyAssociated, AuthException, AuthForbidden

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
        social_auth_user = None
        try:
            social_auth_user = SocialAuthUser().get_from_multiple_fields(provider=provider, uid=uid)
        except NotFoundError:
            pass
        return social_auth_user

    @classmethod
    def get_social_auth_for_user(cls, user, provider=None, uid=None):
        """Return all the UserSocialAuth instances for given user"""
        ipdb.set_trace()
        log.info('Social auth library asked for the social auth for user %s, %s, %s')
        try:
            social_auth_users = SocialAuthUser.get_all_social_auth_instances_for_user(str(user._dict['_id']))
        except NotFoundError:
            social_auth_users = None
        return social_auth_users

    @classmethod
    def create_social_auth(cls, user, uid, provider):
        """Create a UserSocialAuth instance for given user"""
        ipdb.set_trace()
        log.info(
            'Social auth library requested to crete a SocialAuthUserModel '
            'with %s, %s, %s provider %s and uid %s' % (user.first_name, user.last_name, user.email, provider, uid))
        social_auth_user = SocialAuthUser()
        social_auth_user.user = user
        social_auth_user.provider = provider
        social_auth_user.uid = uid
        with social_auth_user.lock_n_load:
            social_auth_user.save()
        return social_auth_user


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
