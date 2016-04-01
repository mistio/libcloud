import sys
import json
import names
import string
import random
import logging
import argparse
from datetime import date
from time import time, sleep
import mongoengine as me

from mist.core.model import User
from mist.core.helpers import user_from_email
from mist.core import config
from mist.core.user.models import Owner, Organization
from mist.core.keypair.models import Keypair
from mist.core.cloud.models import Machine, Cloud
from mist.core.tag.models import Tag
from mist.core.script.models import Script
from mist.core.rule.models import Rule


log = logging.getLogger(__name__)


def add_user(email, password, first_name, last_name):
    log.info("Adding user %s" % email)
    try:
        user = user_from_email(email)
        clean_user(email)
    except:
        user = User()
        user.email = email
        user.registration_time = time()
        user.activation_time = time()
        user.create()
    user.first_name = first_name
    user.last_name = last_name
    user.last_login = time()
    user.status = 'confirmed'
    user.set_password(password)


# create owner
def add_owner(email, password, first_name, last_name):
    log.info("Adding owner %s" % email)
    try:
        user = User.objects.get(email=email)
        clean_owner(email)
    except:
        user = User()
        user.email = email
        user.registration_date = date.today()
        user.activation_date = date.today()
        user.save()
    user.first_name = first_name
    user.last_name = last_name
    user.last_login = time()
    user.status = 'confirmed'
    user.set_password(password)


# create/set an org with name
def add_org(owner, name):
    if not isinstance(owner, Owner):
        if isinstance(owner, basestring):
            if '@' in owner:
                owner = User.objects.get(email=owner)
            else:
                owner = Owner.objects.get(id=owner)
    log.info("Adding organization to owner with id %s" % owner.id)

    org = Organization()
    org.add_member_to_team('Owners', owner)
    org.name = name
    org.save()


def clean_user(email):
    log.info("Cleaning user %s" % email)
    user = user_from_email(email)
    with user.lock_n_load():
        for key in user.clouds.keys():
            del user.clouds[key]
        for key in user.keypairs.keys():
            del user.keypairs[key]
        for key in user.rules.keys():
            del user.rules[key]
        for key in user.rules.keys():
            del user.rules[key]
        user.rule_counter = 0
        user.save()


def clean_owner(owner):
    if not isinstance(owner, Owner):
        if isinstance(owner, basestring):
            if '@' in owner:
                owner = User.objects.get(email=owner)
            else:
                owner = Owner.objects.get(id=owner)
    log.info("Cleaning owner with id %s" % owner.id)

    clouds = Cloud.objects(owner=owner)
    for cloud in clouds:
        machines = Machine.objects(cloud=cloud)
        for machine in machines:
            machine.delete()
    clouds.delete()
    keypairs = Keypair.objects(owner=owner)
    keypairs.delete()
    scripts = Script.objects(owner=owner)
    scripts.delete()
    rules = Rule.objects(owner=owner)
    rules.delete()
    tags = Tag.objects(owner=owner)
    tags.delete()


def clean_db():
    log.info("Cleaning db")
    Cloud.drop_collection()
    Owner.drop_collection()
    Machine.drop_collection()
    Keypair.drop_collection()
    Tag.drop_collection()
    Script.drop_collection()


def delete_user(email):
    log.info("Deleting user %s" % email)
    try:
        user = user_from_email(email)
        user.delete()
    except:
        pass


class FixCreateUsersAction(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        if not values:
            setattr(namespace, self.dest, True)
        else:
            setattr(namespace, self.dest, int(values[0]))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--create-users', nargs='?',
                        action=FixCreateUsersAction,
                        help='If you provide just a number then that many'
                             'random users will be created. Otherwise you '
                             'can provide users with the data argument'
                             'or with a json document. If all are given'
                             'then the json document overrides the number'
                             'of user and data override the json document')
    parser.add_argument('--print-new-users', default=False, action='store_true',
                        help='Print new users to stdout')
    parser.add_argument('--clean-users', default=False, action='store_true',
                        help='Remove all clouds from the users')
    parser.add_argument('--delete-users', default=False, action='store_true',
                        help='Delete users. If both you provide both delete '
                             'and create users first the json file will be '
                             'read and the old users deleted and then the new '
                             'users will be created')
    parser.add_argument('--data', nargs='+',
                        help='Data of users to be created. If data or a json '
                             'are provided then these users are the ones that'
                             'will be initialized. Data must be in the form '
                             'email:password:first_name:last_name. Depending on'
                             ' the action you can omit everything but the '
                             'email')
    parser.add_argument('--path-to-json', default=None,
                        help='Specify which file will be used for user actions')
    params = parser.parse_known_args()[0]

    if params.create_users and params.clean_users:
        print "Duuude you really need to make a choice. Create or clean users?"
        sys.exit(-1)

    if params.create_users and params.delete_users:
        print "Duuude you really need to make a choice. Create or delete users?"
        sys.exit(-1)

    if params.clean_users and params.delete_users:
        print "Duuude you really need to make a choice. Delete or clean users?"
        sys.exit(-1)

    t_end = time() + 60
    conFlag = False
    while time() < t_end:
        try:
            me.connect(db="mist2",
                       host=config.MONGO_URI)
            conFlag =True
        except:
            sleep(2)
            log.info("Trying to connect to mongo")
    if conFlag ==True:
         log.info("Connection to mongo, succeed!")

    user_json = {}
    if params.data:
        for user_data in params.data:
            email, password, first_name, last_name = user_data.split(':')
            user_json[email] = {}
            user_json[email]['first_name'] = first_name
            user_json[email]['last_name'] = last_name
            user_json[email]['password'] = password
    elif params.path_to_json:
        fp = open(params.path_to_json, 'r')
        user_json = json.load(fp)
        fp.close()
    else:
        if params.create_users and type(params.create_users) == int:
            for i in range(int(params.create_users)):
                first_name = names.get_first_name()
                last_name = names.get_last_name()
                email = '%s_%s@mist.io' % (first_name, last_name)
                password = ''.join(random.choice(string.ascii_lowercase + string.digits) for _ in range(8))
                add_user(email, password, first_name, last_name)
                user_json[email] = {}
                user_json[email]['first_name'] = first_name
                user_json[email]['last_name'] = last_name
                user_json[email]['password'] = password
            else:
                raise ValueError('No idea how many new users to create!')

    if params.delete_users:
        for user in user_json:
            print "Deleting user %s" % user
            delete_user(user)
        print "Users deleted!"

    if params.create_users:
        for email in user_json.keys():
            first_name = user_json[email]['first_name']
            last_name = user_json[email]['last_name']
            password = user_json[email]['password']
            add_user(email, password, first_name, last_name)
        if params.print_new_users:
            print str(user_json)
        if params.path_to_json:
            fp = open(params.path_to_json, 'w')
            json.dump(user_json, fp)
        print "Users created!"

    if params.clean_users:
        for user in user_json.keys():
            clean_user(user)
        print "Users clean!"
