import zlib
import struct
import logging
import memcache
from Crypto.Cipher import AES
from time import time
from pymongo import MongoClient
from mist.io.helpers import deploy_key, undeploy_key
from pyramid.response import Response

log = logging.getLogger('mist.core.helpers')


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
    session = request.environ['beaker.session']
    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)

    params = request.json_body
    key_name = params.get('key_id', '')

    keypairs = user['keypairs']

    for key in keypairs:
        keypairs[key]['default'] = False

    keypairs[key_name]['default'] = True

    users.save(user, safe=True)

    session['keypairs'] = user['keypairs']
    session.save()

    return {}


def associate_key(request, key_name, backend_id, machine_id, deploy=True):
    """Associates a key with a machine.

    If deploy is set to True it will also attempt to actually deploy it to the
    machine.

    """
    if not key_name or not machine_id or not backend_id:
        return Response('Keypair, machine or backend not provided', 400)

    session = request.environ['beaker.session']
    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)

    keypairs = user['keypairs']

    try:
        keypair = keypairs[key_name]
    except KeyError:
        return Response('Keypair not found', 404)

    machine_backend = [backend_id, machine_id]
    machines = keypair.get('machines', [])

    if machine_backend in machines:
        return Response('Keypair already associated to machine', 304)

    try:
        keypair['machines'].append(machine_backend)
    except KeyError:
        keypair['machines'] = [machine_backend]

    users.save(user, safe=True)
    session['keypairs'] = user['keypairs']
    session.save()

    if deploy:
        existing_key = None
        for key in keypairs:
            if machine_backend in machines and key != key_name:
                existing_key = keypairs[key]
                break
        if not existing_key:
            return Response('Manually deploy the public key to your server', 206)
        else:
            return deploy_key(request, backend_id, machine_id, keypair, existing_key)


def disassociate_key(request, key_name, backend_id, machine_id, undeploy=False):
    """Disassociate a key from a machine.

    If undeploy is set to True it will also attempt to actually remove it from
    the machine.

    """
    if not key_name or not machine_id or not backend_id:
        return Response('Keypair, machine or backend not provided', 400)

    session = request.environ['beaker.session']
    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)

    keypairs = user['keypairs']

    try:
        keypair = keypairs[key_name]
    except KeyError:
        return Response('Keypair not found', 404)

    machine_backend = [backend_id, machine_id]
    machines = keypair.get('machines', [])

    if machine_backend not in machines:
        return Response('Keypair is not associated to this machine', 304)

    for machine in machines:
        if machine == machine_backend:
            keypair['machines'].remove(machine)
            users.save(user, safe=True)
            session['keypairs'] = user['keypairs']
            session.save()
            break

    if undeploy:
        return undeploy_key(request, backend_id, machine_id, keypair)
    else:
        return Response('Manually remove the public key from your server', 206)


def log_event(request, **kwargs):
    "log dict of the keyword args passed"

    connection = MongoClient(request.registry.settings['mongo_uri'])
    logging = connection['mist'].logging
    session = request.environ['beaker.session']
    kwargs['email'] = session.get('email', '')
    kwargs['time'] = time()
    
    # prevent mongo encoding exception
    if kwargs.get('retVal', None).__class__ is Response:
        r = kwargs.get('retVal', None)
        kwargs['retVal'] = [r.status_code, r.body]
    
    try:
        logging.save(kwargs)
    except:
        log.warn("failed to log event: %s" % kwargs)


def save_settings(request):
    """Stores keys and backend settings from the session to mongodb

    """
    session = request.environ['beaker.session']
    email = session.get('email', None)
    if not email:
        return False

    connection = MongoClient(request.registry.settings['mongo_uri'])
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return False

    user['keypairs'] = session['keypairs']
    user['backends'] = session['backends']
    
    try:
        users.save(user, safe=True)
    except:
        return False
    
    return True

