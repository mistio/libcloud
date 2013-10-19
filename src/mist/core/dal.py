"""Mist Core DAL

DAL can stand for 'Database Abstraction Layer', 'Data Access Layer' and
several more similar combinations.

The role of this DAL is to take control over all persistence related 
operations like reading from and writing to some storage, locking for 
conflict avoidance and caching for performance gain. The rest of the 
application knows nothing about how the storage is implemented and is 
only presented with a simple, object oriented API.

Mist core uses mongo as its storage backend, while also using memcache
for caching. Since it is multithreaded, it also needs to implement some
locking mechanism. Mist io uses yaml files as its storage backend.

In every case we store data using a main dict consisting of nested 
dicts, lists, ints, strs etc. This module provides an object oriented
interface on those dicts.

Classes that inherit BaseModel are initiated using a dict. Dict keys are
on the fly transformed to object attributes, based on predefined fields.
A BaseModel subclass can have fields that are themselves BaseModel
derivatives or collections of BaseModel derivatives.
"""


import logging
from time import time, sleep

from pymongo import MongoClient
from memcache import Client as MemcacheClient



MONGO_URI = 'localhost:27017'
MEMCACHED_HOST = ['127.0.0.1:11211']

log = logging.getLogger()


class Field(object):
    """Dummy class. All field elements must inherit it so that they
    can be distinguished from other instance attributes.
    """


class StrField(str, Field):
    """Sets a string field, inherits from str. Default: ''"""


class IntField(int, Field):
    """Sets an int field, inherits from int. Default: 0"""


class FloatField(float, Field):
    """Sets a floating point number field, inherits from float.
    Default: 0.0
    """


class BoolField(Field):
    """Sets a boolean field. Default: False"""

    # We cannot inherit bool, so we mimic one
    def __init__(self, value=False):
        self.value = bool(value)

    def __nonzero__(self):
        """Evaluate as bool"""
        return self.value

    def __repr__(self):
        """Print as bool"""
        return str(self.value)


class ListField(list, Field):
    """Sets a list field. Default: []"""


class DictField(dict, Field):
    """Sets a dict field. Default: {}"""


class ModelField(Field):
    """Sets a dict field that will be parsed by a BaseModel subclass."""

    _value = None
    def __init__(self, value):
        if not isinstance(value, BaseModel):
            raise TypeError("%s (type=%s) is not subclass of BaseModel"
                             % (value, type(value)))
        self._value = value


class _SeqModelField(Field):
    _seq_type = None  # must be a class that inherits from BaseClass
    
    def __init__(self, *args, **kwargs):
        """Keyword argument 'model' must be either a class that inherits from BaseClass,
        or None. If it is a BareClass subclass, then seq values are
        casted by model. Any other arguments are passed to the dict
        constructor.
        """
        if 'model' in kwargs:
            model = kwargs['model']
            if isinstance(model, type):
                if is issubclass(model, BaseClass):
                    self._model = model
                    del kwargs['model']
                    self._seq_type.__init__(self, *args, **kwargs)
        else:
            raise TypeError("%s is not subclass of BaseClass" % model)

    def __getitem__(self, key):
        value = self._seq_type.__getitem__(self, key)
        return self._model(value)


class ListModelField(_FieldSeqModel, list):
    _seq_type = list


class DictModelField(_FieldSeqModel, dict):
    _seq_type = dict


class BaseModel(object):
    """Base model class"""

    def __init__(self, _dict={}):
        """Initiate user by given dict."""
        self._dict = _dict
        self._fields = []
        for name in dir(self):
            attr = object.__getattribute__(self, name)
            t = type(attr)
            if issubclass(t, Field):
                self._fields.append(name)
                if t in [FieldList, FieldDict]:
                    new = t(attr._model, attr)
                else:
                    new = t(attr)
                object.__setattr__(self, name, new)

    def __getattribute__(self, name):
        """Overide attributes to handle dict keys as instance \
        attributes.
        """

        attr = object.__getattribute__(self, name)
        if issubclass(type(attr), Field):
            dict_value = self._dict.setdefault(name, attr)
            if type(attr) in [FieldList, FieldDict]:
                return type(attr)(attr._model, dict_value)
            return dict_value
        return attr

    def __setattr__(self, name, value):
        """Overide attributes to handle dict keys as instance attributes."""
        try:
            attr = self.__getattribute__(name)
            if issubclass(type(attr), Field):
                self._dict[name] = value
                return
        except AttributeError:
            pass
        object.__setattr__(self, name, value)

    def __str__(self):
        """Overide string conversion to print nicely."""
        s = ""
        for name in self._fields:
            s += "%s: %s\n" % (name, self.__getattribute__(name))
        return s

    def __nonzero__(self):
        return bool(self._dict)


class MemcacheLock(object):
    """This class implements a basic locking mechanism in memcache.
    The lock is initialized given a memcache host and a key where the
    lock info will be stored. When acquired, any MemcacheLock instance 
    with the same key won't be able to acquire the lock. Once however 
    a certain MemcacheLock instance has acquired a lock, its acquire()
    method can be called again. You have to release as many times as 
    you lock. This doesn't implement the reentrant property the way 
    usual Rlocks do. For example, it doesn't enforce that the releases 
    are in exact reverse order of acquires. That however is enforced by 
    the use of the with statement higher up in other classes using this
    one.
    """

    sleep = 0.05  # seconds to sleep while waiting for lock
    break_after = 10  # seconds to wait before breaking lock

    def __init__(self, memcache_client, key):
        self.key = key
        self.cache = memcache_client
        self.value = ''
        self.re_counter = 0

    def acquire(self):
        value = "%x" % time()

        # lock already acquired
        if self.value:
            if not self.check():
                pass
            self.recounter += 1
            return

        # lock not already acquired by us
        times = 0
        while self.cache.get(self.key):
            sleep(self.sleep)
            times += 1
            if times * self.sleep >= self.break_after:
                log.critical("Hey, I've been waiting for lock '%s' \
                              for %.1f secs! I'll brake the fucking \
                              lock!" % self.key, self.break_after)
                break
        self.cache.set(self.key, value)
        self.value = value
        if times:
            log.info("Slept for %.1f secs and then acquired \
                      lock '%s'." % (times * self.sleep, self.key))
        else:
            log.debug("Acquired lock '%s'." % self.key)

    def release(self):
        if self.re_counter:
            self.re_counter -= 1
        else:
            log.debug("Releasing lock '%s'." % self.key)
            cache.delete(self.key)
            self.value = ''

    def check(self):
        if self.value:
            if self.cache.get(self.key) == self.value:
                return True
        log.criti
        pass

    def set(self):
        return bool(self.value)

    def __repr__(self):
        return "MemcacheLock(key='%s')" % self.key


class UserEngine(BaseClass):
    _mongo_uri = ''
    _memcache_host = ''
    _mongo_conn = None
    _memcache = None
    _rlock = None

    def __init__(self, mongo_uri, memcache_host, _dict={}):
        """Set the storage resources and initiate the user.
        _dict should be a user dict, as returned by mongo
        """
        self._mongo_uri = mongo_uri
        self._memcache_host = memcache_host
        self._memcache = MemcacheClient(memcache_host)
        self._reinit(_dict)

    def _reinit(self, _dict={}):
        """Reinitiate the user object."""
        super(UserEngine, self).__init__(_dict)
        lock_key = str("%s:%s" % (self.email, 'lock'))
        self._rlock = MemcacheLock(self._memcache, lock_key)

    def _get_mongo_conn(self):
        """Don't actually set up db connection unless it is needed."""
        if not self._mongo_conn:
            self._mongo_conn = MongoClient(self._mongo_uri)
        return self._mongo_conn

    def _get_cache_key(self, email=''):
        """Returns memcache's key for this instance's user, or the one
        specified by email."""
        email = email or self.email
        return str("%s:%s" % (self.email, 'user'))

    def get_from_field(self, key, value):
        """Get user by a key:value pair.
        Get data by user email from memcache. If flush is True, then
        flush memcache entry and force fetching from mongo.
        """

        db = self._get_mongo_conn()['mist']
        user = db.users.find_one({key: value}) or {}
        if user:
            email = user.get('email')
            if email:
                cache = self._memcache
                user_key = self._get_cache_key(email)
                cache.set(user_key, user)
        self._reinit(user)

    def _user_dict_from_email(self, email, flush=False):
        """Get user dict by user email from memcache. If flush is True,
        then flush memcache entry and force fetching from mongo.
        """

        cache = self._memcache
        user_key = self._get_cache_key(email)
        user = cache.get(user_key) or {}
        if not user or flush:
            db = self._get_mongo_conn()['mist']
            user = db.users.find_one({'email': email}) or {}
            if user:
                cache.set(user_key, user)
        return user

    def get_from_email(self, email):
        """Find a user by email and load on self."""
        user = self._user_dict_from_email(email)
        self._reinit(user)

    def refresh(self, flush=False):
        """Refresh self data from memcache. If flush is True, then
        flush memcache entry and force a refresh from mongo.
        """
        user = self._user_dict_from_email(self.email, flush)
        self._dict = user

    def lock_n_load(self):
        """Acquire write lock on user and refresh self data. Afterwards,
        user data can be edited and saved by calling user.save().

        It must be used with a 'with' statement as follows:
            with user.lock_n_load():
                # edit user
                user.save()
        Lock is automatically released after exiting the 'with' block.
        """

        cache = self._memcache
        try:
            self._rlock.acquire()
            log.debug("Acquired lock")
            self.refresh()
            yield   # here execution returns to the with statement
        except Exception as e:
            # This block is executed if an exception is raised in the try
            # block above or inside the with statement that called this.
            # Returning False will reraise it.
            log.error("lock_n_load got an exception: %s" % e)
            raise e
        finally:
            # This block is always executed in the end no matter what
            # to ensure we always release the lock.
            # lock sanity check
            if not self._lock.check():
                log.critical("Race condition   ! Aborting! Will \
                              not release lock since we don't have it!")
                raise Exception('Race condition')
            else:
                # release lock
                log.debug("Releasing lock")
                self._lock.release()

    def save(self):
        """Save user data to storage. Raises exception if not in a
        "with user.lock_n_load():" code block.
        """

        if not (self._lock_key and self._lock_value):
            raise Exception("Attempting to save without prior lock. \
                             You should be ashamed of yourself.")

        cache = self._memcache
        # lock sanity check
        if not self._lock.check():
            log.critical("Race condition! Aborting! Will not save!")
            raise Exception('Race condition detected!')

        # All went fine. Save to cache and database.
        db = self._get_mongo_conn()['mist']
        db.users.save(self._dict, safe=True)
        user_key = self._get_cache_key()
        cache.set(user_key, self._dict)

    def delete(self):
        """Delete user from storage."""
        cache = self._memcache
        with self.lock_n_load():
            user_key = self._get_cache_key()
            cache.delete(user_key)
            db = self._get_mongo_conn()['mist']
            db.users.remove(self._dict)
