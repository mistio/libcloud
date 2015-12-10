import urllib
import logging
import random
import string
from time import time

from mongoengine import DoesNotExist

from mist.io.exceptions import ConflictError
from mist.core.helpers import user_from_email, ip_from_request
from mist.core.exceptions import RedirectError, UserNotFoundError
from mist.core.exceptions import UserUnauthorizedError, AdminUnauthorizedError
from mist.core.exceptions import InternalServerError

from .models import SessionToken, ApiToken


log = logging.getLogger(__name__)


def migrate_old_api_token(request):
    """Migrate old API tokens (aka mist_1: email:token) to new ApiTokens"""

    # check if auth header with old api token format and migrate if needed
    auth_header = request.headers.get('Authorization', '').lower()
    if not auth_header:
        return
    parts = auth_header.split(" ", 1)
    mist_label = parts[0]
    if not mist_label.startswith('mist_'):
        return
    if len(parts) == 1:
        return
    api_version = mist_label[5:]
    header_content = parts[1]
    if api_version != "1":
        return
    parts = header_content.split(":")
    if len(parts) != 2:
        return
    email, mist_api_token = parts

    if not mist_api_token:
        return

    if len(mist_api_token) > 64:
        raise ValueError('Token is larger than 64 characters')

    # migrate old api token to new ApiToken if needed
    try:
        if len(mist_api_token) < 64:
            # if token is less than 64 characters then add 0's at the beginning
            # and search for that token
            padded_mist_api_token = '0' * (64 - len(mist_api_token)) + mist_api_token
            token = ApiToken.objects.get(token=padded_mist_api_token,
                                         migrated_short_token=True)
        else:
            token = ApiToken.objects.get(token=mist_api_token,
                                         migrated_short_token=False)
    except DoesNotExist:
        try:
            user = user_from_email(email)
        except UserNotFoundError:
            return
        if not user.mist_api_token or user.mist_api_token != mist_api_token:
            return

        # if token is shorter than 64 chars then add padding with 0's
        # and save it that way
        migrated_short_token = len(mist_api_token) < 64
        mist_api_token = '0' * (64 - len(mist_api_token)) + mist_api_token

        token = ApiToken(token=mist_api_token, user_id=user.get_id(),
                         name=get_random_name_for_token(user),
                         migrated_short_token=migrated_short_token,
                         ip_address=ip_from_request(request),
                         user_agent=request.user_agent)
        token.save()
    return token


def session_from_request(request):
    """Get SessionToken or ApiToken instance from request"""
    if 'session' in request.environ:
        return request.environ['session']
    session = migrate_old_api_token(request)
    if session is None:
        token_from_request = request.headers.get('Authorization', '').lower()
        if token_from_request:
            try:
                api_token = ApiToken.objects.get(
                    token=token_from_request
                )
                if api_token.is_valid():
                    session = api_token
                else:
                    raise UserUnauthorizedError("Invalid token")
            except DoesNotExist:
                raise UserUnauthorizedError("Unrecognized token")
    if session is None:
        try:
            session_token = SessionToken.objects.get(
                token=request.cookies.get('session.id')
            )
            if session_token.is_valid():
                session = session_token
        except DoesNotExist:
            pass
    if session is None:
        session = SessionToken(user_agent=request.user_agent,
                               ip_address=ip_from_request(request))
        session.save()
    request.environ['session'] = session
    return session


def user_from_request(request, admin=False, redirect=False):
    """Given request, initiate User instance (mist.core.model.User)

    First try to check if there is a valid api token header, else check if
    there is a valid cookie session, else raise UserUnauthorizedError.

    If admin is True, it will check if user obtained is an admin and will raise
    an AdminUnauthorizedError otherwise.

    If redirect is True and no valid api token or cookie session exists,
    redirect user to login. Once logged in, he will be redirected back to the
    page he was trying to visit the first time.

    If no exceptions were raised and no redirects made, it returns the user
    object.

    """
    token = session_from_request(request)
    user = token.get_user()
    if user is None:
        # Redirect to login
        if redirect and request.method == 'GET':
            if not isinstance(token, SessionToken):
                query = ''
                if request.query_string:
                    query = '?' + request.query_string
                return_to = urllib.quote(request.path + query)
                url = "/login?return_to=" + return_to
                raise RedirectError(url)
        raise UserUnauthorizedError()
    # check if admin
    if admin and user.role != 'Admin':
        raise AdminUnauthorizedError(user.email)
    return user


def user_from_session_id(session_id):
    """Returns user associated with given cookie session id"""
    try:
        user = SessionToken.objects.get(token=session_id).get_user()
        if user is not None:
            return user
    except DoesNotExist:
        pass
    raise UserUnauthorizedError()


def reissue_cookie_session(request, user_id='', su='', **kwargs):
    """Invalidate previous cookie session and issue a fresh one

    Params `user_id` and `su` can be instances of `User`, `user_id`s or emails.

    """
    # First invalidate the current empty session
    session = session_from_request(request)
    if not isinstance(session, SessionToken):
        raise Exception("Can not reissue an API token session.")
    session.invalidate()
    session.save()

    # Then search if there are previous sessions from the same ip and user agent
    # and invalidate them too.
    # this could potentially cause problems so it's commented out for now
    # other_sessions = SessionToken.objects(ip_address=ip_from_request(request),
    #                                       user_agent=request.user_agent)
    #
    # for session in other_sessions:
    #     if session.is_valid():
    #         session.invalidate()
    #         session.save()

    # And then issue the new session
    session = SessionToken()
    if user_id:
        session.set_user(user_id, effective=False)
    if su:
        session.set_user(su, effective=True)
    if kwargs.get('ttl') and kwargs.get('ttl') >= 0:
        session.ttl = kwargs['ttl']
    if kwargs.get('timeout') and kwargs.get('timeout') >= 0:
        session.timeout = kwargs['timeout']
    session.ip_address = ip_from_request(request)
    session.user_agent = request.user_agent
    session.save()
    request.environ['session'] = session
    return session


def update_current_session_with_authenticated_user(request, user):
    """
    This function is handy when using external authentication because there
    is no way of directly responding
    """
    log.info("Session token before is %s" % str(request.environ['session']))
    session = request.environ['session']
    session.touch()
    session.set_user(user)
    session.save()
    with user.lock_n_load():
        user.last_login = time()
        user.user_agent = request.user_agent
        user.save()
    log.info("Session token now is %s" % str(request.environ['session']))


def token_with_name_not_exists(user, name):
    api_tokens = ApiToken.objects(user_id=user.get_id(), name=name)
    for token in api_tokens:
        if token.is_valid():
            raise ConflictError('Token with name %s already exists' % name)


def get_random_name_for_token(user):
    # produce a random name and make sure that this will not fall in an
    # infinite loop. if it can't get a valid new name then throw an exception
    for _ in range(10000):
        xyz = ''.join(random.choice(string.digits) for _ in range(5))
        api_token_name = "api_token_" + xyz
        try:
            token_with_name_not_exists(user, api_token_name)
            return api_token_name
        except ConflictError:
            pass
    raise InternalServerError('Could not produce random api token name for '
                              'user %s' % user.email)
