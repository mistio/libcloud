import hashlib
import os
from pymongo import MongoClient
from libcloud.compute.types import Provider
import yaml
from mist.core import config


def main():
    path = os.getcwd() + "/src/mist/core/tests/apitests/tests_config.yaml"
    config_file = open(path, 'r')
    test_config = yaml.load(config_file) or {}
    config_file.close()

    username = test_config['USERNAME']
    password = test_config['PASSWORD']


    with MongoClient(config.MONGO_URI) as conn:
        if not conn:
            print "Can't connect to mongodb"

        users = conn.mist.users
        users.remove({'email': username})

        user = {'email': username,
                'password': hashlib.sha256(password).hexdigest(),
                'status': 'confirmed',
                'backends': {},
                'keypairs': {},
                'role': 'Admin'}

        if users.save(user, safe=True):
            print "OK"

        print "#######################"
        print "Created User:"
        print "Email: %s" % username
        print "Password: %s" % password
        print "#######################"

if __name__ == '__main__':
    main()
