import mist.core.config
import mist.core.user.models
import mist.core.user.methods

from time import time
import mongoengine as me

from mist.core.helpers import log_event
from mist.core.helpers import send_email
from mist.core.helpers import ip_from_request
from mist.core.helpers import user_from_email

from mist.core.auth.social.methods import fix_unicode_or_none

from social.storage.base import BaseStorage
from social.storage.base import UserMixin

from social.exceptions import AuthAlreadyAssociated

import logging
log = logging.getLogger(__name__)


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
        Check if User exists and return the object, otherwise return None.
        """
        log.info('Social auth library asked if user exists with args: %s' %
                 str(kwargs))
        user = None
        if 'username' in kwargs:
            try:
                user = mist.core.user.models.User.objects.get(email=kwargs['username'])
                log.info('User has been found with email %s' % kwargs['username'])
            except me.DoesNotExist:
                pass
        if user is None and 'email' in kwargs:
            try:
                user = mist.core.user.models.User.objects.get(email=kwargs['email'])
                log.info('User has been found with email %s' % kwargs['email'])
            except me.DoesNotExist:
                pass
        if 'verified_emails' in kwargs:
            for email in kwargs['verified_emails']:
                try:
                    user = mist.core.user.models.User.objects.get(email=email)
                    log.info('User has been found with email %s' % email)
                    break
                except me.DoesNotExist:
                    pass

        if user is None:
            log.info('User has not been found')
        else:
            if user.status == 'pending':
                user.status = 'confirmed'
                user.save()

        return user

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

        log_event(
            owner_id=user.id,
            user_id=user.id,
            first_name=user.first_name,
            last_name=user.last_name,
            company=user.feedback.company_name,
            request_method=request.method,
            request_path=request.path,
            request_ip=ip_from_request(request),
            user_agent=request.user_agent,
            event_type='request',
            action='register',
            authentication_provider=fix_unicode_or_none(backend.name),
            user_url=user_url
        )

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
            social_auth_user = mist.core.user.models.SocialAuthUser.objects.get(
                provider=provider,
                uid=uid)
            log.info('Social auth user id %s from provider %s has been '
                     'found' % (uid, provider))
            return social_auth_user
        except me.DoesNotExist:
            pass
        return None

    @classmethod
    def get_social_auth_for_user(cls, user, provider=None, uid=None):
        """Return all the UserSocialAuth instances for given user"""
        log.info('Social auth library requested the social auths for user %s,'
                 ' %s, %s' % (user.email, provider, uid))
        query_args = {}
        # uid is actually the id of the SocialAuthUser object we are looking for
        if uid is not None:
            query_args.update({'id': fix_unicode_or_none(uid)})
        if user is not None:
            query_args.update({'user_id': user.id})
        if provider is not None:
            query_args.update({'provider': fix_unicode_or_none(provider)})

        social_auth_users = []
        for scu in mist.core.user.models.SocialAuthUser.objects(**query_args):
            social_auth_users.append(scu)
        log.info("Returning %s instances of SocialAuthUsers" % len(
            social_auth_users))
        return social_auth_users

    @classmethod
    def create_social_auth(cls, user, uid, provider, **kwargs):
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
        social_auth_user.uid = uid
        social_auth_user.user = user

        social_auth_user.save()

        log.info("Created new SocialAuthUserInstance %s" % str(
            social_auth_user.as_dict()))

        return social_auth_user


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
