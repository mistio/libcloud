from datetime import datetime

import mongoengine as me

from mist.core import config
me.connect(db='mist2', host=config.MONGO_URI)


class Swagger(me.Document):
    version = me.StringField(default="latest")
    spec = me.DictField(default = {})
