import os
from random import random
from hashlib import sha256

from behaving import environment as benv
from libcloud.compute.types import Provider
from pymongo import MongoClient

ADMIN_EMAIL = 'mockadmin@mist.io'
ADMIN_PASS = 'mockadminpass'
TEST_EMAIL = ''
TEST_PASS = 'test_pass'


def get_mongo_connection():
    try:
        user_config = {}
        execfile(os.getcwd() + '/settings.py',
                {'Provider': Provider},
                user_config)
    except:
        raise IOError
    
    mongo_uri = user_config['MONGO_URI']
    conn = MongoClient(mongo_uri)
    return conn


def create_admin_user():
    conn = get_mongo_connection()
    if not conn:
        print "Can't connect to mongodb"

    users = conn.mist.users
    users.remove({'email' : ADMIN_EMAIL})

    user = {'email'     : ADMIN_EMAIL,
            'password'  : sha256(ADMIN_PASS).hexdigest(),
            'status'    : 'confirmed',
            'backends'  : {},
            'keypairs'  : {},
            'role'      : 'Admin'
            }
    users.save(user, safe=True)


def remove_admin_user():
    conn = get_mongo_connection()
    if not conn:
        print "Can't connect to mongodb"

    users = conn.mist.users
    users.remove({'email' : ADMIN_EMAIL}, safe=True)


def remove_test_user():
    conn = get_mongo_connection()
    if not conn:
        print "Can't connect to mongodb"

    users = conn.mist.users
    users.remove({'email' : TEST_EMAIL}, safe=True)


def before_all(context):
    import behaving
    #context.sms_path = os.path.join(os.path.dirname(behaving.__file__), '../../var/sms/')
    context.mail_path = os.getcwd() +  '/var/mail/'
    benv.before_all(context)
    i = int(random()*10000000)
    TEST_EMAIL = "test%d@mist.io" % i 
    TEST_NAME = 'John Doe%s' % i 
    TEST_COMPANY = 'Doe%s Inc' %i 
    context.name = TEST_NAME
    context.company = TEST_COMPANY
    context.email = TEST_EMAIL
    context.password = sha256(TEST_PASS).hexdigest()
    create_admin_user()


def after_all(context):
    benv.after_all(context)
    remove_admin_user()
    remove_test_user()


def before_feature(context, feature):
    benv.before_feature(context, feature)


def after_feature(context, feature):
    benv.after_feature(context, feature)


def before_scenario(context, scenario):
    benv.before_scenario(context, scenario)


def after_scenario(context, scenario):
    benv.after_scenario(context, scenario)
