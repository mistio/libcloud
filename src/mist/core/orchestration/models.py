"""Script entity model."""
from datetime import datetime
from uuid import uuid4

import json

import mongoengine as me

from mist.core import config
from mist.core.user.models import Owner
from mist.core.cloud.models import Machine, Cloud


try:
    me.connect(db='mist2', host=config.MONGO_URI)
except:
    pass


class CloudifyContext(me.EmbeddedDocument):
    inputs = me.DictField()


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
    workflows = me.ListField()
    inputs = me.ListField()
    deleted = me.BooleanField(default=False)

    def touch(self):
        self.last_used_at = datetime.utcnow()

    def as_dict(self):
        s = json.loads(self.to_json())
        s["id"] = self.id
        s["created_at"] = str(self.created_at)
        return s


class Stack(me.Document):
    """The basic Script Model."""
    id = me.StringField(primary_key=True,
                        default=lambda: uuid4().hex)
    created_at = me.DateTimeField(default=datetime.utcnow)
    owner = me.ReferenceField(Owner, required=True)
    name = me.StringField(required=True)
    description = me.StringField()
    status = me.StringField()
    inputs = me.DictField()
    node_instances = me.ListField()
    machines = me.ListField(me.ReferenceField(Machine))
    kubernetes = me.BooleanField(default=False)
    kubernetes_master = me.ReferenceField(Machine)
    workflows = me.ListField(me.StringField)
    template = me.ReferenceField(Template)
    deploy = me.BooleanField(default=False)
    job_id = me.StringField()
    deleted = me.BooleanField(default=False)

    def clean(self):
        if self.node_instances:
            for instance in self.node_instances:
                cloud_id = instance["runtime_properties"].get("cloud_id")
                machine_id = instance["runtime_properties"].get("machine_id")
                if cloud_id and machine_id:
                    cloud = Cloud.objects.get(owner=self.owner, id=cloud_id)
                    machine = Machine.objects(cloud=cloud, machine_id=machine_id).first()
                    if not machine:
                        machine = Machine(cloud=cloud, machine_id=machine_id)
                        machine.save()
                    if not (machine in self.machines):
                        self.machines.append(machine)

    def as_dict(self):
        s = json.loads(self.to_json())
        s["id"] = self.id
        s["created_at"] = str(self.created_at)
        return s
