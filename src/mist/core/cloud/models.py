"""Cloud entity model."""
import mongoengine as me
from hashlib import sha1

from mist.core import config
from mist.core.machine.models import Machine

try:
    me.connect(db='mist2', host=config.MONGO_URI)
except:
    pass


class HtmlSafeStrField(me.StringField):
    """Escapes < and > when reading field."""

    def cast2front(self, back_value=None):
        front_value = super(HtmlSafeStrField, self).cast2front(back_value)
        front_value.replace("&", "&amp;")
        front_value.replace("<", "&lt;")
        front_value.replace(">", "&gt;")
        return front_value


class Cloud(me.Document):
    """The basic Cloud Model.A cloud vm provider cloud"""

    enabled = me.BooleanField()
    machine_count = me.IntField()
    apiurl = me.StringField()
    apikey = HtmlSafeStrField()
    apisecret = me.StringField()
    title = HtmlSafeStrField()
    tenant_name = HtmlSafeStrField()
    auth_version = HtmlSafeStrField()
    region = HtmlSafeStrField()
    poll_interval = me.IntField(default=10000)
    provider = HtmlSafeStrField()
    ## datacenter = StrField()
    compute_endpoint = me.StringField()
    key_file = me.StringField()
    cert_file = me.StringField()
    ca_cert_file = me.StringField()
    ssh_port = me.IntField(default=22)
    docker_port = me.IntField(default=4243)
    machines = me.ListField(me.ReferenceField(Machine))       # previous: make_field(Machines)()
    starred = me.ListField()
    unstarred = me.ListField()
    images_location = me.StringField()


    def __repr__(self):
        print_fields = ['title', 'provider', 'region']
        return super(Cloud, self).__repr__(print_fields)

    def get_id(self):
        from mist.io.helpers import b58_encode
        if self.provider == 'docker':
            concat = '%s%s%s' % (self.provider, self.title, self.apiurl)
        elif self.provider in ['bare_metal', 'coreos']:
            name = self.machines.values()[0].name
            concat = '%s%s%s' % (self.provider, '', name)
        elif self.provider == 'openstack' or 'hpcloud' in self.provider:
            concat = "%s%s%s%s%s" % (self.provider, self.region, self.apikey, self.apiurl, self.tenant_name)
        elif self.provider == 'libvirt':
            concat = "%s%s" % (self.provider, self.apiurl)
        elif self.provider in ['vcloud', 'indonesian_vcloud', 'vsphere']:
            concat = "%s%s%s%s" % (self.provider, self.apikey, self.apisecret, self.apiurl)
        else:
            concat = '%s%s%s' % (self.provider, self.region, self.apikey)
        return b58_encode(int(sha1(concat).hexdigest(), 16))

