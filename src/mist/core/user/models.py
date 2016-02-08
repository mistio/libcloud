"""User entity model."""
import mongoengine as me
from mongoengine import DoesNotExist

from pymongo import MongoClient
from memcache import Client as MemcacheClient
from passlib.context import CryptContext

from mist.io.exceptions import MachineNotFoundError, NotFoundError
import mist.io.model

import mist.core.helpers
from mist.core.model import OldScript, User2UUID

from mist.core.script.models import Script
from mist.core.cloud.models import Cloud
from mist.core.keypair.models import Keypair
from mist.core.rule.models import Rule
from mist.core.exceptions import UserNotFoundError

from mist.core import config
import logging

logging.basicConfig(level=config.PY_LOG_LEVEL,
                    format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)
log = logging.getLogger(__name__)
# Passwords settings
# Here we define the password manager used for user's passwords
# It's very extensible, so that at any point we can migrate to other hashing
# functions, raise the number of iterations etc.
# User's passwords will be updated upon first successful login.
# hex_sha256 corresponds to the old (unsalted) way of storing passwords which
# we deprecate for security reasons. The new scheme is PBKDF2 using SHA-512 as
# as hash function with a minimum of 20000 rounds.
pwd_context = CryptContext(
    schemes=["pbkdf2_sha512", "hex_sha256"],
    default="pbkdf2_sha512",
    deprecated=["hex_sha256"],
    pbkdf2_sha512__min_rounds=20000
)

try:
    me.connect(db='mist2', host=config.MONGO_URI)
except:
    pass

class HtmlSafeStrField(me.StringField):
    """Escapes < and > when reading field."""

    def cast2front(self, back_value=None):
        front_value = super(HtmlSafeStrField, self).cast2front(back_value)
        front_value.replace("&", "&amp;")
        front_value.replace("<", "&lt;")
        front_value.replace(">", "&gt;")
        return front_value


class User(me.Document):
    """The basic model class is User. It contains all the methods
    necessary to find and save users in memcache and in mongo.
    It transforms the user dict into an object with consistent
    attributes instead of inconsistent dict with missing keys.

    """

    email = me.StringField()
    mist_api_token = me.StringField()
    clouds = me.ListField(me.ReferenceField(Cloud)) # make_field(Clouds)()
    keypairs = me.ListField(me.ReferenceField(Keypair)) # make_field(Keypairs)()


    activation_date = me.FloatField()
    activation_key = me.StringField()
    clouds = me.ListField(me.ReferenceField(Cloud)) # make_field(Clouds)()
    customerId = me.StringField()
    email = HtmlSafeStrField()
    # feedback = make_field(Feedback)() ToDo
    first_name = HtmlSafeStrField()
    invitation_accepted = me.FloatField()
    invitation_date = me.FloatField()
    last_login = me.FloatField()
    last_name = HtmlSafeStrField()
    password = me.StringField()
    password_set_token = me.StringField()
    password_set_token_created = me.FloatField()
    password_set_user_agent = me.StringField()
    # plans = make_field(Plans)() ToDo
    registration_date = me.FloatField()
    role = me.StringField()
    rules = me.ListField(me.ReferenceField(Rule)) # make_field(Rules)()
    rule_counter = me.IntField()
    status = me.StringField()
    total_machine_count = me.IntField()
    card = me.StringField()
    selected_plan = me.StringField()
    promo_codes = me.ListField()
    # metrics = make_field(Metrics)() ToDo
    enterprise_plan = me.DictField()
    script_ids = me.ListField()
    is_ibm_user = me.BooleanField()

    open_id_url = HtmlSafeStrField()
    g_plus_url = HtmlSafeStrField()
    github_url = HtmlSafeStrField()

    password_reset_token_ip_addr = me.StringField()
    password_reset_token = me.StringField()
    password_reset_token_created = me.FloatField()
    user_agent = me.StringField()
    # social_auth_users = make_field(SocialAuthUsers)() ToDo
    username = me.StringField()

    def __repr__(self):
        return super(User, self).__repr__(['email'])

    def get_from_field(self, key, value, flush=False):
        super(User, self).get_from_field(key, value, flush)
        if not self:
            raise UserNotFoundError("%r:%r" % (key, value))

    def get_from_email(self, email):
        self.get_from_field('email', email)

    def count_mon_machines(self):
        count = 0
        for cloud_id in self.clouds:
            cloud = self.clouds[cloud_id]
            for machine_id in cloud.machines:
                if cloud.machines[machine_id].hasMonitoring:
                    count += 1
        return count

    def get_uuid_entry(self):
        user2uuid = User2UUID(mongo_client=self._mongo_client)
        user2uuid.get_from_email(self.email)
        if not user2uuid:
            user2uuid.email = self.email
        return user2uuid

    def set_password(self, password):
        """Update user's password."""
        # could perform strength measuring first
        hashed_pwd = pwd_context.encrypt(password)
        with self.lock_n_load():
            self.password = hashed_pwd
            self.save()

    def check_password(self, password):
        """
        Return True if password matches, False otherwise.
        This will also update the password if it's using a deprecated scheme.
        If user.password is empty because the user registered through SSO then
        the password passed as argument should be empty otherwise False will be
        returned.
        """
        if not self.password or not password:
            return False
        ok, new_hash = pwd_context.verify_and_update(password, self.password)
        if not ok:
            return False
        if new_hash:
            # hashed password was using a deprecated scheme, update it
            log.info("Updating user's password.")
            with self.lock_n_load():
                self.password = new_hash
                self.save()
        return True

    def resolve_uuid(self, uuid):
        for cloud_id, cloud in self.clouds.items():
            for machine_id, machine in cloud.machines.items():
                if machine.uuid == uuid:
                    return cloud_id, machine_id
        raise MachineNotFoundError("uuid:%s" % uuid)

    def get_script(self, script_id):
        try:
            script = Script.objects.get(id=script_id, user_id=self.get_id())
        except DoesNotExist:
            raise NotFoundError("Script: '%s'" % script_id)
        return script

    def get_scripts(self, deleted=False):
        if self.script_ids:
            for script_id in self.script_ids:
                script = OldScript(mongo_client=self._mongo_client)
                script.get_from_field('script_id', script_id)
                script = script.as_dict()
                if script:
                    kwargs = {
                        "user_id": self.get_id(),
                        "name": script["name"],
                        "description": script["description"],
                        "script": script["script"],
                        "exec_type": script["exec_type"],
                        "location_type": script["location_type"],
                        "entrypoint": script["entrypoint"],
                        "extra": script["extra"]
                    }
                    Script(**kwargs).save()
            with self.lock_n_load():
                self.script_ids = []
                self.save()
        scripts = Script.objects(user_id=self.get_id(), deleted=deleted)

        # scripts = []
        # for script_id in self.script_ids:
        #     try:
        #         script = self.get_script(script_id)
        #         if deleted or not script.deleted:
        #             scripts.append(script)
        #     except NotFoundError:
        #         pass
        return scripts

    def get_tags_for_resource_type(self, resource_type, **kwargs):
        conn = MongoClient(config.MONGO_URI)
        db = conn['mist']
        query_dict = {}
        query_dict['resource_type'] = resource_type
        query_dict['email'] = self.email

        for key in kwargs:
            if key in ('cloud_id', 'machine_id'):
                query_dict[key] = kwargs[key]
        tags_cursor = db.tags.find(query_dict)

        tags = [tag for tag in tags_cursor]

        return tags

    def get_tag(self, tag_key, resource_type, **kwargs):
        conn = MongoClient(config.MONGO_URI)
        db = conn['mist']
        query_dict = {}
        query_dict['resource_type'] = resource_type
        query_dict['tag_id'] = tag_key
        query_dict['email'] = self.email

        for key in kwargs:
            if key in ('cloud_id', 'machine_id'):
                query_dict[key] = kwargs[key]
        tags_cursor = db.tags.find(query_dict)
        if tags_cursor.count() > 0:
            tag = Tag(mongo_client=self._mongo_client)
            tag.get_from_field('_id', tags_cursor[0].get('_id'))
            return tag
            #return Tag(tags_cursor[0], mongo_client=self._mongo_client)

        return None

    def remove_tags(self, resource_type, **kwargs):
        conn = MongoClient(config.MONGO_URI)
        db = conn['mist']
        query_dict = {}
        query_dict['resource_type'] = resource_type
        query_dict['email'] = self.email
        for key in kwargs:
            if key in ('cloud_id', 'machine_id'):
                query_dict[key] = kwargs[key]
        tags_cursor = db.tags.remove(query_dict)

        return True

    def __eq__(self, other):
        return isinstance(other, self.__class__) and \
               self._dict['_id'] == other._dict['_id']

    def __ne__(self, other):
        return not self.__eq__(other)

    def get_id(self):
        return str(self._dict['_id'])

    def get_from_id(self, oid):
        if isinstance(oid, basestring):
            oid = ObjectId(oid)
        return self.get_from_field('_id', oid)

    def get_external_id(self, service):
        return mist.core.helpers.encrypt2(self.get_id(), key_salt=service,
                                          no_iv=True)

    def get_from_external_id(self, oid, service):
        return self.get_from_id(mist.core.helpers.decrypt2(
            oid, key_salt=service, no_iv=True
        ))


def get_all_users(mongo_uri=None):
    conn = MongoClient(mongo_uri or config.MONGO_URI)
    db = conn['mist']
    ret = []
    users_cursor = db.users.find().sort('activation_date', -1)
    cache = MemcacheClient(config.MEMCACHED_HOST)
    return (User(user_dict, conn, cache) for user_dict in users_cursor)


def get_users_count(mongo_uri=None, confirmed=False):
    "return the number of all users, optionally confirmed only users"
    conn = MongoClient(mongo_uri or config.MONGO_URI)
    db = conn['mist']
    if confirmed:
        users_count = db.users.find({'status': 'confirmed'})
    else:
        users_count = db.users.find()
    return users_count.count()