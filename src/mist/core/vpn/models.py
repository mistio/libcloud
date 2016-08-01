"""Model storing VPN information as received from the OpenVPN server"""

from netaddr import IPAddress, IPNetwork
from uuid import uuid4
from datetime import datetime, timedelta
import json

import mongoengine as me

from mist.core.user.models import Owner

from mist.core import config

import logging

logging.basicConfig(level=config.PY_LOG_LEVEL, format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)
log = logging.getLogger(__name__)


class Tunnel(me.Document):
    id = me.StringField(primary_key=True, default=lambda: uuid4().hex)
    # ID held by the OpenVPN server
    tunnel_id = me.IntField(unique=True, required=True)
    name = me.StringField(unique_with='owner', required=True)
    description = me.StringField()
    cidrs = me.ListField(required=True)  # unique CIDRs/owner
    server = me.StringField(required=True)
    client = me.StringField(required=True)
    protocol = me.StringField(default='udp', choices=['udp', 'tcp'])
    script = me.StringField(required=True)
    active = me.BooleanField(default=False)
    owner = me.ReferenceField(Owner, required=True)

    def validate(self, clean=True):
        if IPAddress(self.client).version != 4:
            raise me.ValidationError('Client IP must be an IPv4 address')
        for cidr in self.cidrs:
            if IPNetwork(cidr).version != 4:
                raise me.ValidationError('CIDR must belong to the '
                                         'IPv4 address family')

    def __str__(self):
        return "Tunnel '%s' (%s) to %s" % (self.name, self.id, self.cidrs)

    def as_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'cidrs': self.cidrs,
            'script': self.script,
            'tunnel_id': self.tunnel_id,
            'server': self.server,
            'client': self.client,
            'protocol': self.protocol,
            'active': self.active,
        }
