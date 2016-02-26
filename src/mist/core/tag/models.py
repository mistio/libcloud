import mongoengine as me

from mist.core import config
from mist.core.model import Owner
from mist.core.exceptions import UserNotFoundError

try:
    me.connect(db='mist2', host=config.MONGO_URI)
except:
    pass


class Resource(me.EmbeddedDocument):
    resource_type = me.StringField(choices=["script", "image", "network",
                                            "key", "machine", "cloud",
                                            "template", "stack"],
                                   required=True)
    primary_id = me.StringField(required=True)
    secondary_id = me.StringField()


class Tag(me.Document):
    key = me.StringField(required=True)
    value = me.StringField()
    resources = me.EmbeddedDocumentListField(Resource)
    owner = me.ReferenceField(Owner, required=True)

    def add_resource(self, resource_type, **kwargs):
        try:
            resource = self.resources.get(resource_type=resource_type,
                                          **kwargs)
        except:
            resource = Resource(resource_type=resource_type, **kwargs)
            self.resources.append(resource)

    def remove_resource(self, resource_type, **kwargs):
        try:
            resource = self.resources.get(resource_type=resource_type,
                                          **kwargs)
            self.resources.remove(resource)
        except:
            pass

    def get_user(self, effective=True):
        """Return `su` user, if `effective` else `user`"""
        if self.user_id:
            user = User()
            try:
                if effective and self.su:
                    user.get_from_id(self.su)
                else:
                    user.get_from_id(self.user_id)
                return user
            except UserNotFoundError:
                pass
        return None

    def to_json(self):
        resources = []
        for resource in self.resources:
            if resource.resource_type == "script":
                resources.append({
                    "script_id": resource.primary_id
                })
            elif resource.resource_type == "image":
                resources.append({
                    "cloud_id": resource.primary_id,
                    "image_id": resource.secondary_id
                })
            elif resource.resource_type == "cloud":
                resources.append({
                    "cloud_id": resource.primary_id
                })
            elif resource.resource_type == "machine":
                resources.append({
                    "cloud_id": resource.primary_id,
                    "machine_id": resource.secondary_id
                })
            elif resource.resource_type == "network":
                resources.append({
                    "cloud_id": resource.primary_id,
                    "network_id": resource.secondary_id
                })
            elif resource.resource_type == "key":
                resources.append({
                    "key_id": resource.primary_id,
                })
        return {
            "key": self.key,
            "value": self.value,
            "resources": resources
        }
