"""Mist Core Methods

Here is where all the logic exists. All operations are implemented here.
They use model classes defined in mist.core.methods.

Here there should be no references to request, session, http redirects, 
mongo, memcache. Request and session are pyramid related and only 
referenced in views. Mongo and memcache are persistance related and 
only referenced in dal. Here there should only exist pure python
functions operating on objects imported from mist.core.methods.
"""


from helpers import urlsafe_b64decode



class BaseError(Exception):
    """Subclass me!"""
    code = 0
    msg = 'Base Error'
    
    def __init__(self, msg=''):
        super(BaseError, self).__init__(msg or self.msg)

    def __repr____(self):
        return super(BaseError, self).__repr__() + " (%d)" % self.code


class BadRequestError(BaseError):
    code, msg = 400, 'Bad Request'


class UnauthorizedError(BaseError):
    code, msg = 401, 'Not Authorized'


class PaymentRequiredError(BaseError):
    code, msg = 402, 'Payment Required'


class Forbidden(BaseError):
    code, msg = 403, 'Forbidden'


class NotFoundError(BaseError):
    code, msg = 404, 'Not Found'


class MethodNotAllowedError(BaseError):
    code, msg = 405, 'Method Not Allowed'


class InternalServerError(BaseError):
    code, msg = 500, 'Internal Server Error'


def user_from_email(request, email):
    """Given request and email, initiate User from request settings
    and find user by email.
    """
    memcache_host = request.registry.settings['memcached_host']
    mongo_uri = request.registry.settings['mongo_uri']
    user = User(mongo_uri, memcache_host)
    user.get_from_email(email)
    return user or None


def user_from_request(request, ext_auth=False):
    """Given request initiate User object from request settings
    and search for user in session or optionally external authentication.
    This function authenticates the user before returning.
    """
    
    session = request.environ['beaker.session']
    memcache_host = request.registry.settings['memcached_host']
    mongo_uri = request.registry.settings['mongo_uri']
    hashed_password = ''
    if 'email' in session:
        email = session.get('su') or session['email']
    elif ext_auth:
        try:
            auth_key = request.json_body.get('auth_key')
        except:
            auth_key = request.params.get('auth_key')
        auth_key = str(auth_key)  # we want string, not unicode
        try:
            decoded_auth_key = urlsafe_b64decode(auth_key)
        except:
            log.error("Auth key is not properly urlsafe_b64encoded.")
        else:
            log.debug("auth key = '%s' , b64_decoded = '%s'"
                      % (auth_key, urlsafe_b64decode(auth_key)))
            if decoded_auth_key:
                parts = decoded_auth_key.split(':')
                if len(parts) == 2:
                    email, hashed_password = parts
                    log.debug("email:'%s', password:'%s'"
                              % (email, hashed_password))

    user = None
    if email:
        user = User(mongo_uri, memcache_host)
        user.get_from_email(email)

        # if external authentication used, please do authenticate!
        if user and hashed_password:
            if hashed_password != user.password:
                user = None
    return user or None
