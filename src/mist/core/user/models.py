"""User entity model."""
import mongoengine as me
from datetime import date
from time import time
from pymongo import MongoClient
from passlib.context import CryptContext
from bson.dbref import DBRef

from mist.io.exceptions import MachineNotFoundError, NotFoundError

# from mist.core.helpers import get_rand_token, ts_to_str, encrypt2
import mist.core.helpers
from mist.core.exceptions import UserNotFoundError

from mist.core import config
import logging
import json
import uuid

from mist.core.rbac.models import Policy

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

    def to_mongo(self, value):
        if value is None:
            return value
        value = value.replace("&", "&amp;")
        value = value.replace("<", "&lt;")
        value = value.replace(">", "&gt;")
        return value


class Feedback(me.EmbeddedDocument):
    company_name = me.StringField()
    country = me.StringField()
    number_of_people = me.StringField()
    number_of_servers = me.StringField()

    submitted = me.BooleanField()
    alternatives = me.StringField()
    discover = me.StringField()
    follow_up = me.StringField()  # why not bool?
    hosted = me.ListField()
    improve = me.StringField()
    satisfied = me.StringField()

    def as_dict(self):
        return json.loads(self.to_json())


class Plan(me.EmbeddedDocument):
    title = me.StringField()
    isTrial = me.BooleanField()
    machine_limit = me.IntField()
    started = me.FloatField()
    expiration = me.FloatField()
    promo_code = me.StringField()

    def has_expired(self):
        return bool(self.expiration and self.expiration < time())

    def extend(self, days):
        """Push expiration date that many days in the future.

        If no expiration date is set, it sets it that many days in the future
        from now.

        """
        if not self.expiration or self.expiration < time():
            self.expiration = time()
        self.expiration += 60 * 60 * 24 * days

    def as_dict(self):
        return json.loads(self.to_json())

    def __str__(self):
        return "\n".join([
            "title: %s (trial=%s, promo=%s)" % (self.title, self.isTrial,
                                                self.promo_code),
            "machine_limit: %s" % self.machine_limit,
            "started: %s" % mist.core.helpers.ts_to_str(self.started),
            "expires: %s" % mist.core.helpers.ts_to_str(self.expiration),
        ])


class SocialAuthUser(me.Document):
    """
    Class used to store the data that the authentication provider shares
    with mist when a user logs or signs up using same external authentication
    mechanism.
    """

    provider = me.StringField(required=True)

    # This is the unique id that the authentication provider uses to
    provider_id = me.StringField(required=True, unique=True)

    user_id = me.StringField(required=True)

    access_token = me.StringField()
    extra_data = me.DictField()

    # TODO fix social_auth support

    def get_user(self):
        if self.user_id:
            try:
                user = User.objects.get(id=self.user_id)
                return user
            except me.DoesNotExist:
                pass
        return None

    def set_user(self, user):
        """
        Set user
        User can be an instance of `User` and nothing else
        """
        self.user_id = user.get_id()
        return user

    # @staticmethod
    # def get_user_with_social_auth_creds(uid=None, provider=None, email=None):
    #     """Get SocialAuthUser using multiple keys if you have to"""

    #     if not provider and not uid and not email:
    #         raise ValueError('All parameters are None')
    #     elif not uid:
    #         raise ValueError('Uid is None')
    #     elif not provider:
    #         raise ValueError('Provider is None')

    #     query = {'social_auth_users.%s.uid_str' % provider: uid}
    #     if email:
    #         query['email'] = email

    #     log.info('Searching for SocialAuthUser with parameters %s, %s, %s and '
    #              'query will be %s' % (uid, provider, email, query))
    #     conn = MongoClient(config.MONGO_URI)
    #     db = conn['mist']
    #     cursor = db.users.find(query)
    #     log.info('Size of mongo cursor is %s' % cursor.count())
    #     if cursor.count() > 1:
    #         raise SystemError(
    #             'More than one users with the same external authentication '
    #             'credentials %s exists!!!!' % query)
    #     elif cursor.count() == 0:
    #         raise UserNotFoundError
    #     user_dict = cursor[0]
    #     log.info('User returned is %s' % user_dict['email'])
    #     return User(_dict=user_dict)
    def as_dict(self):
        return json.loads(self.to_json())


class Owner(me.Document):

    id = me.StringField(primary_key=True, default=lambda:uuid.uuid4().hex)

    activation_date = me.FloatField()  # TODO: Use datetime object
    rule_counter = me.IntField()
    total_machine_count = me.IntField()

    meta = {
        'allow_inheritance': True,
        'ordering': ['-activation_date'],
    }

    def get_id(self):
        # TODO: This must be deprecated
        if not self.id:
            self.id = lambda:uuid.uuid4().hex
        return self.id

    def get_external_id(self, service):
        return mist.core.helpers.encrypt2(self.id, key_salt=service,
                                          no_iv=True)

    def as_dict(self):
        # FIXME: Now, this is just silly
        return json.loads(self.to_json())


class Metric(me.Document):
    """A custom metric"""

    name = me.StringField()
    unit = me.StringField()

    def format_value(self, value):
        if self.unit in ('B', 'B/s'):
            if value < 1024:
                fval = "%d B" % int(value)
            elif value < 1024 * 1024:
                fval = "%.1f KB" % (float(value) / 1024)
            else:
                fval = "%.1f MB" % (float(value) / 1024 / 1024)
            if self.unit == 'B/s':
                fval += '/s'
        elif self.unit in ('%',):
            fval = "%.1f%%" % float(value)
        else:
            fval = "%s %s" % (value, self.unit)
        return fval

    def as_dict(self):
        return {
            "name": self.name,
            "unit": self.unit
        }


class Rule(me.Document):
    """The basic Rule Model."""

    rule_action = me.StringField()
    metric = me.StringField()  # metric_id for builtin or custom metric
    value = me.StringField()
    ## machine_password = StrField()
    operator = me.StringField()
    command = me.StringField()
    action = me.StringField()
    aggregate = me.StringField(default='all')  # must be in ('all','avg','any')
    reminder_offset = me.IntField()  # seconds to wait
    # before sending notifications

    def as_dict(self):
        return json.loads(self.to_json())


class User(Owner):
    email = HtmlSafeStrField()
    mist_api_token = me.StringField()
    last_name = HtmlSafeStrField()
    feedback = me.EmbeddedDocumentField(Feedback, default=Feedback())

    activation_key = me.StringField()
    customerId = me.StringField()
    first_name = HtmlSafeStrField()
    invitation_accepted = me.FloatField()
    invitation_date = me.FloatField()
    last_login = me.FloatField()
    password = me.StringField()
    password_set_token = me.StringField()
    password_set_token_created = me.FloatField()
    password_set_user_agent = me.StringField()
    registration_date = me.FloatField()
    role = me.StringField()
    status = me.StringField()
    card = me.StringField()
    selected_plan = me.StringField()
    promo_codes = me.ListField()
    enterprise_plan = me.DictField()
    is_ibm_user = me.BooleanField()

    open_id_url = HtmlSafeStrField()
    g_plus_url = HtmlSafeStrField()
    github_url = HtmlSafeStrField()

    password_reset_token_ip_addr = me.StringField()
    password_reset_token = me.StringField()
    password_reset_token_created = me.FloatField()
    user_agent = me.StringField()
    social_auth_users = me.MapField(field=me.ReferenceField(SocialAuthUser))
    username = me.StringField()
    metrics = me.MapField(field=me.ReferenceField(Metric))
    rules = me.MapField(field=me.ReferenceField(Rule))
    plans = me.EmbeddedDocumentListField(Plan)

    def __str__(self):
        return self.email

    def count_mon_machines(self):
        clouds = Cloud.objects(owner=self)
        count = Machine.objects(cloud__in=clouds, hasMonitoring=True).count()
        return count

    def set_password(self, password):
        """Update user's password."""
        # could perform strength measuring first
        hashed_pwd = pwd_context.encrypt(password)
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
            self.password = new_hash
            self.save()
        return True

    def get_tags_for_resource_type(self, resource_type, **kwargs):
        user_id = self.get_id()
        query = {}
        query["user_id"] = user_id
        res_type, properties = mist.core.helpers.transform_resource_properties(kwargs)
        if res_type:
            properties["resource_type"] = res_type
            query["resources__exact"] = Resource(**resource_kwargs)
        else:
            query["resources__resource_type__in"] = resource_type
        tags = Tag.objects(**query)
        clean_tags = []
        for tag in tags:
            if not tag.resources:
                tag.delete()
            else:
                tag = tag.to_json()
                clean_tags.append(tag)
        return clean_tags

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

    def cascade_save(self, *args, **kwargs):
        """Recursively saves any references /
           generic references on the document"""
        _refs = kwargs.get('_refs', []) or []

        ReferenceField = me.common._import_class('ReferenceField')
        GenericReferenceField = me.common._import_class('GenericReferenceField')
        MapField = me.common._import_class('MapField')
        ListField = me.common._import_class('ListField')

        for name, cls in self._fields.items():
            if not isinstance(cls, (me.ReferenceField,
                                    me.GenericReferenceField,
                                    me.MapField, me.ListField)):
                continue
            if isinstance(cls, me.MapField):
                refs = self._data.get(name).values()
            if isinstance(cls, me.ListField):
                refs = self._data.get(name)
            if isinstance(cls, (me.ReferenceField,
                                me.GenericReferenceField)):
                refs = [self._data.get(name)]

            for ref in refs:
                if not ref or isinstance(ref, DBRef):
                    continue

                if not getattr(ref, '_changed_fields', True):
                    continue

                ref_id = "%s,%s" % (ref.__class__.__name__, str(ref._data))
                if ref and ref_id not in _refs:
                    _refs.append(ref_id)
                    kwargs["_refs"] = _refs
                    ref.save(**kwargs)
                    ref._changed_fields = []
        self.save()


class Promo(me.Document):
    code = me.StringField()
    url_token = me.StringField()
    plans = me.ListField()
    users = me.ListField()
    max_users = me.IntField()
    discount = me.IntField()
    duration = me.IntField()
    expiration = me.FloatField()
    stripe_coupon_id = me.StringField()
    send_to_purchase = me.BooleanField()

    def describe(self):
        """Automatically creates a human readable description for promo."""
        discount = self.discount
        days = self.duration
        duration = "%d days" % days
        if days >= 30:
            months = round(float(days) / 30)
            duration = "%d month" % months
            if months > 1:
                duration += 's'
            if not months % 12:
                years = months / 12
                duration = "%d year" % years
                if years > 1:
                    duration += 's'
        return "%d%% off for %s" % (discount, duration)

    def as_dict(self):
        return json.loads(self.to_json())

    def api_view(self):
        return {
            'plans': self.plans,
            'title': self.code,
            'users': self.users,
            'maxUsers': self.max_users,
            'discount': self.discount,
            'duration': self.duration,
            'expiration': date.fromtimestamp(self.expiration).isoformat(),
            'urlToken': self.url_token,
            'description': self.describe(),
            'stripeCouponId': self.stripe_coupon_id,
            'sendToPurchase': self.send_to_purchase
        }


class Team(me.EmbeddedDocument):
    id = me.StringField(default=lambda:uuid.uuid4().hex)
    name = me.StringField(required=True)
    description = me.StringField()
    members = me.ListField(me.ReferenceField(User))
    policy = me.EmbeddedDocumentField(Policy,
                                      default=lambda: Policy(operator='DENY'),
                                      required=True)
    
    def as_dict(self):
        return json.loads(self.to_json())

    def __str__(self):
        return '%s (%d members)' % (self.name, len(self.members))


class Organization(Owner):
    name = me.StringField(required=True) #, unique=True)
    members = me.ListField(me.ReferenceField(User), required=True)
    teams = me.EmbeddedDocumentListField(
        Team,
        default=lambda: [Team(name='Owners', policy=Policy(operator='ALLOW'))]
    )
    email = me.StringField(default="beta@mist.io")

    def __str__(self):
        return '%s (%d teams - %d members)' % (self.name, len(self.teams),
                                               len(self.members))

    def get_team(self, team_name):
        return self.teams.get(name=team_name)

    def get_team_by_id(self, team_id):
        return self.teams.get(id=team_id)

    def add_member_to_team(self, team_name, user):
        team = self.get_team(team_name)
        if user not in team.members:
            team.members.append(user)
        if user not in self.members:
            self.members.append(user)

    def add_member_to_team_by_id(self, team_id, user):
        team = self.get_team_by_id(team_id)
        if user not in team.members:
            team.members.append(user)
        if user not in self.members:
            self.members.append(user)

    def remove_member_from_team(self, team_name, user):
        team = self.get_team(team_name)
        for i, member in enumerate(team.members):
            if user == member:
                team.members.pop(i)
                break

    def remove_member_from_team(self, team_id, user):
        team = self.get_team_by_id(team_id)
        for i, member in enumerate(team.members):
            if user == member:
                team.members.pop(i)
                break

    def as_dict(self):
        return json.loads(self.to_json())

    def clean(self):
        # make sure that each team's name is unique
        used = set()
        for team in self.teams:
            if team.name in used:
                raise me.ValidationError()
            used.add(team.name)

        # make sure that all team members are also org members
        for team in self.teams:
            for i, member in enumerate(list(team.members)):
                if member not in self.members:
                    team.members.pop(i)

        # make sure that owners team is present
        try:
            owners = self.teams.get(name='Owners')
        except me.DoesNotExist:
            raise me.ValidationError("Owners team can't be removed.")

        # make sure that owners team is not empty
        if not owners.members:
            raise me.ValidationError("Owners team can't be empty.")

        # make sure owners policy allows all permissions
        if owners.policy.operator != 'ALLOW':
            raise me.ValidationError("Owners policy must be set to ALLOW.")

        # make sure owners policy doesn't contain specific rules
        if owners.policy.rules:
            raise me.ValidationError("Can't set policy rules for Owners team.")
