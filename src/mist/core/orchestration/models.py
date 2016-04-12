"""Script entity model."""
import mongoengine as me

from uuid import uuid4
import json
from mist.core import config
from mist.core.user.models import Owner
from mist.core.cloud.models import Machine
from datetime import datetime
try:
    me.connect(db='mist2', host=config.MONGO_URI)
except:
    pass

class CloudifyContext(me.EmbeddedDocument):

    node_instances = me.DynamicField()
    data = me.DynamicField()

class Template(me.Document):
    id = me.StringField(primary_key=True,
                        default=lambda: uuid4().hex)

    name = me.StringField()
    description = me.StringField()

    owner = me.ReferenceField(Owner)

    # exec_type must be in ('executable', 'ansible', 'collectd_python_plugin')
    exec_type = me.StringField()
    location_type = me.StringField()  # must be in ('url', 'github', 'inline')
    # (url, repo, source code, depending on location_type)
    template = me.StringField()
    entrypoint = me.StringField()  # used for url (if archive) and repos
    created_at = me.DateTimeField(default=datetime.utcnow)
    last_used_at = me.DateTimeField()
    versions = me.ListField(me.StringField) # git sha's
    inputs = me.DictField()
    workflows = me.DictField()
    def touch(self):
        self.last_used_at = datetime.utcnow()

    def as_dict(self):
        return json.loads(self.to_json())



class Stack(me.Document):
    """The basic Script Model."""
    id = me.StringField(primary_key=True,
                        default=lambda: uuid4().hex)

    name = me.StringField(required=True)
    description = me.StringField()
    machines = me.ListField(me.ReferenceField(Machine))
    kubernetes = me.BooleanField()
    kubernetes_master = me.ReferenceField(Machine)
    workflows = me.ListField(me.StringField)
    ctx_state = me.DictField()
    template = me.ReferenceField(Template)

    owner = me.ReferenceField(Owner)


