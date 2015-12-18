from pyramid.request import Request, Response

from mist.core.auth.models import SessionToken, ApiToken
from mist.core.auth.methods import session_from_request


class AuthMiddleware(object):
    def __init__(self, app):
        self.app = app

    def __call__(self, environ, start_response):
        request = Request(environ)
        session_from_request(request)

        def session_start_response(status, headers, exc_info=None):
            session = environ['session']  # reload in case it was reissued
            if isinstance(session, SessionToken):
                if not session.last_accessed_at:
                    cookie = 'session.id=%s' % session.token
                    headers.append(('Set-Cookie', cookie))
            # ApiTokens with 'dummy' in name are handed out by session from
            # request function when the api token is not correct, to prevent
            # csrf checks by the CsrfMiddleware but allow calls to function that
            # don't require authentication. When the response is sent out
            # they are to be thrown away, not saved.
            if not (isinstance(session, ApiToken) and 'dummy' in session.name):
                session.touch()
                session.save()
            return start_response(status, headers, exc_info)

        return self.app(environ, session_start_response)
