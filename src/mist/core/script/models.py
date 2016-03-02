"""Script entity model."""
import mongoengine as me

from mist.core import config
import random, string
import mist.core.user.models

Owner = getattr(mist.core.user.models, "Owner")
try:
    me.connect(db='mist2', host=config.MONGO_URI)
except:
    pass

def get_rand_token(num_of_chars=32):
    token = ''.join(random.SystemRandom().choice(string.hexdigits[:16])
                    for _ in range(num_of_chars))
    return token


class Script(me.Document):
    """The basic Script Model."""
    id = me.StringField(primary_key=True, default=get_rand_token(128))

    name = me.StringField(required=True, unique_with="owner")
    description = me.StringField()

    # exec_type must be in ('executable', 'ansible', 'collectd_python_plugin')
    exec_type = me.StringField(required=True,
                               choices=['executable', 'ansible',
                                        'collectd_python_plugin'])
    # location_type must be in ('url', 'github', 'inline')
    location_type = me.StringField(required=True,
                                   choices=['url', 'github', 'inline'])
    # script is (url, repo, source code, depending on location_type)
    script = me.StringField(required=True)
    # used for url (if archive) and repos
    entrypoint = me.StringField()
    # extra params, currently used only for collectd_python_plugin
    extra = me.DictField()

    deleted = me.BooleanField(default=False)

    owner = me.ReferenceField(Owner, required=True)

    # def get_jobs(self):
    #     """Get jobs related to script."""
    #     conn = MongoClient(config.MONGO_URI)
    #     db = conn['mist']
    #     cursor = db.ansible_jobs.find({'script_id': self.id})
    #     # FIXME

    def as_dict(self):  # ToDO to_json
        """Data represantation for api calls."""
        return {
            "script_id": str(self.id),
            "name": self.name,
            "description": self.description,
            "exec_type": self.exec_type,
            "location_type": self.location_type,
            "entrypoint": self.entrypoint,
            "extra": self.extra,
            "script": self.script
        }
