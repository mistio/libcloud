import logging

from mist.core.model import *

MONGO_URI = 'localhost:27017'
MEMCACHED_HOST = ['127.0.0.1:11211']


loggers = ['mist.io.dal', 'mist.io.model', 'mist.io.methods',
           'mist.core.dal', 'mist.core.model', 'mist.core.methods']
for name in loggers:
    logger = logging.getLogger(name)
    logger.setLevel(logging.WARNING)


print "mongo: %s" % MONGO_URI
print "memcache: %s" % MEMCACHED_HOST
print

user = User(MONGO_URI, MEMCACHED_HOST)
user.get_from_email('dimrozakis@gmail.com')

