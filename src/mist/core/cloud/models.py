"""Cloud entity model."""
import mongoengine as me
from hashlib import sha1
import random, string
from mist.core import config
import mist.core.user


def get_rand_token(num_of_chars=32):
    token = ''.join(random.SystemRandom().choice(string.hexdigits[:16])
                    for _ in range(num_of_chars))
    return token

try:
    me.connect(db='mist2', host=config.MONGO_URI)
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


class Machine(me.EmbeddedDocument):
    """The basic Machine Model.
    A saved machine in the machines list of some cloud.
    For the time being, only bare metal machines are saved, for API clouds
    we get the machine list from the provider.
    """
    provider_id = me.StringField()

    ## hasMonitoring = BoolField()
    uuid = me.StringField()
    ## monitor_server = make_field(MonitorServer)()
    dns_name = me.StringField()
    public_ips = me.ListField()
    ## collectd_password = StrField()
    name = me.StringField()
    ssh_port = me.IntField(default=22)
    os_type = me.StringField(default='unix')
    remote_desktop_port = me.IntField(default=3389)
    cloud_id = me.StringField()
    machine_id = me.StringField()
    hasMonitoring = me.BooleanField()

    monitor_server = me.EmbeddedDocumentField(MonitorServer)
    collectd_password = me.StringField()
    metrics = me.ListField()  # list of metric_id's
    installation_status = me.EmbeddedDocumentField(InstallationStatus)
    owner_id = me.StringField()

    def get_owner(self):
        import mist.core.user.models.User
        return mist.core.user.models.User.objects.get(id=self.owner_id)

    def get_cloud(self):
        return mist.core.cloud.models.Cloud.objects.get(id=self.cloud_id)

    def as_dict(self):
        return json.loads(self.to_json())


class Cloud(me.Document):
    """The basic Cloud Model.A cloud vm provider cloud"""
    id = me.StringField(primary_key=True, default=get_rand_token(128))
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
    compute_endpoint = me.StringField()
    key_file = me.StringField()
    cert_file = me.StringField()
    ca_cert_file = me.StringField()
    ssh_port = me.IntField(default=22)
    docker_port = me.IntField(default=4243)
    machines = me.EmbeddedDocumentListField(Machine)
    starred = me.ListField()
    unstarred = me.ListField()
    images_location = me.StringField()
    owner_id = me.StringField()

    @property
    def machines_dict(self):
        machines = {}
        for machine in self.machines:
            machines[machine.machine_id] = machine
        return machines

    def get_owner(self):

        return mist.core.user.models.User.objects.get(id=self.owner_id)

    def get_id(self):
        if not self.id:
            self.id = get_rand_token(128)
        return self.id

    def as_dict(self):
        return json.loads(self.to_json())
