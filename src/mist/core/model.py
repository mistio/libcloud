"""Mist Core Model

Here we define the schema of our data structure in an object oriented
way. Simple, low level, helper functions can also be added to the 
following classes. (eg user.get_num_mon_machines(), user.keys.unused())
"""


from dal import StrField, IntField
from dal import FloatField, BoolField
from dal import ListField, DictField
from dal import ModelField
from dal import ListModelField, DictModelField
from dal import BaseModel, UserEngine


class Machine(BaseModel):
    hasMonitoring = BoolField()
    uuid = StrField()
    monitor_server = DictField(None)


class Backend(BaseModel):
    enabled = BoolField()
    machine_count = IntField()
    apiurl = StrField()
    apikey = StrField()
    apisecret = StrField()
    title = StrField()
    tenant_name = StrField()
    region = StrField()
    poll_interval = IntField()
    provider = StrField()

    starred = ListField(None)
    machines = ListField(Machine)


class Key(BaseModel):
    public = StrField()
    private = StrField()
    default = BoolField()
    machines = ListField(None)


class Rule(BaseModel):
    pass


class User(UserEngine):
    """The basic model class is User. It contains all the methods
    necessary to find and save users in memcache and in mongo.
    It transforms the user dict into an object with consistent 
    attributes instead of inconsistent dict with missing keys.
    """

    email = StrField()
    password = StrField()
    promo_code = StrField()
    password_set_token_created = IntField()
    activation_date = IntField()
    password_reset_token = StrField()
    activation_key = StrField()
    invitation_accepted = StrField()
    password_reset_token_ip_addr = StrField()
    backends = DictField(Backend)
