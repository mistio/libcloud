"""Model storing VPN information as received from the OpenVPN server"""

from uuid import uuid4
import json
import mongoengine as me

from mist.core.user.models import Owner

from mist.core import config

import logging

logging.basicConfig(level=config.PY_LOG_LEVEL, format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)
log = logging.getLogger(__name__)

try:
    me.connect(db='mist2', host=config.MONGO_URI)
except:
    pass


class Tunnel(me.Document):
    id = me.StringField(primary_key=True, default=lambda: uuid4().hex)
    # ID held by the OpenVPN server
    tunnel_id = me.IntField(unique=True, required=True)
    name = me.StringField(unique_with='owner', required=True)
    # Tunnel name at the OpenVPN server
    # tunnel_name = me.StringField()
    description = me.StringField()
    cidrs = me.ListField(required=True)  # unique CIDRs/owner
    server = me.StringField(required=True)
    client = me.StringField(required=True)
    script = me.StringField(required=True)
    active = me.BooleanField(default=False)
    owner = me.ReferenceField(Owner, required=True)

    def __str__(self):
        return 'Tunnel %s (%s) to %s' % (self.name, self.id, self.cidrs)

    def as_dict(self):
        return json.loads(self.to_json())
