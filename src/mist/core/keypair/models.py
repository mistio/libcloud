"""Scrip entity model."""
import json
import mongoengine as me

from uuid import uuid4
from Crypto.PublicKey import RSA

from mist.core.config import MONGO_URI

import mist.core.tag.models
from mist.core.user.models import Owner


class Keypair(me.Document):
    """An ssh keypair."""
    id = me.StringField(primary_key=True,
                        default=lambda: uuid4().hex)

    name = me.StringField(required=True, unique_with="owner")
    public = me.StringField(required=True)
    private = me.StringField(required=True)
    default = me.BooleanField(default=False)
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
            private_key_container = RSA.importKey(self.private)
            if self.public.startswith('ssh-rsa-cert-v01@openssh.com'):
                # ssh signed key
                # TODO: add validation for signed keys
                return True
            public_key_container = RSA.importKey(self.public)
            encr_message = public_key_container.encrypt(message, 0)
            decr_message = private_key_container.decrypt(encr_message)
            if message == decr_message:
                return True
        return False

    def construct_public_from_private(self, return_key=False):
        """Constructs pub key from self.private and assignes to self.public.
        Only works for RSA.

        """
        from Crypto import Random
        Random.atfork()
        if 'RSA' in self.private:
            try:
                key = RSA.importKey(self.private)
                public = key.publickey().exportKey('OpenSSH')
                if return_key:
                    return public
                self.public = public
                return True
            except:
                pass
        return False

    def delete(self):
        super(Keypair, self).delete()
        mist.core.tag.models.Tag.objects(resource=self).delete()

    def as_dict(self):
        return json.loads(self.to_json())

    def __str__(self):
        return 'Keypair %s (%s) of %s' % (self.name, self.id, self.owner)
