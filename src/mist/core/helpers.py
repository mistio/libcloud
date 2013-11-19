import zlib
import struct
import logging
import memcache
from Crypto.Cipher import AES
from time import time, sleep
from pymongo import MongoClient
from pyramid.response import Response
import jwt, uuid
from contextlib import contextmanager
from copy import deepcopy
from pyramid.response import Response
from random import randrange
from base64 import urlsafe_b64encode, urlsafe_b64decode

log = logging.getLogger('mist.core.helpers')


@contextmanager
def get_user(request, readonly=False, refresh=False, ext_auth=False, email=''):
    """Use it like this:
        with get_user(request) as user:
            code....
    It will automagically clean up and save the data to the session and
    the database.
    If email argument is passed, it tries to lookup user based on email.
    Otherwise it checks to see if user is logged in (user in session).
    If that fails and if ext_auth is set to True, it tries to authenticate
    the user using an auth_key (io speaking to core).
    If readonly is set to True, no writes will be performed.
    
    """
    
    # This is supposed to work with the 'with' statement.
    # You do a :
    # with get_user as user:
    #      do_stuff
    # When the with statement is used, the part up until the yield is run
    # and the value yielded is stored in the [as variable]. When the with
    # block is exited in **any** way, the part after the yield statement
    # is executed. Any exception happening in the with block, will be
    # caught in this generator function. About how this works, see also:
    # http://docs.python.org/release/2.5/whatsnew/pep-343.html
    # By making this part of code a bit more complicated, we make many
    # other functions a lot simpler.
    
    try:
        cache_host = request.registry.settings['memcached_host']
        cache = memcache.Client(cache_host)
        session = request.environ['beaker.session']
        lock_key = ''
        user = {}

        # STEP 1: Find the user (identified by email)
        ext_auth_used = False
        su_flag = False
        # if user email is not specifically given (email opt arg not set)
        if not email:
            # check if user logged in (session)
            if 'email' in session:
                if session.get('su'):
                    email = session['su']
                    su_flag = True
                else:
                    email = session['email']
            # check if user authenticating remotely (via auth_key)
            elif ext_auth:
                try:
                    auth_key = request.json_body.get('auth_key')
                except:
                    auth_key = request.params.get('auth_key')
                auth_key = str(auth_key) # we want string, not unicode
                try:
                    decoded_auth_key = urlsafe_b64decode(auth_key)
                except:
                    log.error("Auth key is not properly urlsafe_b64encoded.")
                else:
                    log.debug("auth key = '%s' , b64_decoded = '%s'" % (auth_key, urlsafe_b64decode(auth_key)))
                    if decoded_auth_key:
                        parts = decoded_auth_key.split(':')
                        if len(parts) == 2:
                            email, hashed_password = parts
                            log.debug("email:'%s', password:'%s'" %(email, hashed_password))
                            ext_auth_used = True

        if email:
            # STEP 2: Lock the user
            # locking in memcache (only if write access <=> not readonly)
            if not readonly:
                lock_key = str("%s:%s" % (email, 'lock')) # 1 lock/user
                log.debug("lock_key='%s'" % lock_key)
                lock_value = "%x" % time()
                times = 0
                while cache.get(lock_key):
                    if not times:
                        log.debug("Lock is set, sleeping.")
                    sleep(0.1)
                    times += 1
                    if times == 100:
                        log.critical("Hey, I've been waiting for a lock for 10secs! I'll brake the fucking lock!")
                        break;
                cache.set(lock_key, lock_value)
                if times:
                    log.debug("Slept for %.1f secs and then acquired write lock." % (times*0.1))
                else:
                    log.debug("Acquired write lock.")
            else:
                log.debug("Get_user readonly so no lock needed.")
            
            # STEP 3: Load the user
            # search for user in memcache
            user_key = str("%s:%s" % (email, 'user'))
            user = cache.get(user_key) or {}
            
            # only set up mongo conn if needed
            # if forced to refresh from mongo, or write access, or not in cache
            if refresh or not readonly or not user:
                mongo_uri = request.registry.settings['mongo_uri']
                connection = MongoClient(mongo_uri)
                db = connection['mist']
                users = db.users
            
            # if forced to refresh or user not cached, fetch from db
            if refresh or not user:
                user = users.find_one({'email': email}) or {}
                if user:
                    cache.set(user_key, user)
            
            # if remote auth, don't forget to actually authenticate
            if ext_auth_used:
                if hashed_password != user['password']:
                    user = {}
                    
        user_copy = deepcopy(user)
        
        # STEP 4: Return the user
        yield user
        
    except Exception as e:
        # This block is executed if an exception is raised in the try
        # block above or inside the with statement that called this function.
        # An exception occured. Returning False will reraise it.
        log.error("Get_user got an exception: %s" % e)
        raise e
        
    else:
        # This block is executed if the 'with' block that called this function
        # is exited without an exeption.
        
        # STEP 5: Write user
        # if user existed and write access set
        if user_copy and not readonly:
            # lock sanity check
            lock_obs_value = cache.get(lock_key)
            if lock_obs_value != lock_value:
                log.critical("Race condition detected! Aborting! Will not save!")
                raise Exception('Race condition detected! %s != %s' % (lock_obs_value, lock_value))
                
            # All went fine. Save to cache and database.
            if user != user_copy:
                log.debug("GET_USER: User dict altered, will save.")
                users.save(user, safe=True)
                cache.set(user_key, user)
            else:
                log.debug("GET_USER: User dict unaltered, will not save.")
    finally:
        # This block is always executed in the end no matter what
        
        # STEP 6: Release the lock.
        if lock_key:
            # lock sanity check
            lock_obs_value = cache.get(lock_key)
            if lock_obs_value != lock_value:
                log.critical("Race condition detected! Aborting! Will not release lock since we don't have it!")
                raise Exception('Race condition detected! %s != %s' % (lock_obs_value, lock_value))
            else:
                # release lock
                log.debug("Releasing write lock")
                cache.delete(lock_key)

        
def create_ext_auth_key(user):
    return urlsafe_b64encode("%s:%s" % (user['email'], user['password']))
    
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


def clear_cache(memcached_host, key):
    """Clear cached response for key.

    """
    cache = memcache.Client(memcached_host)
    cache.delete(key)
    log.warn("clearing cache for key %s" % key)


def set_default_key(request):
    """Sets a key as default.

    It overrides the respective respective mist.io.helpers function. The only
    diffrence is that it gets data from the database and updates both the
    session and the database.

    """
    with get_user(request) as user:
        if not user:
            return Response('Unauthorized', 401)

        key_id = request.matchdict['key']
        if not key_id:
            return Response('Keypair not found', 404)

        keypairs = user['keypairs']
        for key in keypairs:
            keypairs[key]['default'] = False

        keypairs[key_id]['default'] = True

    return Response('OK', 200)


def log_event(mongo_uri, email, **kwargs):
    "log dict of the keyword args passed"

    connection = MongoClient(mongo_uri)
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

def zendesk_sso(user, return_to=''):
    payload = {
        'iat': int(time()),
        'jti': str(uuid.uuid1()),
        'name': str(user.get('first_name', '') + ' ' + user.get('last_name', '')), 
        'email': user.get('email',''),
        'external_id' : str(user.get('_id'))
    }
    subdomain = 'mistio'
    shared_key = 'm62Svl6f9uk66sPVY94IfSMybeWzmVyTlkmsCsRy49ZP4m61'
    token = jwt.encode(payload, shared_key)
    return "https://" + subdomain + ".zendesk.com/access/jwt?jwt=" + token + "&return_to=" + return_to

def describe_promo(promo_code):
    """Automatically creates a human readable description for some promo code. """
    discount = promo_code['discount']
    days = promo_code['duration']
    duration = "for %d days" % days
    if days >= 30:
        months = round(float(days)/30)
        duration = "for %d month" % months
        if months > 1:
            duration += 's'
        if not months % 12:
            years = months/12
            duration = "for %d year" % years
            if years > 1:
                duration += 's'
    desc = "%d%% off %s" % (discount, duration)
    return desc


def assign_promo(request, email=None, promo_code_title='', promo_code_token='', force=False):
    """Assign a promo to some user.

    If email is not specified, then find user from request and assign the promo.
    Else get user from email address.
    If user has already been assigned the promo, it won't be readded, unless
    force is true.

    """
    if not promo_code_title and not promo_code_token:
        raise Exception("promo not specified")

    # find and check promo
    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']    
    if promo_code_title:
        promo_code = db.promo_codes.find_one({'title': promo_code_title})
    else:
        promo_code = db.promo_codes.find_one({'url_token': promo_code_token})
    if not promo_code:
        raise Exception("promo_code_not_found")
    max_users = promo_code.setdefault('max_users', 0)
    users = promo_code.setdefault('users', [])
    expiration = promo_code.setdefault('expiration', 0)
    if type(users) is not list:
        raise Exception("Old promo code no longer valid.")
    if max_users and len(users) >= max_users:
        raise Exception('Promo code has already been used!')
    if expiration and time() > int(expiration):
        raise Exception('Promo code has expired!')

    with get_user(request, email=email) as user:
        if user['email'] in promo_code['users'] and not force:
            raise Exception("User has been assigned this promo in the past.")
        if 'promo_codes' not in user:
            user['promo_codes'] = []
        user['promo_codes'].append(promo_code['title'])
    promo_code['users'].append(user['email'])
    db.promo_codes.save(promo_code, safe=True)


def get_promo(request, promo_code_title='', promo_code_token=''):
    if not promo_code_title and not promo_code_token:
        raise Exception("promo not specified")
    # find and return promo
    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']    
    if promo_code_title:
        promo_code = db.promo_codes.find_one({'title': promo_code_title})
    else:
        promo_code = db.promo_codes.find_one({'url_token': promo_code_token})
    return promo_code
