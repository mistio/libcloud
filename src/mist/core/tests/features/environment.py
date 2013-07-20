import os
from random import random
from hashlib import sha256

from behaving import environment as benv
from libcloud.compute.types import Provider
from pymongo import MongoClient

ADMIN_EMAIL = 'mockadmin@mist.io'
ADMIN_PASS = 'mockadminpass'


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
    

def before_all(context):
    import behaving
    #context.sms_path = os.path.join(os.path.dirname(behaving.__file__), '../../var/sms/')
    context.mail_path = os.getcwd() +  '/var/mail/'
    benv.before_all(context)
    context.email = "test%d@mist.io" % int(random()*100000)
    context.password = sha256('%s' % int(random()*100000)).hexdigest()
    create_admin_user()


def after_all(context):
    benv.after_all(context)
    remove_admin_user()


def before_feature(context, feature):
    benv.before_feature(context, feature)


def after_feature(context, feature):
    benv.after_feature(context, feature)


def before_scenario(context, scenario):
    benv.before_scenario(context, scenario)


def after_scenario(context, scenario):
    benv.after_scenario(context, scenario)
