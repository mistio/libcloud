from mongoengine import ObjectIdField, StringField, BooleanField, DateTimeField, EmbeddedDocumentField, ValidationError, MapField
from mongoengine import ListField as LField
from celerybeatmongo.models import PeriodicTask
from mongoengine import connect
import json
from mist.core import config

connect(db=config.CELERY_SETTINGS.get('CELERY_MONGODB_SCHEDULER_DB'), host=config.MONGO_URI)



class UserPeriodicTask(PeriodicTask):
    """mongo database model that base on periodic task
       and create new fields for our scheduler

    Attributes:
        attr1 (StringField): user email
        attr2(StringField): script id
        attr3(MapField): machines_per_backend
        attr4(StringField): cronjob name
        attr5(UserInterval): interval
        attr6(UserCrontab): crontab

    """

    # TODO change the __unicode__ return what user give for data input

    class UserInterval(PeriodicTask.Interval):
        def __unicode__(self):
            return str(dict((k, getattr(self,k)) for k, v in self._fields.iteritems()))

    class UserCrontab(PeriodicTask.Crontab):
        def __unicode__(self):
            return str(dict((k, getattr(self,k)) for k, v in self._fields.iteritems()))

    interval = EmbeddedDocumentField(UserInterval)
    crontab = EmbeddedDocumentField(UserCrontab)

    machines_per_cloud = LField(LField(StringField(required=True),required=True),required=True)  # use cloud_id as key
    user = StringField(required=True)
    script_id = StringField()  # required=True
    action = StringField()
    name = StringField(required=True, unique_with='user')
    expires = DateTimeField()
    enabled = BooleanField(default=False)
    description = StringField()

    excluded_fields = ['task', 'args', 'kwargs', '_cls', 'queue', 'exchange', 'routing_key']
    api_fields = ['name', 'script_id', 'action', 'machines_per_cloud', 'enabled', 'expires', 'description']  # 'machine_id','cloud_id'

    def __json__(self, request):
        """this is a search for pyramid
           Returns only the fields that refer to our api"""
        return dict((k, getattr(self, k)) for k, v in self._fields.iteritems() if k not in self.excluded_fields)

    def clean(self):
        """Validation to ensure that user gives future date"""
        super(UserPeriodicTask, self).clean()
        # now = datetime.now()
        # if self.expires and datetime.strptime(self.expires, '%Y-%m-%d %H:%M:%S') < now:
        #     #datetime.strptime(self.expires, '%Y-%m-%d %H:%M:%S') gia to post
        #     msg = 'Cannot define expiration date previous than now.'
        #     raise ValidationError(msg)

    def update_validate(self, value_dict):
        for key in value_dict:
            if key in self._fields:
                setattr(self, key, value_dict[key])
        self.save()