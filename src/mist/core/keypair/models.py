"""Scrip entity model."""
import mongoengine as me

from Crypto.PublicKey import RSA
import random, string
from mist.core.user.models import Owner

from mist.core import config
try:
    me.connect(db='mist2', host=config.MONGO_URI)
except:
    pass


def get_rand_token(num_of_chars=32):
    token = ''.join(random.SystemRandom().choice(string.hexdigits[:16])
                    for _ in range(num_of_chars))
    return token



class Keypair(me.Document):
    """An ssh keypair."""
    id = me.StringField(primary_key=True, default=get_rand_token(128))

    name = me.StringField(required=True, unique_with="owner")
    public = me.StringField(required=True)
    private = me.StringField(required=True)
    default = me.BooleanField(default=False)
    machines = me.ListField()
    owner = me.ReferenceField(Owner)

    def generate(self):
        """Generates a new RSA keypair and assignes to self."""
        from Crypto import Random
        Random.atfork()
        key = RSA.generate(2048)
        self.private = key.exportKey()
        self.public = key.exportKey('OpenSSH')

    def isvalid(self):
        """Checks if self is a valid RSA keypair."""
        from Crypto import Random
        Random.atfork()
        message = 'Message 1234567890'
        if self.public and 'ssh-rsa' in self.public:
            public_key_container = RSA.importKey(self.public)
            private_key_container = RSA.importKey(self.private)
            encr_message = public_key_container.encrypt(message, 0)
            decr_message = private_key_container.decrypt(encr_message)
            if message == decr_message:
                return True
        return False

    def construct_public_from_private(self):
        """Constructs pub key from self.private and assignes to self.public.
        Only works for RSA.

        """
        from Crypto import Random
        Random.atfork()
        if 'RSA' in self.private:
            try:
                key = RSA.importKey(self.private)
                public = key.publickey().exportKey('OpenSSH')
                self.public = public
                return True
            except:
                pass
        return False

    def as_dict(self):
        return json.loads(self.to_json())
