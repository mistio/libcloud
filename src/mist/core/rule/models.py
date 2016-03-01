"""Rule entity model."""
import json
import mongoengine as me

from mist.core.cloud.models import Machine
from mist.core import config

try:
    me.connect(db='mist2', host=config.MONGO_URI)
except:
    pass


class Rule(me.Document):
    """The basic Rule Model."""

    rule_action = me.StringField()
    metric = me.StringField()  # metric_id for builtin or custom metric
    value = me.StringField()
    ## machine_password = StrField()
    operator = me.StringField()
    command = me.StringField()
    action = me.StringField()
    aggregate = me.StringField(default='all')  # must be in ('all', 'avg', 'any')
    reminder_offset = me.IntField()  # seconds to wait
    # before sending notifications
    machine = me.ReferenceField(Machine, required=True)  # should be machine object

    def as_dict(self):
        return json.loads(self.to_json())
