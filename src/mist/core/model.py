# """User entity model."""
# import mongoengine as me
# from mongoengine import DoesNotExist

# from pymongo import MongoClient
# from passlib.context import CryptContext
# from bson.dbref import DBRef

# from mist.io.exceptions import MachineNotFoundError, NotFoundError
# import mist.io.model

# import mist.core.helpers
# # from mist.core.model import OldScript, User2UUID

# from mist.core.script.models import Script
# from mist.core.cloud.models import Cloud, Machine, get_rand_token
# import mist.core.keypair.models.Keypair as Keypair
# from mist.core.rule.models import Rule
# from mist.core.exceptions import UserNotFoundError

# from mist.core import config
# import logging
# import json

# logging.basicConfig(level=config.PY_LOG_LEVEL,
#                     format=config.PY_LOG_FORMAT,
#                     datefmt=config.PY_LOG_FORMAT_DATE)
# log = logging.getLogger(__name__)
# # Passwords settings
# # Here we define the password manager used for user's passwords
# # It's very extensible, so that at any point we can migrate to other hashing
# # functions, raise the number of iterations etc.
# # User's passwords will be updated upon first successful login.
# # hex_sha256 corresponds to the old (unsalted) way of storing passwords which
# # we deprecate for security reasons. The new scheme is PBKDF2 using SHA-512 as
# # as hash function with a minimum of 20000 rounds.
# pwd_context = CryptContext(
#     schemes=["pbkdf2_sha512", "hex_sha256"],
#     default="pbkdf2_sha512",
#     deprecated=["hex_sha256"],
#     pbkdf2_sha512__min_rounds=20000
# )

# try:
#     me.connect(db='mist2', host=config.MONGO_URI)
# except:
#     pass

# """Cloud entity model."""
# import mongoengine as me
# from hashlib import sha1
# import random, string
# from mist.core import config
# import mist.core.user


# def get_rand_token(num_of_chars=32):
#     token = ''.join(random.SystemRandom().choice(string.hexdigits[:16])
#                     for _ in range(num_of_chars))
#     return token

# try:
#     me.connect(db='mist2', host=config.MONGO_URI)
# except:
#     pass


# """Scrip entity model."""
# import mongoengine as me

# from Crypto.PublicKey import RSA
# import random, string

# import mist.core.user.models as ownermodel
# from mist.core import config
# try:
#     me.connect(db='mist2', host=config.MONGO_URI)
# except:
#     pass


# def get_rand_token(num_of_chars=32):
#     token = ''.join(random.SystemRandom().choice(string.hexdigits[:16])
#                     for _ in range(num_of_chars))
#     return token


# """Rule entity model."""
# import mongoengine as me

# from mist.core import config

# try:
#     me.connect(db='mist2', host=config.MONGO_URI)
# except:
#     pass


# """Script entity model."""
# import mongoengine as me

# from mist.core import config
# import random, string
# # from pymongo import MongoClient


# try:
#     me.connect(db='mist2', host=config.MONGO_URI)
# except:
#     pass

# def get_rand_token(num_of_chars=32):
#     token = ''.join(random.SystemRandom().choice(string.hexdigits[:16])
#                     for _ in range(num_of_chars))
#     return token


# class Script(me.Document):
#     """The basic Script Model."""
#     id = me.StringField(primary_key=True, default=get_rand_token(128))

#     name = me.StringField(required=True)
#     description = me.StringField()

#     user_id = me.StringField(required=True)   # TODO

#     # exec_type must be in ('executable', 'ansible', 'collectd_python_plugin')
#     exec_type = me.StringField(required=True,
#                                choices=['executable', 'ansible',
#                                         'collectd_python_plugin'])
#     # location_type must be in ('url', 'github', 'inline')
#     location_type = me.StringField(required=True,
#                                    choices=['url', 'github', 'inline'])
#     # script is (url, repo, source code, depending on location_type)
#     script = me.StringField(required=True)
#     # used for url (if archive) and repos
#     entrypoint = me.StringField()
#     # extra params, currently used only for collectd_python_plugin
#     extra = me.DictField()

#     deleted = me.BooleanField(default=False)

#     # def get_jobs(self):
#     #     """Get jobs related to script."""
#     #     conn = MongoClient(config.MONGO_URI)
#     #     db = conn['mist']
#     #     cursor = db.ansible_jobs.find({'script_id': self.id})
#     #     # FIXME

#     def as_dict(self):  # ToDO to_json
#         """Data represantation for api calls."""
#         return {
#             "script_id": str(self.id),
#             "name": self.name,
#             "description": self.description,
#             "exec_type": self.exec_type,
#             "location_type": self.location_type,
#             "entrypoint": self.entrypoint,
#             "extra": self.extra,
#             "script": self.script
#         }


# class Rule(me.Document):
#     """The basic Rule Model."""

#     rule_action = me.StringField()
#     metric = me.StringField()  # metric_id for builtin or custom metric
#     value = me.StringField()
#     machine = me.StringField()  # should be machine_id
#     cloud = me.StringField()  # should be cloud_id
#     ## machine_password = StrField()
#     operator = me.StringField()
#     command = me.StringField()
#     action = me.StringField()
#     aggregate = me.StringField(default='all')  # must be in ('all', 'avg', 'any')
#     reminder_offset = me.IntField()  # seconds to wait
#     # before sending notifications

#     def as_dict(self):
#         return json.loads(self.to_json())



# class Keypair(me.Document):
#     """An ssh keypair."""
#     id = me.StringField(primary_key=True, default=get_rand_token(128))

#     name = me.StringField()
#     public = me.StringField()
#     private = me.StringField()
#     default = me.BooleanField()
#     machines = me.ListField()
#     owner = me.ReferenceField(ownermodel.Owner)

#     def generate(self):
#         """Generates a new RSA keypair and assignes to self."""
#         from Crypto import Random
#         Random.atfork()
#         key = RSA.generate(2048)
#         self.private = key.exportKey()
#         self.public = key.exportKey('OpenSSH')

#     def isvalid(self):
#         """Checks if self is a valid RSA keypair."""
#         from Crypto import Random
#         Random.atfork()
#         message = 'Message 1234567890'
#         if self.public and 'ssh-rsa' in self.public:
#             public_key_container = RSA.importKey(self.public)
#             private_key_container = RSA.importKey(self.private)
#             encr_message = public_key_container.encrypt(message, 0)
#             decr_message = private_key_container.decrypt(encr_message)
#             if message == decr_message:
#                 return True
#         return False

#     def construct_public_from_private(self):
#         """Constructs pub key from self.private and assignes to self.public.
#         Only works for RSA.

#         """
#         from Crypto import Random
#         Random.atfork()
#         if 'RSA' in self.private:
#             try:
#                 key = RSA.importKey(self.private)
#                 public = key.publickey().exportKey('OpenSSH')
#                 self.public = public
#                 return True
#             except:
#                 pass
#         return False

#     def as_dict(self):
#         return json.loads(self.to_json())


# class HtmlSafeStrField(me.StringField):
#     """Escapes < and > when reading field."""

#     def to_mongo(self, value):
#         if value is None:
#             return value
#         value = value.replace("&", "&amp;")
#         value = value.replace("<", "&lt;")
#         value = value.replace(">", "&gt;")
#         return value


# class InstallationStatus(me.EmbeddedDocument):
#     # automatic: refers to automatic installations from mist.core
#     # manual: refers to manual deployments and everything from
#     #         standalone mist.io

#     # automatic:
#     # - preparing: Set on first API call before everything else
#     # - pending: Enabled on mist.monitor, submitted celery task
#     # - installing: Celery task running
#     # - failed: Ansible job failed (also set finished_at)
#     # - succeeded: Ansible job succeeded (also set finished_at)
#     # manual:
#     # - preparing: Same as for automatic
#     # - installing: Enabled on mist.monitor, returned command for manual install
#     # - succeeded: Set when activated_at is set (see below)
#     state = me.StringField()

#     manual = me.BooleanField()  # True only for mist.core automatic installations

#     activated_at = me.IntField()  # Data for period after started_at recieved

#     started_at = me.IntField()  # timestamp: First enable_monitoring API call

#     # following apply only for automatic:
#     finished_at = me.IntField()  # Ansible job completed (also set state)
#     stdout = me.StringField()  # Ansible job captured stdout/stderr mux streams
#     error_msg = me.StringField()

#     def as_dict(self):
#         return json.loads(self.to_json())


# class MonitorServer(me.EmbeddedDocument):
#     """A monitor server's details in a machine in a cloud."""

#     status = me.StringField()
#     uri = me.StringField()
#     users = me.IntField()
#     def as_dict(self):
#         return json.loads(self.to_json())


# class Machine(me.EmbeddedDocument):
#     """The basic Machine Model.
#     A saved machine in the machines list of some cloud.
#     For the time being, only bare metal machines are saved, for API clouds
#     we get the machine list from the provider.
#     """
#     provider_id = me.StringField()

#     ## hasMonitoring = BoolField()
#     uuid = me.StringField()
#     ## monitor_server = make_field(MonitorServer)()
#     dns_name = me.StringField()
#     public_ips = me.ListField()
#     ## collectd_password = StrField()
#     name = me.StringField()
#     ssh_port = me.IntField(default=22)
#     os_type = me.StringField(default='unix')
#     remote_desktop_port = me.IntField(default=3389)
#     cloud_id = me.StringField()
#     machine_id = me.StringField()
#     hasMonitoring = me.BooleanField()

#     monitor_server = me.EmbeddedDocumentField(MonitorServer)
#     collectd_password = me.StringField()
#     metrics = me.ListField()  # list of metric_id's
#     installation_status = me.EmbeddedDocumentField(InstallationStatus)
#     owner_id = me.StringField()

#     def get_owner(self):
#         import mist.core.user.models.User
#         return mist.core.user.models.User.objects.get(id=self.owner_id)

#     def get_cloud(self):
#         return mist.core.cloud.models.Cloud.objects.get(id=self.cloud_id)

#     def as_dict(self):
#         return json.loads(self.to_json())


# class Cloud(me.Document):
#     """The basic Cloud Model.A cloud vm provider cloud"""
#     id = me.StringField(primary_key=True, default=get_rand_token(128))
#     enabled = me.BooleanField()
#     machine_count = me.IntField()
#     apiurl = me.StringField()
#     apikey = HtmlSafeStrField()
#     apisecret = me.StringField()
#     title = HtmlSafeStrField()
#     tenant_name = HtmlSafeStrField()
#     auth_version = HtmlSafeStrField()
#     region = HtmlSafeStrField()
#     poll_interval = me.IntField(default=10000)
#     provider = HtmlSafeStrField()
#     compute_endpoint = me.StringField()
#     key_file = me.StringField()
#     cert_file = me.StringField()
#     ca_cert_file = me.StringField()
#     ssh_port = me.IntField(default=22)
#     docker_port = me.IntField(default=4243)
#     machines = me.EmbeddedDocumentListField(Machine)
#     starred = me.ListField()
#     unstarred = me.ListField()
#     images_location = me.StringField()
#     owner_id = me.StringField()

#     @property
#     def machines_dict(self):
#         machines = {}
#         for machine in self.machines:
#             machines[machine.machine_id] = machine
#         return machines

#     def get_owner(self):

#         return mist.core.user.models.User.objects.get(id=self.owner_id)

#     def get_id(self):
#         if not self.id:
#             self.id = get_rand_token(128)
#         return self.id

#     def as_dict(self):
#         return json.loads(self.to_json())



# class ReferenceDocumentListField(me.ListField):
#     # def __init__(self, field=None, **kwargs):
#     #     self.field = me.ReferenceField(field)
#     #     kwargs.setdefault('default', lambda: [])
#     #     super(ReferenceDocumentListField, self).__init__(**kwargs)
#     def objects(self,**kwargs):

#         print self

# class HtmlSafeStrField(me.StringField):
#     """Escapes < and > when reading field."""

#     def to_mongo(self, value):
#         if value is None:
#             return value
#         value = value.replace("&", "&amp;")
#         value = value.replace("<", "&lt;")
#         value = value.replace(">", "&gt;")
#         return value




# class Metric(me.Document):
#     """A custom metric"""

#     name = me.StringField()
#     unit = me.StringField()

#     def format_value(self, value):
#         if self.unit in ('B', 'B/s'):
#             if value < 1024:
#                 fval = "%d B" % int(value)
#             elif value < 1024 * 1024:
#                 fval = "%.1f KB" % (float(value) / 1024)
#             else:
#                 fval = "%.1f MB" % (float(value) / 1024 / 1024)
#             if self.unit == 'B/s':
#                 fval += '/s'
#         elif self.unit in ('%',):
#             fval = "%.1f%%" % float(value)
#         else:
#             fval = "%s %s" % (value, self.unit)
#         return fval
#     def as_dict(self):
#         return {
#             "name": self.name,
#             "unit": self.unit
#         }


# class Feedback(me.EmbeddedDocument):
#     company_name = me.StringField()
#     country = me.StringField()
#     number_of_people = me.StringField()
#     number_of_servers = me.StringField()

#     submitted = me.BooleanField()
#     alternatives = me.StringField()
#     discover = me.StringField()
#     follow_up = me.StringField()  # why not bool?
#     hosted = me.ListField()
#     improve = me.StringField()
#     satisfied = me.StringField()

#     def as_dict(self):
#         return json.loads(self.to_json())



# class Plan(me.EmbeddedDocument):
#     title = me.StringField()
#     isTrial = me.BooleanField()
#     machine_limit = me.IntField()
#     started = me.FloatField()
#     expiration = me.FloatField()
#     promo_code = me.StringField()

#     def has_expired(self):
#         return bool(self.expiration and self.expiration < time())

#     def extend(self, days):
#         """Push expiration date that many days in the future.

#         If no expiration date is set, it sets it that many days in the future
#         from now.

#         """
#         if not self.expiration or self.expiration < time():
#             self.expiration = time()
#         self.expiration += 60 * 60 * 24 * days

#     def as_dict(self):
#         return json.loads(self.to_json())

#     def __str__(self):
#         return "\n".join([
#             "title: %s (trial=%s, promo=%s)" % (self.title, self.isTrial, self.promo_code),
#             "machine_limit: %s" % self.machine_limit,
#             "started: %s" % mist.core.helpers.ts_to_str(self.started),
#             "expires: %s" % mist.core.helpers.ts_to_str(self.expiration),
#         ])



# class SocialAuthUser(me.Document):
#     """
#     This class is used instead of the UserMixin so that there is better control
#     of what is changed and what not. Eventually all the changes are pushed to Memcached
#     """

#     secondary_id = me.StringField()
#     access_token = me.StringField()
#     provider_str = me.StringField()
#     uid_str = me.StringField()
#     extra_data = me.DictField()

#     # TODO fix social_auth support

#     # @staticmethod
#     # def get_user_with_social_auth_creds(uid=None, provider=None, email=None):
#     #     """Get SocialAuthUser using multiple keys if you have to"""

#     #     if not provider and not uid and not email:
#     #         raise ValueError('All parameters are None')
#     #     elif not uid:
#     #         raise ValueError('Uid is None')
#     #     elif not provider:
#     #         raise ValueError('Provider is None')

#     #     query = {'social_auth_users.%s.uid_str' % provider: uid}
#     #     if email:
#     #         query['email'] = email

#     #     log.info('Searching for SocialAuthUser with parameters %s, %s, %s and '
#     #              'query will be %s' % (uid, provider, email, query))
#     #     conn = MongoClient(config.MONGO_URI)
#     #     db = conn['mist']
#     #     cursor = db.users.find(query)
#     #     log.info('Size of mongo cursor is %s' % cursor.count())
#     #     if cursor.count() > 1:
#     #         raise SystemError(
#     #             'More than one users with the same external authentication '
#     #             'credentials %s exists!!!!' % query)
#     #     elif cursor.count() == 0:
#     #         raise UserNotFoundError
#     #     user_dict = cursor[0]
#     #     log.info('User returned is %s' % user_dict['email'])
#     #     return User(_dict=user_dict)
#     def as_dict(self):
#         return json.loads(self.to_json())


# class Owner(me.Document):
#     id = me.StringField(primary_key=True, default=get_rand_token(128))


#     @property
#     def keypairs(self):
#         if not self._keypairs:
#             self._keypairs = Keypair.objects(owner=self)
#         return self._keypairs

#     # _keypairs = me.ListField(me.ReferenceField(Keypair))
#     clouds = me.ListField(me.ReferenceField(Cloud))
#     rules = me.MapField(field=me.ReferenceField(Rule))
#     metrics = me.MapField(field=me.ReferenceField(Metric))

#     activation_date = me.FloatField()  # TODO: Use datetime object
#     rule_counter = me.IntField()
#     total_machine_count = me.IntField()

#     script_ids = me.ListField()  # FIXME: This should be a list of RefFields

#     meta = {
#         'allow_inheritance': True,
#         'ordering': ['-activation_date'],
#     }

#     def get_keypair(self, name):
#         keypair_ids = self.to_mongo()["keypairs"]
#         try:
#             keypair = Keypair.objects.get(id__in=keypair_ids, name=name)
#             return keypair
#         except:
#             return False


#     def get_default_keypair(self):
#         keypair_ids = self.to_mongo()["keypairs"]
#         try:
#             keypair = Keypair.objects.get(id__in=keypair_ids, default=True)
#             return keypair
#         except:
#             return False


#     @property
#     def clouds_dict(self):
#         # TODO: This must be deprecated
#         clouds = {}
#         for cloud in self.clouds:
#             clouds[cloud.id] = cloud
#         return clouds

#     def count_mon_machines(self):
#         # TODO: This must be deprecated
#         return Machine.objects(owner_id=self.id, hasMonitoring=True).count()

#     def get_id(self):
#         # TODO: This must be deprecated
#         if not self.id:
#             self.id = get_rand_token(128)
#         return self.id

#     def get_external_id(self, service):
#         return mist.core.helpers.encrypt2(self.id, key_salt=service,
#                                           no_iv=True)

#     def as_dict(self):
#         # FIXME: Now, this is just silly
#         return json.loads(self.to_json())


# class Organization(Owner):
#     name = me.StringField()


# class User(Owner):
#     mist_api_token = me.StringField()
#     last_name = HtmlSafeStrField()
#     feedback = me.EmbeddedDocumentField(Feedback)
#     plans = me.EmbeddedDocumentListField(Plan)

#     activation_key = me.StringField()
#     customerId = me.StringField()
#     email = HtmlSafeStrField()
#     first_name = HtmlSafeStrField()
#     invitation_accepted = me.FloatField()
#     invitation_date = me.FloatField()
#     last_login = me.FloatField()
#     password = me.StringField()
#     password_set_token = me.StringField()
#     password_set_token_created = me.FloatField()
#     password_set_user_agent = me.StringField()
#     registration_date = me.FloatField()
#     role = me.StringField()
#     status = me.StringField()
#     card = me.StringField()
#     selected_plan = me.StringField()
#     promo_codes = me.ListField()
#     enterprise_plan = me.DictField()
#     is_ibm_user = me.BooleanField()

#     open_id_url = HtmlSafeStrField()
#     g_plus_url = HtmlSafeStrField()
#     github_url = HtmlSafeStrField()

#     password_reset_token_ip_addr = me.StringField()
#     password_reset_token = me.StringField()
#     password_reset_token_created = me.FloatField()
#     user_agent = me.StringField()
#     social_auth_users = me.MapField(field=me.ReferenceField(SocialAuthUser))
#     username = me.StringField()

#     def set_password(self, password):
#         """Update user's password."""
#         # could perform strength measuring first
#         hashed_pwd = pwd_context.encrypt(password)
#         self.password = hashed_pwd
#         self.save()

#     def check_password(self, password):
#         """
#         Return True if password matches, False otherwise.
#         This will also update the password if it's using a deprecated scheme.
#         If user.password is empty because the user registered through SSO then
#         the password passed as argument should be empty otherwise False will be
#         returned.
#         """
#         if not self.password or not password:
#             return False
#         ok, new_hash = pwd_context.verify_and_update(password, self.password)
#         if not ok:
#             return False
#         if new_hash:
#             # hashed password was using a deprecated scheme, update it
#             log.info("Updating user's password.")
#             self.password = new_hash
#             self.save()
#         return True


#     def get_script(self, script_id):
#         try:
#             script = Script.objects.get(id=script_id, user_id=self.id)
#         except DoesNotExist:
#             raise NotFoundError("Script: '%s'" % script_id)
#         return script

#     def get_scripts(self, deleted=False):
#         scripts = Script.objects(user_id=self.id, deleted=deleted)
#         return scripts

#     def get_tags_for_resource_type(self, resource_type, **kwargs):
#         user_id = self.get_id()
#         query = {}
#         query["user_id"] = user_id
#         res_type , properties = mist.core.helpers.transform_resource_properties(kwargs)
#         if res_type:
#             properties["resource_type"] = res_type
#             query["resources__exact"] = Resource(**resource_kwargs)
#         else:
#             query["resources__resource_type__in"] = resource_type
#         tags = Tag.objects(**query)
#         clean_tags = []
#         for tag in tags:
#             if not tag.resources:
#                 tag.delete()
#             else:
#                 tag = tag.to_json()
#                 clean_tags.append(tag)
#         return clean_tags

#     def get_tag(self, tag_key, resource_type, **kwargs):
#         conn = MongoClient(config.MONGO_URI)
#         db = conn['mist']
#         query_dict = {}
#         query_dict['resource_type'] = resource_type
#         query_dict['tag_id'] = tag_key
#         query_dict['email'] = self.email

#         for key in kwargs:
#             if key in ('cloud_id', 'machine_id'):
#                 query_dict[key] = kwargs[key]
#         tags_cursor = db.tags.find(query_dict)
#         if tags_cursor.count() > 0:
#             tag = Tag(mongo_client=self._mongo_client)
#             tag.get_from_field('_id', tags_cursor[0].get('_id'))
#             return tag
#             #return Tag(tags_cursor[0], mongo_client=self._mongo_client)

#         return None

#     def remove_tags(self, resource_type, **kwargs):
#         conn = MongoClient(config.MONGO_URI)
#         db = conn['mist']
#         query_dict = {}
#         query_dict['resource_type'] = resource_type
#         query_dict['email'] = self.email
#         for key in kwargs:
#             if key in ('cloud_id', 'machine_id'):
#                 query_dict[key] = kwargs[key]
#         tags_cursor = db.tags.remove(query_dict)

#         return True

#     def cascade_save(self, *args, **kwargs):
#         """Recursively saves any references /
#            generic references on the document"""
#         _refs = kwargs.get('_refs', []) or []

#         ReferenceField = me.common._import_class('ReferenceField')
#         GenericReferenceField = me.common._import_class('GenericReferenceField')
#         MapField = me.common._import_class('MapField')
#         ListField = me.common._import_class('ListField')

#         for name, cls in self._fields.items():
#             if not isinstance(cls, (me.ReferenceField,
#                                     me.GenericReferenceField,
#                                     me.MapField, me.ListField)):
#                 continue
#             if isinstance(cls, me.MapField):
#                 refs = self._data.get(name).values()
#             if isinstance(cls, me.ListField):
#                 refs = self._data.get(name)
#             if isinstance(cls, (me.ReferenceField,
#                                 me.GenericReferenceField)):
#                 refs = [self._data.get(name)]

#             for ref in refs:
#                 if not ref or isinstance(ref, DBRef):
#                     continue

#                 if not getattr(ref, '_changed_fields', True):
#                     continue

#                 ref_id = "%s,%s" % (ref.__class__.__name__, str(ref._data))
#                 if ref and ref_id not in _refs:
#                     _refs.append(ref_id)
#                     kwargs["_refs"] = _refs
#                     ref.save(**kwargs)
#                     ref._changed_fields = []
#         self.save()


# class Promo(me.Document):
#     code = me.StringField()
#     url_token = me.StringField()
#     plans = me.ListField()
#     users = me.ListField()
#     max_users = me.IntField()
#     discount = me.IntField()
#     duration = me.IntField()
#     expiration = me.FloatField()
#     stripe_coupon_id = me.StringField()
#     send_to_purchase = me.BooleanField()


#     def describe(self):
#         """Automatically creates a human readable description for promo."""
#         discount = self.discount
#         days = self.duration
#         duration = "%d days" % days
#         if days >= 30:
#             months = round(float(days) / 30)
#             duration = "%d month" % months
#             if months > 1:
#                 duration += 's'
#             if not months % 12:
#                 years = months / 12
#                 duration = "%d year" % years
#                 if years > 1:
#                     duration += 's'
#         return "%d%% off for %s" % (discount, duration)

#     def as_dict(self):
#         return json.loads(self.to_json())


#     def api_view(self):
#         return {
#             'plans': self.plans,
#             'title': self.code,
#             'users': self.users,
#             'maxUsers': self.max_users,
#             'discount': self.discount,
#             'duration': self.duration,
#             'expiration': date.fromtimestamp(self.expiration).isoformat(),
#             'urlToken': self.url_token,
#             'description': self.describe(),
#             'stripeCouponId': self.stripe_coupon_id,
#             'sendToPurchase': self.send_to_purchase
#         }


