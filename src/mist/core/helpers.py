import zlib
import struct
import logging
import memcache
from Crypto.Cipher import AES
from pymongo import MongoClient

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

def save_keypairs(request, keypair):
    "save keypair to user session and db"

    session = request.environ['beaker.session']
    mongo_uri = request.registry.settings['mongo_uri']
    connection = MongoClient(mongo_uri)
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return False

    if keypair:
        #update the machines
        keypairs = user['keypairs']
        for key in user['keypairs'].keys():
            if user['keypairs'][key]['public'] == keypair['public'] and user['keypairs'][key]['private'] == keypair['private']:           
                keypairs[key] = {
                'public': user['keypairs'][key]['public'],
                'private': user['keypairs'][key]['private'],
                'machines': keypair['machines'],
                'default': user['keypairs'][key].get('default', None)
                }

        user['keypairs'] = keypairs
        users.save(user, safe=True)

        session['keypairs'] = keypairs
        session.changed()
        session.save()
        #FIXME: which of the two is actually needed?

def clear_cache(memcached_host, key):
    """clear cached response for key. 
    """
    cache = memcache.Client(memcached_host)
    cache.delete(key)
    log.warn("clearing cache for key %s" % key)

