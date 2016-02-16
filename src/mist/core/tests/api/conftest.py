import pytest

from mist.io.tests import config

from mist.core.tests.api.core import MistCoreApi

from mist.core.helpers import get_secure_rand_token, user_from_email


@pytest.fixture
def mist_core():
    return MistCoreApi(config.MIST_URL)


@pytest.fixture
def fresh_api_token():
    print "\n>>> Producing new api token"
    return get_secure_rand_token()


@pytest.fixture(scope='session')
def user():
    print "\n>>> Getting user with email %s from db" % config.EMAIL
    return user_from_email(config.EMAIL)


@pytest.fixture
def user_with_api_token(request, user, fresh_api_token):
    print "\n>>> Adding new api token to user in the db"
    with user.lock_n_load():
        user.mist_api_token = fresh_api_token
        user.save()

    def fin():
        print "\n>>> Cleaning up user's token"
        with user.lock_n_load():
            user.mist_api_token = ""
            user.save()
    request.addfinalizer(fin)
    return user


@pytest.fixture
def user_with_short_api_token(user_with_api_token):
    print "\n>>> Shortening user's api token"
    with user_with_api_token.lock_n_load():
        user_with_api_token.mist_api_token = user_with_api_token.mist_api_token[:-1]
        user_with_api_token.save()
    return user_with_api_token
