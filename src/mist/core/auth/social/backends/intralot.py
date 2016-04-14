from jose import jwt
from jose import constants

from requests import get
from requests import codes
from requests.auth import HTTPBasicAuth

from mist.core import config

from social.exceptions import AuthFailed
from social.backends.oauth import BaseOAuth2

from mist.core.exceptions import ServiceUnavailableError


class IntralotOAuth2(BaseOAuth2):

    name = 'intralot-oauth2'

    SCOPE_SEPARATOR = ','
    ACCESS_TOKEN_METHOD = 'POST'
    AUTHORIZATION_URL = config.INTRALOT_OAUTH2_AUTHORIZATION_URL
    ACCESS_TOKEN_URL = config.INTRALOT_OAUTH2_ACCESS_TOKEN_URL
    EXTRA_DATA = [
        ('expires_in'),
        ('refresh_token'),
    ]

    def auth_complete_credentials(self):
        username = config.SOCIAL_AUTH_KEYS['SOCIAL_AUTH_INTRALOT_OAUTH2_KEY']
        password = config.INTRALOT_OAUTH2_COMPLETE_PASSWORD
        return HTTPBasicAuth(username=username, password=password)

    def auth_complete_params(self, state=None):
        params = super(IntralotOAuth2, self).auth_complete_params(state=state)
        if 'client_secret' in params:
            del params['client_secret']
        return params

    def user_data(self, access_token, *args, **kwargs):
        """Loads user data from service"""
        if 'jti' not in kwargs['response']:
            raise AuthFailed('No jti provided with the JWToken')
        jti = kwargs['response']['jti']
        alg, key = self._get_jwt_verification_alg_and_key()
        alg = self._translate_algorithm(alg)
        data = jwt.decode(access_token, key, algorithms=[alg])
        if jti != data['jti']:
            raise AuthFailed('Jti in the JWToken was different than the one '
                             'returned from the oauth server')

        return {'jwt_data': data}

    def _get_jwt_verification_alg_and_key(self):
        url = config.INTRALOT_JWT_KEY_URL
        response = get(url)
        if response.status_code != codes.ok:
            raise AuthFailed('Jws key url did not work'
                             '(%s)' % repr(response.content))
        rjson = response.json()
        return rjson['alg'], rjson['value']

    def _translate_algorithm(self, alg):
        """
        Translate algorithm from Intralot API into something recognisable from
        jwt verification library
        """
        if alg == 'SHA256withRSA':
            alg = constants.ALGORITHMS.RS256
        elif alg == 'SHA384withRSA':
            alg = constants.ALGORITHMS.RS384
        elif alg == 'SHA512withRSA':
            alg = constants.ALGORITHMS.RS512
        return alg

    def get_user_details(self, response, *args, **kwargs):
        user_details_response = get(
            config.INTRALOT_OAUTH2_EXTRA_USER_DATA_API_CALL,
            headers={
                'Accept': 'application/json',
                'Authorization': 'bearer ' + response['access_token']
            })
        if user_details_response.status_code != codes.ok:
            raise ServiceUnavailableError('Could not get extra user details'
                                          ' from %s' % config.INTRALOT_OAUTH2_EXTRA_USER_DATA_API_CALL)
        return user_details_response.json()

    def get_user_id(self, details, response, *args, **kwargs):
        return response['jwt_data']['user_name']
