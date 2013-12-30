import zlib
import struct
import logging
import memcache
from Crypto.Cipher import AES
from time import time, sleep
import datetime
from pymongo import MongoClient
from pyramid.response import Response
import jwt, uuid
from contextlib import contextmanager
from copy import deepcopy
from pyramid.response import Response
from random import randrange
from base64 import urlsafe_b64encode, urlsafe_b64decode
import smtplib
from random import getrandbits
from email.utils import formatdate
import urllib

from mist.core.exceptions import *
from mist.core import config
from mist.core.model import User, User2UUID


log = logging.getLogger(__name__)


def params_from_request(request):
    """Get the parameters dict from request.

    Searches if there is a json payload or http parameters and returns
    the dict.

    """
    try:
        params = request.json_body
    except:
        params = request.params
    return params


def user_from_email(email):
    """Given request and email, initiate User from request settings
    and find user by email.

    """
    user = User()
    user.get_from_email(email)
    return user


def user_from_field(key, value):
    user = User()
    user.get_from_field(key, value)
    return user


def user_from_uuid(uuid):
    user2uuid = User2UUID()
    user2uuid.get_from_uuid(uuid)
    user = user_from_email(user2uuid.email)
    return user


def user_from_request(request, ext_auth=False, admin=False, redirect=False):
    """Given request, initiate User instance (mist.core.model.User)

    This will retrieve storage settings from request object and will create
    a User instance.

    First thing, it will search if user is logged in via session (cookies).
    In that case it will fetch the corresponding user's user object.

    If user isn't logged in via session and ext_auth is True, it will also
    search if the request contains params required for external authentication
    (standalone io to core) and try to get the corresponding user.

    If user isn't found, an UserUnauthorizedError will be raised. If user was
    obtained from external authentication and the credentials don't validate,
    an UserUnauthorizedError will be raised (in case user has a session, he
    has already authenticated).

    If admin is True, it will check if user obtained is an admin and will raise
    an AdminUnauthorizedError otherwise.

    If redirect is True and user wasn't in either session or ext_auth,
    redirect user to login. Once logged in, he will be redirected back to the
    page he was trying to visit the first time.

    If no exceptions were raised and no redirects made, it returns the user
    object.

    """

    auth_key = ''
    email = None

    # check if user has cookie session
    session = request.environ['beaker.session']
    if 'email' in session:
        email = session.get('su') or session['email']
    # check if user externally authenticating
    elif ext_auth:
        auth_key = params_from_request(request).get('auth_key')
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

    # if couldn't determine user identity
    if not email:
        # Redirect to login
        if redirect and not auth_key and request.method == 'GET':
            url = request.path
            query = "?" + request.query_string if request.query_string else ''
            return_to = urllib.quote(request.path + query)
            url = "/login?return_to=" + return_to
            raise RedirectError(url)
        raise UserUnauthorizedError()

    # instantiate user
    user = User()
    user.get_from_email(email)
    if not user:
        # user not found
        raise UserUnauthorizedError(email)

    # if external authentication used, please do authenticate!
    if auth_key:
        if hashed_password != user.password:
            raise UserUnauthorizedError()

    # check if admin
    if admin and user.role != 'Admin':
        raise AdminUnauthorizedError(user.email)

    return user


def create_ext_auth_key(user):
    return urlsafe_b64encode("%s:%s" % (user.email, user.password))


class CheckSumError(Exception):
    pass

def _lazysecret(secret, blocksize=32, padding='}'):
    """pads secret if not legal AES block size (16, 24, 32)"""
    if not len(secret) in (16, 24, 32):
        return secret + (blocksize - len(secret)) * padding
    return secret


def encrypt(plaintext, secret, lazy=True, checksum=True):
    """encrypt plaintext with secret
    plaintext   - content to encrypt
    secret      - secret to encrypt plaintext
    lazy        - pad secret if less than legal blocksize (default: True)
    checksum    - attach crc32 byte encoded (default: True)
    returns ciphertext
    """

    secret = _lazysecret(secret) if lazy else secret
    encobj = AES.new(secret, AES.MODE_CFB, 'q'*16)

    if plaintext.__class__ is unicode:
        plaintext = plaintext.encode('utf-8')

    if checksum:
        plaintext += struct.pack("i", zlib.crc32(plaintext))

    return encobj.encrypt(plaintext).encode('hex')


def decrypt(ciphertext, secret, lazy=True, checksum=True):
    """decrypt ciphertext with secret
    ciphertext  - encrypted content to decrypt
    secret      - secret to decrypt ciphertext
    lazy        - pad secret if less than legal blocksize (default: True)
    checksum    - verify crc32 byte encoded checksum (default: True)
    returns plaintext
    """

    secret = _lazysecret(secret) if lazy else secret

    encobj = AES.new(secret, AES.MODE_CFB, 'q'*16)
    plaintext = encobj.decrypt(ciphertext.decode('hex'))

    if checksum:
        crc, plaintext = (plaintext[-4:], plaintext[:-4])
        if not crc == struct.pack("i", zlib.crc32(plaintext)):
            raise CheckSumError("checksum mismatch")

    return plaintext


def clear_cache(key):
    """Clear cached response for key.

    """
    cache = memcache.Client(config.MEMCACHED_HOST)
    cache.delete(str(key))
    log.info("clearing cache for key %s" % key)


def log_event(email, **kwargs):
    """Log dict of the keyword arguments passed"""

    connection = MongoClient(config.MONGO_URI)
    logging = connection['mist'].logging
    kwargs['email'] = email
    kwargs['time'] = time()

    # prevent mongo encoding exception
    if kwargs.get('retVal', None).__class__ is Response:
        r = kwargs.get('retVal', None)
        kwargs['retVal'] = [r.status_code, r.body]

    try:
        logging.save(kwargs)
    except:
        log.warn("failed to log event: %s" % kwargs)


def get_log_events(email='', limit=0, newest=True, **kwargs):
    """Get logging events.

    email: email of user to whom the events correspond. empty email will
           return all user's log events
    limit: only return that many events. 0 doens't impose a limit
    newest: if true (default), return them in reverse chronological order
    kwargs: filter events by these fields.

    returns a cursor of dicts, each dict being a logged event

    """

    connection = MongoClient(config.MONGO_URI)
    logging = connection['mist'].logging

    if email:
        kwargs['email'] = email
    order = -1 if newest is True else None

    cursor = logging.find(kwargs).sort('time', order).limit(limit)

    return cursor


def zendesk_sso(user, return_to=''):
    payload = {
        'iat': int(time()),
        'jti': str(uuid.uuid1()),
        'name': str(user.first_name + ' ' + user.last_name),
        'email': user.email,
        'external_id' : str(user._dict.get('_id'))
    }
    subdomain = 'mistio'
    shared_key = 'm62Svl6f9uk66sPVY94IfSMybeWzmVyTlkmsCsRy49ZP4m61'
    token = jwt.encode(payload, shared_key)
    return "https://" + subdomain + ".zendesk.com/access/jwt?jwt=" + token + "&return_to=" + return_to


def core_wrapper(func):
    """This is a decorator function that wraps around certain mist.io.methods.

    It is mainly used to add log event capabilities to methods define in io,
    without the need to manually redefine them in core.

    """
    name = func.func_name
    if name == 'add_backend':
        def wrapped_func(*args, **kwargs):
            ret = func(*args, **kwargs)
            log_event(args[0].email, backend_id=ret, action=name)
            return ret
    elif name == 'delete_backend':
        def wrapped_func(*args, **kwargs):
            ret = func(*args, **kwargs)
            log_event(args[0].email, backend_id=args[1], action=name)
            return ret
    elif name in ['add_key', 'delete_key']:
        def wrapped_func(*args, **kwargs):
            ret = func(*args, **kwargs)
            log_event(args[0].email, key_id=args[1], action=name)
            return ret
    elif name in ['associate_key', 'disassociate_key']:
        def wrapped_func(*args, **kwargs):
            ret = func(*args, **kwargs)
            log_event(args[0].email, key_id=args[1], backend_id=args[2],
                      machine_id=args[3], action=name)  #FIXME Deploy
            return ret
    elif name == 'create_machine':
        def wrapped_func(*args, **kwargs):
            ret = func(*args, **kwargs)
            log_event(args[0].email, backend_id=args[1], machine_id=ret['id'],
                      action=name)
            return ret
    elif name == 'destroy_machine':
        def wrapped_func(*args, **kwargs):
            ret = func(*args, **kwargs)
            log_event(args[0].email, backend_id=args[1], machine_id=args[2],
                      action=name)
    # should also handle list_machines and set/delete machine metadata
    else:
        log.warning("Core_wrapper: %s unrecognised, will not wrap.", name)
        def wrapped_func(*args, **kwargs):
            return func(*args, **kwargs)
    return wrapped_func


def send_email(subject, body, recipients, sender=None):
    """Send email.

    subject: email's subject
    body: email's body
    recipients: an email address as a string or an iterable of email addresses
    sender: the email address of the sender. default value taken from config

    """
    if not sender:
        sender = config.EMAIL_FROM
    if isinstance(recipients, basestring):
        recipients = [recipients]
    headers = [
        "From: %s" % sender,
        "To: %s" % ", ".join(recipients),
        "Subject: %s" % subject,
        "Date: %s" % formatdate()
    ]
    message = "%s\r\n\r\n%s" % ("\r\n".join(headers), body)
    mail_settings = config.MAILER_SETTINGS                    
    host = mail_settings.get('mail.host')                     
    port = mail_settings.get('mail.port', '5555')             
    username = mail_settings.get('mail.username')             
    password = mail_settings.get('mail.password')             
    tls = mail_settings.get('mail.tls')                       
    try:
        server = smtplib.SMTP(host, port)
        if tls:
            server.starttls()
            server.login(username, password)
        ret = server.sendmail(sender, recipients, message)
        server.quit()
        return True
    except smtplib.SMTPException as exc:
        log.error("Could not send email! Error: %r", exc)
        return False


def ip_from_request(request):
    """Extract IP address from HTTP Request headers."""
    return (request.get('HTTP_X_REAL_IP') or
            request.get('HTTP_X_FORWARDED_FOR') or
            request.get('REMOTE_ADDR') or
            '0.0.0.0')


def curr_plan_as_dict(user):
    """Returns the current user plan as a dict to be sent to javascript.

    If no plan exists, it returns an empty dict.
    If a plan is expired, the has_expired flag is set.

    """
    if not user.plans:
        return {}
    plan = user.plans[-1]
    return {
        'title': plan.title,
        'started': plan.started,
        'expiration': plan.expiration,
        'promo_code': plan.promo_code,
        'has_expired': bool(plan.expiration and plan.expiration < time())
    }


def choose_monitor_server():
    """Returns the server responsible for monitoring the specified machine.

    Do some nifty balancing and return the IP of the relevant monitor server.
    TODO: Replace dummy code

    """
    connection = MongoClient(config.MONGO_URI)
    monitors = connection['mist'].monitors.find({'status': 'active'})
    log.debug("monitor = '%s' (%d)" % (monitors, monitors.count()))
    best_monitor = monitors[0]
    for monitor in monitors:
        if monitor['users'] < best_monitor['users']:
            best_monitor = monitor
    return best_monitor


def get_subscription_history(user):
    """Return the subscription history of the user.

    Returns a list of the subscription events for a user. The list contains
    dict with 'title', 'action' and 'time' fields. It is used to display
    a user's subscription history in the account page.

    """
    history = []
    for plan in user.plans:
        if plan.started:
            history.append({
                'title': plan.title,
                'action': 'started',
                'time': datetime.date.fromtimestamp(plan.started).isoformat()
            })
        if plan.expiration:
            action = 'expired' if plan.expiration < time() else 'will expire'
            history.append({
                'title': plan.title,
                'action': action,
                'time': datetime.date.fromtimestamp(plan.started).isoformat()
            })
    return history


def get_rand_token(bits=256):
    """Generate a random number of specified length and return its hex string.

    Default is to generate 256 bits = 32 bytes, resulting in a 64 characters
    token to be generated (since a byte needs 2 hex chars).

    """
    return hex(getrandbits(bits))[2:-1]
