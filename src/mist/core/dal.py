"""Mist Core DAL

DAL can stand for 'Database Abstraction Layer', 'Data Access Layer' and
several more similar combinations.

The role of this DAL is to take control over all persistence related
operations like reading from and writing to some storage, locking for
conflict avoidance and caching for performance gain. The rest of the
application knows nothing about how the storage is implemented and is
only presented with a simple, object oriented API.

Mist.core.dal imports and extends mist.io.dal.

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
from contextlib import contextmanager

from pymongo import MongoClient
from memcache import Client as MemcacheClient

from mist.io.dal import BaseModel


MONGO_URI = 'localhost:27017'
MEMCACHED_HOST = ['127.0.0.1:11211']

log = logging.getLogger()


### Persistence handling ###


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
                logging.critical("Hey, I've been waiting for lock '%s' \
                              for %.1f secs! I'll brake the fucking \
                              lock!" % (self.key, self.break_after))
                break
        self.cache.set(self.key, value)
        self.value = value
        if times:
            logging.info("Slept for %.1f secs and then acquired \
                      lock '%s'." % (times * self.sleep, self.key))
        else:
            logging.debug("Acquired lock '%s'." % self.key)

    def release(self):
        if self.re_counter:
            self.re_counter -= 1
        else:
            logging.debug("Releasing lock '%s'." % self.key)
            self.cache.delete(self.key)
            self.value = ''

    def check(self):
        if self.value:
            if self.cache.get(self.key) == self.value:
                return True
        #~ logging.criti
        pass

    def isset(self):
        return bool(self.value)

    def __repr__(self):
        return "MemcacheLock(key='%s')" % self.key


class UserEngine(BaseModel):
    _mongo_uri = ''
    _memcache_host = ''
    _mongo_conn = None
    _memcache = None
    _rlock = None

    def __init__(self,
                 mongo_uri=MONGO_URI,
                 memcache_host=MEMCACHED_HOST,
                 _dict=None):
        """Set the storage resources and initiate the user.
        _dict should be a user dict, as returned by mongo
        """
        if _dict is None:
            _dict = {}
        self._reinit(_dict)
        self._mongo_uri = mongo_uri
        self._memcache_host = memcache_host
        self._memcache = MemcacheClient(memcache_host)

    def _reinit(self, _dict={}):
        """Reinitiate the user object."""
        log.warn("UserEngine._reinit(%s)", _dict.get('promo_code'))
        super(UserEngine, self).__init__(_dict)
        log.warn("UserEngine._reinit() -> _dict=%s", _dict.get('promo_code'))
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
        return str("%s:%s" % (email, 'user'))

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
        log.warn("get_from_email %s", user['promo_code'])
        self._reinit(user)

    def refresh(self, flush=False):
        """Refresh self data from mem0cache. If flush is True, then
        flush memcache entry and force a refresh from mongo.
        """
        user = self._user_dict_from_email(self.email, flush)
        log.warn("refresh %s", user['promo_code'])
        self._dict = user

    @contextmanager
    def lock_n_load(self):
        """Acquire write lock on user and refresh self data. Afterwards,
        user data can be edited and saved by calling user.save().

        It must be used with a 'with' statement as follows:
            with user.lock_n_load():
                # edit user
                user.save()
        Lock is automatically released after exiting the 'with' block.
        """

        try:
            cache = self._memcache
            self._rlock.acquire()
            logging.debug("Acquired lock")
            self.refresh()
            yield   # here execution returns to the with statement
        except Exception as e:
            # This block is executed if an exception is raised in the try
            # block above or inside the with statement that called this.
            # Returning False will reraise it.
            logging.error("lock_n_load got an exception: %s" % e)
            raise e
        finally:
            # This block is always executed in the end no matter what
            # to ensure we always release the lock.
            # lock sanity check
            if not self._rlock.check():
                logging.critical("Race condition   ! Aborting! Will \
                              not release lock since we don't have it!")
                raise Exception('Race condition')
            else:
                # release lock
                logging.debug("Releasing lock")
                self._rlock.release()

    def save(self):
        """Save user data to storage. Raises exception if not in a
        "with user.lock_n_load():" code block.
        """

        if not self._rlock.isset():
            raise Exception("Attempting to save without prior lock. \
                             You should be ashamed of yourself.")

        cache = self._memcache
        # lock sanity check
        if not self._rlock.check():
            logging.critical("Race condition! Aborting! Will not save!")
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
