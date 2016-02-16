import requests

from mist.io.tests import config
from mist.core.auth.models import ApiToken


def test_001_simple_api_token_test(mist_core, user_with_api_token):
    print "\n============================================================"
    mist_api_token_string = "mist_1 " + config.EMAIL + \
                            ":" + user_with_api_token.mist_api_token
    print "\n>>>  Pinging core with old api token"
    response = mist_core.ping(mist_api_token_string).post()
    assert response.status_code == requests.codes.ok
    token = ApiToken.objects.get(token=user_with_api_token.mist_api_token)
    assert token.get_user().get_id() == user_with_api_token.get_id(), \
        'ApiToken user is different than the actual user'
    response = mist_core.ping(mist_api_token_string).post()
    assert response.status_code == requests.codes.ok
    print "Success!!!!"
    print "============================================================"


def test_002_short_api_token_test(mist_core, user_with_short_api_token):
    print "\n============================================================"
    mist_api_token_string = "mist_1 " + config.EMAIL +\
                            ":" + user_with_short_api_token.mist_api_token
    print "\n>>>  Pinging core with short old api token"
    response = mist_core.ping(mist_api_token_string).post()
    assert response.status_code == requests.codes.ok
    token = ApiToken.objects.get(token=
                                 '0' + user_with_short_api_token.mist_api_token)
    assert token.get_user().get_id() == user_with_short_api_token.get_id(), \
        'ApiToken user is different than the actual user'
    print "Success!!!!"
    print "============================================================"
