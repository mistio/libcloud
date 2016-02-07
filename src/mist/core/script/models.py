from datetime import datetime, timedelta

import mongoengine as me

from mist.core import config
from mist.core.helpers import user_from_email, get_secure_rand_token
from mist.core.model import User
from mist.core.exceptions import UserNotFoundError

from pymongo import MongoClient


try:
    me.connect(db='mist2', host=config.MONGO_URI)
except:
    pass


class Script(me.Document):
    name = me.StringField(required=True)
    description = me.StringField()

    user_id = me.StringField(required=True)   # TODO

    # exec_type must be in ('executable', 'ansible', 'collectd_python_plugin')
    exec_type = me.StringField(required=True, choices=['executable', 'ansible', 'collectd_python_plugin'])
    location_type = me.StringField(required=True)  # must be in ('url', 'github', 'inline')
    script = me.StringField(required=True)  # (url, repo, source code, depending on location_type)
    entrypoint = me.StringField()  # used for url (if archive) and repos

    # extra params, currently used only for collectd_python_plugin
    extra = me.DictField()

    deleted = me.BooleanField(default=False)

    def get_jobs(self):
        conn = MongoClient(config.MONGO_URI)
        db = conn['mist']
        cursor = db.ansible_jobs.find({'script_id': self.id})
        # FIXME

    def as_dict(self):  # ToDO to_json
        return {
            "script_id": str(self.id),
            "name": self.name,
            "description": self.description,
            "exec_type": self.exec_type,
            "location_type": self.location_type,
            "entrypoint": self.entrypoint,
            "extra": self.extra,
        }

    def get_user(self):                                    # xreiazetai?
        """Return `su` user, if `effective` else `user`"""
        if self.user_id:
            user = User()
            try:
                user.get_from_id(self.user_id)
                return user
            except UserNotFoundError:
                pass
        return None