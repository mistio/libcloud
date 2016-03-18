"""Cloud entity model."""
import json

import mongoengine as me

from functools import partial

import mist.core.config
import mist.core.helpers
import mist.core.user.models
import mist.core.keypair.models


Owner = getattr(mist.core.user.models, "Owner")
Keypair = getattr(mist.core.keypair.models, "Keypair")


try:
    me.connect(db='mist2', host=mist.core.config.MONGO_URI)
except:
    pass


class HtmlSafeStrField(me.StringField):
    """Escapes < and > when reading field."""

    def to_mongo(self, value):
        if value is None:
            return value
        value = value.replace("&", "&amp;")
        value = value.replace("<", "&lt;")
        value = value.replace(">", "&gt;")
        return value


class InstallationStatus(me.EmbeddedDocument):
    # automatic: refers to automatic installations from mist.core
    # manual: refers to manual deployments and everything from
    #         standalone mist.io

    # automatic:
    # - preparing: Set on first API call before everything else
    # - pending: Enabled on mist.monitor, submitted celery task
    # - installing: Celery task running
    # - failed: Ansible job failed (also set finished_at)
    # - succeeded: Ansible job succeeded (also set finished_at)
    # manual:
    # - preparing: Same as for automatic
    # - installing: Enabled on mist.monitor, returned command for manual install
    # - succeeded: Set when activated_at is set (see below)
    state = me.StringField()

    manual = me.BooleanField()  # True only for mist.core automatic installations

    activated_at = me.IntField()  # Data for period after started_at recieved

    started_at = me.IntField()  # timestamp: First enable_monitoring API call

    # following apply only for automatic:
    finished_at = me.IntField()  # Ansible job completed (also set state)
    stdout = me.StringField()  # Ansible job captured stdout/stderr mux streams
    error_msg = me.StringField()

    def as_dict(self):
        return json.loads(self.to_json())


class MonitorServer(me.EmbeddedDocument):
    """A monitor server's details in a machine in a cloud."""

    status = me.StringField()
    uri = me.StringField()
    users = me.IntField()

    def as_dict(self):
        return json.loads(self.to_json())


class Cloud(me.Document):
    """The basic Cloud Model.A cloud vm provider cloud"""
    id = me.StringField(primary_key=True,
                        default=partial(mist.core.helpers.get_secure_rand_token,
                                        num_of_chars=32))
    title = me.StringField(required=True, unique_with="owner")
    owner = me.ReferenceField(Owner, required=True)

    enabled = me.BooleanField(default=True)
    machine_count = me.IntField(default=0)
    apiurl = me.StringField()
    apikey = HtmlSafeStrField()
    apisecret = me.StringField()
    tenant_name = HtmlSafeStrField()
    auth_version = HtmlSafeStrField()
    region = HtmlSafeStrField()
    poll_interval = me.IntField(default=10000)
    provider = HtmlSafeStrField()
    compute_endpoint = me.StringField()
    key_file = me.StringField()
    cert_file = me.StringField()
    ca_cert_file = me.StringField()
    ssh_port = me.IntField(default=22)
    docker_port = me.IntField(default=4243)
    starred = me.ListField()
    unstarred = me.ListField()
    images_location = me.StringField()

    def as_dict(self):
        return json.loads(self.to_json())


class KeyAssociation(me.EmbeddedDocument):
    keypair = me.ReferenceField(Keypair)
    last_used = me.IntField(default=0)
    ssh_user = me.StringField()
    sudo = me.BooleanField()
    port = me.IntField(default=22)


class Machine(me.Document):
    """The basic Machine Model.
    A saved machine in the machines list of some cloud.
    For the time being, only bare metal machines are saved, for API clouds
    we get the machine list from the provider.
    """

    id = me.StringField(primary_key=True,
                        default=partial(mist.core.helpers.get_secure_rand_token,
                                        num_of_chars=32))
    dns_name = me.StringField()
    public_ips = me.ListField()
    name = me.StringField()
    ssh_port = me.IntField(default=22)
    os_type = me.StringField(default='unix')
    remote_desktop_port = me.IntField(default=3389)
    machine_id = me.StringField(required=True, unique_with="cloud")
    hasMonitoring = me.BooleanField()

    monitor_server = me.EmbeddedDocumentField(MonitorServer)
    collectd_password = me.StringField()
    metrics = me.ListField()  # list of metric_id's
    installation_status = me.EmbeddedDocumentField(InstallationStatus)
    key_associations = me.EmbeddedDocumentListField(KeyAssociation)
    metrics = me.ListField()
    cloud = me.ReferenceField(Cloud, required=True)

    def as_dict(self):
        return json.loads(self.to_json())


class ShellCapture(me.Document):
    email = me.StringField()
    capture_id = me.StringField()
    cloud_id = me.StringField()
    machine_id = me.StringField()
    key_id = me.StringField()
    host = me.StringField()
    ssh_user = me.StringField()
    started_at = me.FloatField()
    finished_at = me.FloatField()
    columns = me.IntField()
    rows = me.IntField()
