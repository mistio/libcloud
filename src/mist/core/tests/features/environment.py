import os
from random import random
from hashlib import sha256

from behaving import environment as benv
from behaving.personas.steps import *
from behaving.web.steps import *
from libcloud.compute.types import Provider
from pymongo import MongoClient

from shutil import copyfile
import pickle

from mist.core import config

ADMIN_EMAIL = 'mockadmin@mist.io'
ADMIN_PASS = 'mockadminpass'
TEST_EMAIL = ''
TEST_PASS = 'test_pass'
scenarios = ["login", "backends", "keys", "machines", "images"]

def get_mongo_connection():
    return MongoClient(config.MONGO_URI)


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


def create_feature_user(feature):
    conn = get_mongo_connection()
    if not conn:
        print "Can't connect to mongodb"

    users = conn.mist.users
    users.remove({'email' : feature+ADMIN_EMAIL})

    user = {'email'     : feature+ADMIN_EMAIL,
            'password'  : sha256(feature+ADMIN_PASS).hexdigest(),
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


def remove_feature_user(feature):
    conn = get_mongo_connection()
    if not conn:
        print "Can't connect to mongodb"

    users = conn.mist.users
    users.remove({'email' : feature+ADMIN_EMAIL}, safe=True)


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

    for feature in scenarios:
        create_feature_user(feature)


def after_all(context):
    benv.after_all(context)
    remove_admin_user()
    remove_test_user()

    for feature in scenarios:
        remove_feature_user(feature)


def before_feature(context, feature):
    benv.before_feature(context, feature)
    create_admin_user()

    pickle_file = "src/mist.io/src/mist/io/tests/features/persona.pickle"
    PERSONAS = pickle.load(open(pickle_file, "rb"))

    context.personas = PERSONAS


def after_feature(context, feature):
    benv.after_feature(context, feature)
    remove_admin_user()


def before_scenario(context, scenario):
    benv.before_scenario(context, scenario)

    pickle_file = "src/mist.io/src/mist/io/tests/features/persona.pickle"
    PERSONAS = pickle.load(open(pickle_file, "rb"))

    context.personas = PERSONAS

def after_scenario(context, scenario):
    benv.after_scenario(context, scenario)
