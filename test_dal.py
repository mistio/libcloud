import logging

from mist.core.model import *

loggers = ['mist.io.dal', 'mist.io.model', 'mist.io.methods',
           'mist.core.dal', 'mist.core.model', 'mist.core.methods']
for name in loggers:
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)


user = User()

user.get_from_email('dimrozakis@gmail.com')

