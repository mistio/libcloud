"""Machine entity model."""
import mongoengine as me

from mist.core import config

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


class Machine(me.Document):
    """The basic Machine Model.
    A saved machine in the machines list of some cloud.
    For the time being, only bare metal machines are saved, for API clouds
    we get the machine list from the provider.

    """

    ## hasMonitoring = BoolField()
    uuid = me.StringField()
    ## monitor_server = make_field(MonitorServer)()
    dns_name = HtmlSafeStrField()
    public_ips = me.ListField()
    ## collectd_password = StrField()
    name = HtmlSafeStrField()
    ssh_port = me.IntField(default=22)
    os_type = me.StringField(default='unix')
    remote_desktop_port = me.IntField(default=3389)

    hasMonitoring = me.BooleanField()
    # monitor_server = make_field(MonitorServer)() #TODO
    collectd_password = me.StringField()
    metrics = me.ListField()  # list of metric_id's
    # installation_status = make_field(InstallationStatus)()`#TODO


