import requests

from mist.io.tests.api.conftest import *

from mist.core.helpers import user_from_email

from mist.core.tests.api.core import MistCoreApi

from mist.core.auth.models import get_secure_rand_token


@pytest.fixture
def mist_core():
    return MistCoreApi(config.MIST_URL)


@pytest.fixture
def fresh_api_token():
    print "\n>>> Producing new api token!"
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
    _user.mist_api_token = _fresh_api_token
    _user.save()

    def fin():
        print "\n>>> Cleaning up user's token"
        _user.mist_api_token = ""
        _user.save()
    request.addfinalizer(fin)
    return _user


@pytest.fixture
def user_with_short_api_token(request):
    _user_with_api_token = user_with_api_token(request)
    print "\n>>> Shortening user's api token"
    _user_with_api_token.mist_api_token = _user_with_api_token.mist_api_token[:-1]
    _user_with_api_token.save()
    return _user_with_api_token


@pytest.fixture
def user_with_empty_password(request):
    _user = user()
    _password1 = password1()
    print "\n>>>  Removing password from user %s" % _user.email
    _user.password = ''
    _user.save()

    def fin():
        print "\n>>>  Readding password to user %s" % _user.email
        _user.set_password(_password1)
        _user.save()
    request.addfinalizer(fin)
    return _user


@pytest.fixture(scope='module')
def valid_api_token(request):

    return common_valid_api_token(request, email=email(), password=password1())


@pytest.fixture(scope='module')
def owner_valid_api_token(request):
    email = owner_email()
    password = owner_password()

    return common_valid_api_token(request, email=email, password=password)



@pytest.fixture(scope='module')
def member_valid_api_token(request):
    email = member_email()
    password = member_password()

    return common_valid_api_token(request, email=email, password=password)


def common_valid_api_token(request, email, password):
    _mist_core = mist_core()
    response = _mist_core.check_auth(email=email, password=password).post()
    assert response.status_code == requests.codes.ok, response.content
    assert response.json().get('token', None) is not None
    assert response.json().get('id', None) is not None
    api_token = response.json().get('token', None)
    api_token_id = response.json().get('id', None)

    def fin():
        _response = _mist_core.revoke_token(api_token=api_token,
                                            api_token_id=api_token_id).delete()
        assert _response.status_code == requests.codes.ok, _response.content

    request.addfinalizer(fin)
    return api_token