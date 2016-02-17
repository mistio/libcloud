import pytest

from mist.io.tests import config

from mist.core.tests.api.core import MistCoreApi

from mist.core.helpers import get_secure_rand_token, user_from_email


@pytest.fixture
def pretty_print(request):
    print "\n============================================================"
    print " ".join([word.capitalize() for word in request.function.__name__.split('_')])

    def fin():
        print "\n============================================================"

    request.addfinalizer(fin)
    return 'bla'


@pytest.fixture
def email():
    return config.EMAIL


@pytest.fixture
def password1():
    return config.PASSWORD1


@pytest.fixture
def password2():
    return config.PASSWORD2


@pytest.fixture
def mist_core():
    return MistCoreApi(config.MIST_URL)


@pytest.fixture
def fresh_api_token():
    print "\n>>> Producing new api token"
    return get_secure_rand_token()


@pytest.fixture(scope='session')
def user():
    _email = email()
    print "\n>>> Getting user with email %s from db" % _email
    return user_from_email(_email)


@pytest.fixture
def user_with_api_token(request):
    _user = user()
    _fresh_api_token = fresh_api_token()
    print "\n>>> Adding new api token to user in the db"
    with _user.lock_n_load():
        _user.mist_api_token = _fresh_api_token
        _user.save()

    def fin():
        print "\n>>> Cleaning up user's token"
        with _user.lock_n_load():
            _user.mist_api_token = ""
            _user.save()
    request.addfinalizer(fin)
    return _user


@pytest.fixture
def user_with_short_api_token(request):
    _user_with_api_token = user_with_api_token(request)
    print "\n>>> Shortening user's api token"
    with _user_with_api_token.lock_n_load():
        _user_with_api_token.mist_api_token = _user_with_api_token.mist_api_token[:-1]
        _user_with_api_token.save()
    return _user_with_api_token


@pytest.fixture
def user_with_empty_password(request):
    _user = user()
    _password1 = password1()
    print "\n>>>  Removing password from user %s" % _user.email
    with _user.lock_n_load():
        _user.password = ''
        _user.save()

    def fin():
        print "\n>>>  Readding password to user %s" % _user.email
        with _user.lock_n_load():
            _user.set_password(_password1)
            _user.save()
    request.addfinalizer(fin)
    return _user
