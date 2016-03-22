from jose import jwt

from mist.core import config

from requests.auth import *

from social.backends.oauth import BaseOAuth2


class IntralotOAuth2(BaseOAuth2):

    name = 'intralot-oauth2'

    SCOPE_SEPARATOR = ','
    ACCESS_TOKEN_METHOD = 'POST'
    AUTHORIZATION_URL = config.INTRALOT_OAUTH2_AUTHORIZATION_URL
    ACCESS_TOKEN_URL = config.INTRALOT_OAUTH2_ACCESS_TOKEN_URL

    def auth_complete_credentials(self):
        username = config.SOCIAL_AUTH_KEYS['SOCIAL_AUTH_INTRALOT_OAUTH2_KEY']
        password = config.SOCIAL_AUTH_KEYS['SOCIAL_AUTH_INTRALOT_OAUTH2_SECRET']
        return HTTPBasicAuth(username=username, password='a')

    def auth_complete_params(self, state=None):
        params = super(IntralotOAuth2, self).auth_complete_params(state=state)
        if 'client_secret' in params:
            del params['client_secret']
        return params

    def user_data(self, access_token, *args, **kwargs):
        """Loads user data from service"""
        # import ipdb
        # ipdb.set_trace()
        # jti = kwargs['response']['jti']
        key = config.SOCIAL_AUTH_KEYS['SOCIAL_AUTH_INTRALOT_OAUTH2_SECRET']
        data = jwt.decode(access_token, key, algorithms=['HS256', 'RS256'])
        return data
