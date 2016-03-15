from social.backends.oauth import BaseOAuth2

from mist.core import config


class IntralotOAuth2(BaseOAuth2):

    name = 'intralot-oauth2'

    SCOPE_SEPARATOR = ','
    ACCESS_TOKEN_METHOD = 'POST'
    AUTHORIZATION_URL = config.INTRALOT_OAUTH2_AUTHORIZATION_URL
    ACCESS_TOKEN_URL = config.INTRALOT_OAUTH2_ACCESS_TOKEN_URL

    pass
