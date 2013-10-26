"""Mist Core Model

Here we define the schema of our data structure in an object oriented
way. Mist.core.model imports and extends mist.io.model.

Simple, low level, helper functions can also be added to the
following classes. (eg user.get_num_mon_machines(), user.keys.unused()).
It is recommended that only pure functions (no side-effects) are used
as class methods.
"""



from mist.io.dal import StrField, IntField
from mist.io.dal import FloatField, BoolField
from mist.io.dal import ListField, DictField
from mist.io.dal import getOODictField
from mist.io.dal import getFieldsListField, getFieldsDictField
from mist.io.dal import OODict
from mist.core.dal import UserEngine
from mist.io.model import User as UserIo


class Rule(OODict):
    pass


class User(UserEngine, UserIo):
    """The basic model class is User. It contains all the methods
    necessary to find and save users in memcache and in mongo.
    It transforms the user dict into an object with consistent
    attributes instead of inconsistent dict with missing keys.
    """

    promo_code = StrField()
    password_set_token_created = IntField()
    activation_date = IntField()
    password_reset_token = StrField()
    activation_key = StrField()
    invitation_accepted = StrField()
    password_reset_token_ip_addr = StrField()

user = User()

user.get_from_email('dimrozakis@gmail.com')
