from pyramid.request import Request, Response

from mist.core.auth.models import SessionToken
from mist.core.exceptions import UserUnauthorizedError
from mist.core.auth.methods import session_from_request


class AuthMiddleware(object):
    def __init__(self, app):
        self.app = app

    def __call__(self, environ, start_response):
        request = Request(environ)
        try:
            # this call will also add the session to the request.environ
            # if it's not there
            session_from_request(request)
        except UserUnauthorizedError as e:
            start_response('401 Unauthorized', [('Content-Type', 'text/html')])
            return str(e)

        def session_start_response(status, headers, exc_info=None):
            session = environ['session']  # reload in case it was reissued
            if isinstance(session, SessionToken):
                if not session.last_accessed_at:
                    cookie = 'session.id=%s' % session.token
                    headers.append(('Set-Cookie', cookie))
            session.touch()
            session.save()
            return start_response(status, headers, exc_info)

        return self.app(environ, session_start_response)
