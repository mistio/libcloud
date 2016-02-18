# """Machine entity model."""
# import mongoengine as me
# from mist.core.user import models as user_models
# from mist.core.cloud import models as machine_models

from mist.core import config

try:
    me.connect(db='mist2', host=config.MONGO_URI)
except:
    pass


# class InstallationStatus(me.EmbeddedDocument):
#     # automatic: refers to automatic installations from mist.core
#     # manual: refers to manual deployments and everything from
#     #         standalone mist.io

#     # automatic:
#     # - preparing: Set on first API call before everything else
#     # - pending: Enabled on mist.monitor, submitted celery task
#     # - installing: Celery task running
#     # - failed: Ansible job failed (also set finished_at)
#     # - succeeded: Ansible job succeeded (also set finished_at)
#     # manual:
#     # - preparing: Same as for automatic
#     # - installing: Enabled on mist.monitor, returned command for manual install
#     # - succeeded: Set when activated_at is set (see below)
#     state = me.StringField()

#     manual = me.BooleanField()  # True only for mist.core automatic installations

#     activated_at = me.IntField()  # Data for period after started_at recieved

#     started_at = me.IntField()  # timestamp: First enable_monitoring API call

#     # following apply only for automatic:
#     finished_at = me.IntField()  # Ansible job completed (also set state)
#     stdout = me.StringField()  # Ansible job captured stdout/stderr mux streams
#     error_msg = me.StringField()



# class MonitorServer(me.EmbeddedDocument):
#     """A monitor server's details in a machine in a cloud."""

#     status = me.StringField()
#     uri = me.StringField()
#     users = me.IntField()


# class Machine(me.EmbeddedDocument):
#     """The basic Machine Model.
#     A saved machine in the machines list of some cloud.
#     For the time being, only bare metal machines are saved, for API clouds
#     we get the machine list from the provider.
#     """
#     provider_id = me.StringField()

#     ## hasMonitoring = BoolField()
#     uuid = me.StringField(primary_key=True)
#     ## monitor_server = make_field(MonitorServer)()
#     dns_name = me.StringField()
#     public_ips = me.ListField()
#     ## collectd_password = StrField()
#     name = me.StringField()
#     ssh_port = me.IntField(default=22)
#     os_type = me.StringField(default='unix')
#     remote_desktop_port = me.IntField(default=3389)
#     cloud_id = me.StringField()
#     machine_id = me.StringField()
#     hasMonitoring = me.BooleanField()

#     monitor_server = me.EmbeddedDocumentField(MonitorServer)
#     collectd_password = me.StringField()
#     metrics = me.ListField()  # list of metric_id's
#     installation_status = me.EmbeddedDocumentField(InstallationStatus)
#     owner_id = me.StringField()

#     def get_owner(self):
#         import mist.core.user.models.User
#         return mist.core.user.models.User.objects.get(id=self.owner_id)

#     def get_cloud(self):
#         return mist.core.cloud.models.Cloud.objects.get(id=self.cloud_id)
