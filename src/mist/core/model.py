"""Mist Core Model

Here we define the schema of our data structure in an object oriented
way. Mist.core.model imports and extends mist.io.model.

Simple, low level, helper functions can also be added to the
following classes. (eg user.get_num_mon_machines(), user.keys.unused()).
It is recommended that only pure functions (no side-effects) are used
as class methods.
"""

from time import time
import datetime
from datetime import date, datetime, timedelta
from bson.objectid import ObjectId

from pymongo import MongoClient
from memcache import Client as MemcacheClient
from passlib.context import CryptContext

from mist.io.dal import StrField, HtmlSafeStrField
from mist.io.dal import IntField, FloatField, BoolField
from mist.io.dal import ListField, DictField
from mist.io.dal import OODict, FieldsList, make_field
from mist.core.dal import FieldsDict  # escapes mongo dots
from mist.core.dal import OODictMongo, OODictMongoMemcacheLock
from mist.core.exceptions import RuleNotFoundError, UserNotFoundError
from mist.io.exceptions import MachineNotFoundError
from mist.io.exceptions import NotFoundError
from mist.io.model import Keypair
from social.strategies.utils import get_current_strategy
from social.backends.utils import get_backend


import mist.io.model
import mist.core.helpers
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
# User's passwords will be updated upon first succesful login.
# hex_sha256 corresponds to the old (unsalted) way of storing passwords which
# we deprecate for security reasons. The new scheme is PBKDF2 using SHA-512 as
# as hash function with a minimum of 20000 rounds.
pwd_context = CryptContext(
    schemes=["pbkdf2_sha512", "hex_sha256"],
    default="pbkdf2_sha512",
    deprecated=["hex_sha256"],
    pbkdf2_sha512__min_rounds=20000
)


class Rule(OODict):
    rule_action = StrField()
    metric = StrField()  # metric_id for builtin or custom metric
    value = StrField()
    machine = StrField()  # should be machine_id
    backend = StrField()  # sould be backend_id
    ## machine_password = StrField()
    operator = StrField()
    command = StrField()
    action = StrField()
    aggregate = StrField('all')  # must be in ('all', 'avg', 'any')
    reminder_offset = IntField()  # seconds to wait
                                  # before sending notifications


class Rules(FieldsDict):
    _item_type = make_field(Rule)
    _key_error = RuleNotFoundError


class Plan(OODict):
    title = StrField()
    isTrial = BoolField()
    machine_limit = IntField()
    started = FloatField()
    expiration = FloatField()
    promo_code = StrField()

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

    def __str__(self):
        return "\n".join([
            "title: %s (trial=%s, promo=%s)" % (self.title, self.isTrial, self.promo_code),
            "machine_limit: %s" % self.machine_limit,
            "started: %s" % mist.core.helpers.ts_to_str(self.started),
            "expires: %s" % mist.core.helpers.ts_to_str(self.expiration),
        ])


class Plans(FieldsList):
    _item_type = make_field(Plan)

    def get_curr_plan(self):
        if len(self):
            return self[-1]
        else:
            return None


class Feedback(OODict):
    company_name = HtmlSafeStrField()
    country = HtmlSafeStrField()
    number_of_people = HtmlSafeStrField()
    number_of_servers = HtmlSafeStrField()

    submitted = BoolField()
    alternatives = HtmlSafeStrField()
    discover = HtmlSafeStrField()
    follow_up = HtmlSafeStrField()  # why not bool?
    hosted = ListField()
    improve = HtmlSafeStrField()
    satisfied = HtmlSafeStrField()


class MonitorServer(OODict):
    """A monitor server's details in a machine in a backend."""

    status = StrField()
    uri = StrField()
    users = IntField()


class Metric(OODict):
    """A custom metric"""

    name = StrField()
    unit = StrField()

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
        elif self.unit in ('%', ):
            fval = "%.1f%%" % float(value)
        else:
            fval = "%s %s" % (value, self.unit)
        return fval


class Metrics(FieldsDict):
    _item_type = make_field(Metric)


class InstallationStatus(OODict):
    # automatic: refers to automatic installations from mist.core
    # manual: refers to manual deployments and everything from
    #         standalone mist.io

    # automatic:
    # - preparing: Set on first API call before everything else
    # - pending: Enabled on mist.monitor, submitted celery task
    # - installing: Celery task running
    # - failed: Ansible job failed (also set finished_at)
    # - succeeded: Ansible job succeeded (also set finished_at)
    # manual:
    # - preparing: Same as for automatic
    # - installing: Enabled on mist.monitor, returned command for manual install
    # - succeeded: Set when activated_at is set (see below)
    state = StrField()

    manual = BoolField()  # True only for mist.core automatic installations

    activated_at = IntField()  # Data for period after started_at recieved

    started_at = IntField()  # timestamp: First enable_monitoring API call

    # following apply only for automatic:
    finished_at = IntField()  # Ansible job completed (also set state)
    stdout = StrField()  # Ansible job captured stdout/stderr mux streams
    error_msg = StrField()


class Machine(mist.io.model.Machine):
    """A monitored machine in the machines list of some backend"""

    hasMonitoring = BoolField()
    monitor_server = make_field(MonitorServer)()
    collectd_password = StrField()
    metrics = ListField()  # list of metric_id's
    installation_status = make_field(InstallationStatus)()


class Machines(FieldsDict):
    """Collection of monitored machines of a certain backend."""

    _item_type = make_field(Machine)
    _key_error = MachineNotFoundError


class Backend(mist.io.model.Backend):
    """A cloud vm provider backend"""
    machines = make_field(Machines)()


class Backends(mist.io.model.Backends):

    _item_type = make_field(Backend)


class User(mist.io.model.User):
    """The basic model class is User. It contains all the methods
    necessary to find and save users in memcache and in mongo.
    It transforms the user dict into an object with consistent
    attributes instead of inconsistent dict with missing keys.
    """

    activation_date = FloatField()
    activation_key = StrField()
    backends = make_field(Backends)()
    customerId = StrField()
    email = HtmlSafeStrField()
    feedback = make_field(Feedback)()
    first_name = HtmlSafeStrField()
    invitation_accepted = FloatField()
    invitation_date = FloatField()
    last_login = FloatField()
    last_name = HtmlSafeStrField()
    password = StrField()
    password_set_token = StrField()
    password_set_token_created = FloatField()
    password_set_user_agent = StrField()
    plans = make_field(Plans)()
    registration_date = FloatField()
    role = StrField()
    rules = make_field(Rules)()
    rule_counter = IntField()
    status = StrField()
    total_machine_count = IntField()
    card = StrField()
    selected_plan = StrField()
    promo_codes = ListField()
    metrics = make_field(Metrics)()
    enterprise_plan = DictField()
    script_ids = ListField()

    password_reset_token_ip_addr = StrField()
    password_reset_token = StrField()
    password_reset_token_created = FloatField()

    mist_api_token = StrField()
    user_agent = StrField()

    username = StrField()

    def get_from_field(self, key, value, flush=False):
        super(User, self).get_from_field(key, value, flush)
        if not self:
            raise UserNotFoundError("%r:%r" % (key, value))

    def get_from_email(self, email):
        self.get_from_field('email', email)

    def count_mon_machines(self):
        count = 0
        for backend_id in self.backends:
            backend = self.backends[backend_id]
            for machine_id in backend.machines:
                if backend.machines[machine_id].hasMonitoring:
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
        """Return True if password matches, False otherwise.

        This will also update the password if it's using a deprecated scheme.

        """
        if not self.password:
            log.error("empty password in the db, this should never happen")
            return False
        elif not password:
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
        for backend_id, backend in self.backends.items():
            for machine_id, machine in backend.machines.items():
                if machine.uuid == uuid:
                    return backend_id, machine_id
        raise MachineNotFoundError("uuid:%s" % uuid)

    def get_script(self, script_id):
        if script_id in self.script_ids:
            script = Script(mongo_client=self._mongo_client)
            script.get_from_field('script_id', script_id)
            if script:
                return script
        raise NotFoundError("Script: '%s'" % name)

    def get_scripts(self, deleted=False):
        scripts = []
        for script_id in self.script_ids:
            try:
                script = self.get_script(script_id)
                if deleted or not script.deleted:
                    scripts.append(script)
            except NotFoundError:
                pass
        return scripts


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

##############


class User2UUID(OODictMongo):

    email = StrField()
    machine_list = ListField()

    def get_from_email(self, email):
        self.get_from_field('email', email)
        ## self.email = email

    def get_from_uuid(self, uuid):
        entry = self._get_mongo_coll().find_one({'machine_list': {'$in': [uuid]}}) or {}
        self._reinit(entry)


    def __init__(self, _dict=None, mongo_client=None):
        return super(User2UUID, self).__init__(
            mongo_uri=config.MONGO_URI,
            mongo_db='mist',
            mongo_coll='user2uuid',
            mongo_id='email',
            mongo_client=mongo_client,
            _dict=_dict
        )


class Promo(OODictMongo):

    code = StrField()
    url_token = StrField()
    plans = ListField()
    users = ListField()
    max_users = IntField()
    discount = IntField()
    duration = IntField()
    expiration = FloatField()
    stripe_coupon_id = StrField()
    send_to_purchase = BoolField()

    def get_from_code(self, code):
        self.get_from_field('code', code)

    def get_from_token(self, token):
        self.get_from_field('url_token', token)

    def describe(self):
        """Automatically creates a human readable description for promo."""
        discount = self.discount
        days = self.duration
        duration = "%d days" % days
        if days >= 30:
            months = round(float(days)/30)
            duration = "%d month" % months
            if months > 1:
                duration += 's'
            if not months % 12:
                years = months/12
                duration = "%d year" % years
                if years > 1:
                    duration += 's'
        return "%d%% off for %s" % (discount, duration)

    def api_view(self):
        return {
            'plans': self.plans,
            'title': self.code,
            'users': self.users,
            'maxUsers': self.max_users,
            'discount': self.discount,
            'duration': self.duration,
            'expiration': date.fromtimestamp(self.expiration).isoformat(),
            'urlToken' : self.url_token,
            'description': self.describe(),
            'stripeCouponId': self.stripe_coupon_id,
            'sendToPurchase': self.send_to_purchase
        }

    def __init__(self, _dict=None, mongo_client=None):
        return super(Promo, self).__init__(
            mongo_uri=config.MONGO_URI,
            mongo_db='mist',
            mongo_coll='promo_codes',
            mongo_id='code',
            mongo_client=mongo_client,
            _dict=_dict
        )


def get_all_promos():
    conn = MongoClient(config.MONGO_URI)
    db = conn['mist']
    ret = []
    promos_cursor = db.promo_codes.find()
    promos = (Promo(promo) for promo in promos_cursor)
    return promos


class Script(OODictMongo):
    script_id = StrField()

    name = StrField()
    description = StrField()

    user = StrField()

    # exec_type must be in ('executable', 'ansible', 'collectd_python_plugin')
    exec_type = StrField()
    location_type = StrField()  # must be in ('url', 'github', 'inline')
    script = StrField()  # (url, repo, source code, depending on location_type)
    entrypoint = StrField()  # used for url (if archive) and repos

    # extra params, currently used only for collectd_python_plugin
    extra = DictField()

    deleted = BoolField()

    def __init__(self, _dict=None, mongo_client=None):
        return super(Script, self).__init__(
            mongo_uri=config.MONGO_URI,
            mongo_db='mist',
            mongo_coll='scripts',
            mongo_id='script_id',
            mongo_client=mongo_client,
            _dict=_dict
        )

    def get_jobs(self):
        db = self._mongo_client['mist']
        cursor = db.ansible_jobs.find({'script_id': self.script_id})
        # FIXME


class ShellCapture(OODictMongo):
    email = StrField()
    capture_id = StrField()
    backend_id = StrField()
    machine_id = StrField()
    key_id = StrField()
    host = StrField()
    ssh_user = StrField()
    started_at = FloatField()
    finished_at = FloatField()
    columns = IntField()
    rows = IntField()

    # capture is a list of 3-tuples
    # first field is relative timestamp, second is event
    # if event == 'data': 3rd field is data sent to termjs
    # elif event_type == 'resize': 3rd field is (columns, rows)
    capture = ListField()

    def __init__(self, _dict=None, mongo_client=None):
        return super(ShellCapture, self).__init__(
            mongo_uri=config.MONGO_URI,
            mongo_db='mist',
            mongo_coll='shell_captures',
            mongo_id='capture_id',
            mongo_client=mongo_client,
            _dict=_dict
        )


def get_shell_capture(capture_id):
    cap = ShellCapture()
    cap.get_from_field('capture_id', capture_id)
    if not cap:
        raise NotFoundError("ShellCapture: '%s'" % capture_id)
    return cap


class SocialAuthUser(OODictMongoMemcacheLock):
    """
    This class is used instead of the UserMixin so that there is better control
    of what is changed and what not. Eventually all the changes are pushed to Memcached
    """

    mongodb_user_id = StrField()
    access_token = StrField()
    provider = StrField()
    # provider_str = StrField()
    uid = StrField()
    # uid_str = StrField()
    is_uid_unicode = BoolField()
    is_provider_unicode = BoolField()
    extra_data = DictField()

    def __init__(self, _dict=None, mongo_client=None, memcache_client=None):
        return super(SocialAuthUser, self).__init__(
            memcache_host=config.MEMCACHED_HOST,
            mongo_uri=config.MONGO_URI,
            mongo_db='mist',
            mongo_coll='social_auth_users',
            mongo_id='_id',
            mongo_client=mongo_client,
            memcache_client=memcache_client,
            _dict=_dict
        )

    @property
    def user(self):
        log.info("Requested access token for user with id %s" % self.social_auth_user_dict['mongodb_id'])
        if self.mongodb_user_id is None:
            return None
        try:
            user = mist.core.helpers.user_from_field('_id', ObjectId(self.mongodb_user_id))
            return user
        except UserNotFoundError:
            return None

    @user.setter
    def user(self, user):
        if user is None or not isinstance(user, User):
            self.mongodb_user_id = None
        else:
            self.mongodb_user_id = str(user._dict['_id'])

    # @property
    # def provider(self):
    #     provider = self.provider_str
    #     if self.is_provider_unicode:
    #         provider = provider.encode('unicode', 'ignore')
    #     return provider
    #
    # @provider.setter
    # def provider(self, value):
    #     if value is None:
    #         raise ValueError('Provider must not be None in SocialAuthUser')
    #     if isinstance(value, unicode):
    #         self.is_provider_unicode = True
    #         self.provider_str = value.encode('ascii', 'ignore')
    #     else:
    #         self.provider_str = value
    #
    # @property
    # def uid(self):
    #     uid = self.uid_str
    #     if self.is_uid_unicode:
    #         uid = uid.encode('unicode', 'ignore')
    #     return uid
    #
    # @uid.setter
    # def uid(self, value):
    #     if value is None:
    #         raise ValueError('Provider must not be None in SocialAuthUser')
    #     if isinstance(value, unicode):
    #         self.is_uid_unicode = True
    #         self.uid_str = value.encode('ascii', 'ignore')
    #     else:
    #         self.uid_str = value

    def get_backend(self, strategy=None):
        strategy = strategy or get_current_strategy()
        if strategy:
            return get_backend(strategy.get_backends(), self.provider)

    def refresh_token(self, strategy, *args, **kwargs):
        token = self.extra_data['refresh_token'] or self.extra_data['access_token']
        backend = self.get_backend(strategy)
        if token and backend and hasattr(backend, 'refresh_token'):
            backend = backend(strategy=strategy)
            response = backend.refresh_token(token, *args, **kwargs)
            access_token = response.get('access_token')
            refresh_token = response.get('refresh_token')

            if access_token or refresh_token:
                if access_token:
                    self.extra_data['access_token'] = access_token
                if refresh_token:
                    self.extra_data['refresh_token'] = refresh_token

    def expiration_datetime(self):
        """Return provider session live seconds. Returns a timedelta ready to
        use with session.set_expiry().

        If provider returns a timestamp instead of session seconds to live, the
        timedelta is inferred from current time (using UTC timezone). None is
        returned if there's no value stored or it's invalid.
        """
        if self.extra_data and 'expires' in self.extra_data:
            try:
                expires = int(self.extra_data.get('expires'))
            except (ValueError, TypeError):
                return None

            now = datetime.utcnow()

            # Detect if expires is a timestamp
            if expires > time.mktime(now.timetuple()):
                # expires is a datetime
                return datetime.fromtimestamp(expires) - now
            else:
                # expires is a timedelta
                return timedelta(seconds=expires)

    def set_extra_data(self, extra_data=None):
        if self.extra_data is None:
            self.extra_data = extra_data
        else:
            self.extra_data.update(extra_data)
        return True

    def get_from_multiple_fields(self, **kwargs):
        """Get SocialAuthUser using multiple keys if you have to"""
        item = self._get_mongo_coll().find_one(kwargs) or {}
        self._reinit(item)
        if not self:
            raise NotFoundError("%s" % str(kwargs))

    @staticmethod
    def get_all_social_auth_instances_for_user(user_id):
        conn = MongoClient(config.MONGO_URI)
        db = conn['mist']
        ret = []
        if user_id is not None:
            social_auth_users_cursor = db.social_auth_users.find({'mongodb_user_id': ObjectId(user_id)})
            ret = [SocialAuthUser(_dict=sau) for sau in social_auth_users_cursor]
        return ret
