import sys
import time
import json
import names
import string
import random
import logging
import argparse

from mist.core.model import User
from mist.core.helpers import user_from_email


log = logging.getLogger(__name__)


def add_user(email, password, first_name, last_name):
    log.info("Adding user %s" % email)
    try:
        user = user_from_email(email)
        clean_user(email)
    except:
        user = User()
        user.email = email
        user.registration_time = time.time()
        user.activation_time = time.time()
        user.create()
    user.first_name = first_name
    user.last_name = last_name
    user.last_login = time.time()
    user.status = 'confirmed'
    user.set_password(password)


def clean_user(email):
    log.info("Cleaning user %s" % email)
    user = user_from_email(email)
    for key in user.clouds.keys():
        del user.clouds[key]
    with user.lock_n_load():
        user.save()


def delete_user(email):
    log.info("Deleting user %s" % email)
    user = user_from_email(email)
    user.delete()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()

    parser.add_argument('--create-users', default=0, type=int,
                        help='Specify how many users you want to be created')
    parser.add_argument('--print-new-users', default=False, action='store_true',
                        help='Print new users to stdout')
    parser.add_argument('--clean-users', default=False, action='store_true',
                        help='Remove all clouds from the users')
    parser.add_argument('--delete-users', default=False, action='store_true',
                        help='Delete users. If both you provide both delete '
                             'and create users first the json file will be '
                             'read and the old users deleted and then the new '
                             'users will be created')
    parser.add_argument('--user-emails', nargs='+',
                        help='Emails of users to be created. If this argument'
                             'is provided then create users will be ignored')
    parser.add_argument('--path-to-json', default='users.json',
                        help='Specify which file will be used for user actions')
    params = parser.parse_known_args(args=sys.argv[1:])

    print params
    import ipdb
    ipdb.set_trace()

    if params.create_users and params.clean_users:
        print "Duuude you really need to make a choice. Create or clean users?"
        sys.exit(-1)

    if params.create_users and params.delete_users:
        print "Duuude you really need to make a choice. Create or delete users?"
        sys.exit(-1)

    if params.clean_users and params.delete_users:
        print "Duuude you really need to make a choice. Delete or clean users?"
        sys.exit(-1)

    if params.delete_users:
        fp = open(params.path_to_json, 'r')
        user_json = json.load(fp)
        for user in user_json:
            print "Deleting user %s" % user
            delete_user(user)
        fp.close()
        fp.open(params.path_to_json, 'w')
        json.dump({}, fp)
        fp.close()
        print "Users deleted!"

    if params.create_users:
        fp = open(params.path_to_json, 'w')
        user_json = {}
        for i in range(int(params.create_users)):
            first_name = names.get_first_name()
            last_name = names.get_last_name()
            email = '%s_%s@mist.io' % (first_name, last_name)
            password = ''.join(random.choice(string.ascii_lowercase + string.digits) for _ in range(8))
            add_user(email, password, first_name, last_name)
            user_json['email'] = dict()
            user_json['email']['first_name'] = first_name
            user_json['email']['last_name'] = last_name
            user_json['email']['password'] = password
        if params.print_new_users:
            print str(user_json)
        json.dump(user_json, user_json)
        print "Users created!"

    if params.clean_users:
        fp = open(params.path_to_json, 'r')
        user_json = json.load(fp)
        for user in user_json:
            clean_user(user)
        fp.close()
        print "Users clean!"
