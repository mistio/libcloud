import mongoengine as me

from mist.core.user.models import User


class MUser(me.Document):
    user = me.ReferenceField(User, required=True)
    migrated = me.BooleanField(default=False)