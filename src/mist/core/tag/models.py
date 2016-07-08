import mongoengine as me

from mist.core import config
from mist.core.user.models import Owner
# import mist.core.script.models
# import mist.core.keypair.models
# from mist.core.stack.models import Stack

try:
    me.connect(db='mist2', host=config.MONGO_URI)
except:
    pass

# from mist.core.script.models import Script
# from mist.core.keypair.models import Keypair
# Script = getattr(mist.core.script.models, "Script")
# Keypair = getattr(mist.core.keypair.models, "Keypair")
# class Resource(me.EmbeddedDocument):
#     resource_type = me.StringField(choices=["script", "image", "network",
#                                             "key", "machine", "cloud",
#                                             "template", "stack"],
#                                    required=True)
#     primary_id = me.StringField(required=True)
#     secondary_id = me.StringField()


# class Image(me.Document):
#     image_id = me.StringField(unique_with="cloud", required=True)
#     cloud = me.ReferenceField(Cloud)


# class Network(me.Document):
#     network_id = me.StringField(unique_with="cloud", required=True)
#     cloud = me.ReferenceField(Cloud)


# class Tag(me.Document):
#     owner = me.ReferenceField(Owner, required=True)
#     meta = {
#         'allow_inheritance': True,
#     }

class Tag(me.Document):

    owner = me.ReferenceField(Owner, required=True)
    key = me.StringField(unique_with="resource",
                         regex=r'^[a-zA-Z0-9_]+(?:[ :.-][a-zA-Z0-9_]+)*$',
                         required=True)
    resource_type = me.StringField(choices=['cloud', 'keypair', 'script',
                                            'machine', 'template', 'stack',
                                            'image', 'network'])
    value = me.StringField()
    resource = me.GenericReferenceField()

    def clean(self):
        self.resource_type = self.resource._meta["collection"]

    def __str__(self):
        return 'Tag %s:%s for %s' % (self.key, self.value, self.resource)

    def as_dict(self):
        return {
            'key': self.key,
            'value': self.value,
            'owner': self.owner.id,
            'resource_type': self.resource_type,
            'resource': str(self.resource),
        }

# class ScriptTag(Tag):
#     key = me.StringField(unique_with="resource", required=True)
#     value = me.StringField()
#     resource_type = me.StringField(default="script", regex="script")
#     resource = me.ReferenceField(Script)

# class ImageTag(Tag):
#     key = me.StringField(unique_with="resource", required=True)
#     value = me.StringField()
#     resource_type = me.StringField(default="image", regex="image")
#     resource = me.ReferenceField(Image)

# class NetworkTag(Tag):
#     key = me.StringField(unique_with="resource", required=True)
#     value = me.StringField()
#     resource_type = me.StringField(default="network", regex="network")
#     resource = me.ReferenceField(Network)

# class KeypairTag(Tag):
#     key = me.StringField(unique_with="resource", required=True)
#     value = me.StringField()
#     resource_type = me.StringField(default="keypair", regex="keypair")
#     resource = me.ReferenceField(Keypair)

# class MachineTag(Tag):
#     key = me.StringField(unique_with="resource", required=True)
#     value = me.StringField()
#     resource_type = me.StringField(default="machine", regex="machine")
#     resource = me.ReferenceField(Machine)

# class CloudTag(Tag):
#     key = me.StringField(unique_with="resource", required=True)
#     value = me.StringField()
#     resource_type = me.StringField(default="cloud", regex="cloud")
#     resource = me.ReferenceField(Cloud)

# class TemplateTag(Tag):
#     key = me.StringField(unique_with="resource", required=True)
#     value = me.StringField()
#     resource_type = me.StringField(default="template", regex="template")
#     resource = me.ReferenceField(Template)

# class StackTag(Tag):
#     key = me.StringField(unique_with="resource", required=True)
#     value = me.StringField()
#     resource_type = me.StringField(default="stack", regex="stack")
#     resource = me.ReferenceField(Stack)


## code generator
# tag = """
# class <>Tag(Tag):
#     key = me.StringField(unique_with="resource", required=True)
#     value = me.StringField()
#     resource_type = me.StringField(default="<s>", regex="<s>")
#     resource = me.ReferenceField(<>)
# """
# tags = ""
# for ent in ["script", "image", "network",
#             "key", "machine", "cloud",
#             "template", "stack"]:
#     tags+= tag.replace("<>",ent.title()).replace("<s>",ent)

# print tags
