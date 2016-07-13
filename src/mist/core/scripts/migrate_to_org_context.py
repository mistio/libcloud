import time

from pymongo import MongoClient
from mist.core import config

from mist.core.user.models import User, Organization, Metric
from mist.core.cloud.models import Cloud, Machine
from mist.core.keypair.models import Keypair
from mist.core.script.models import Script
from mist.core.auth.models import ApiToken, SessionToken

from mist.core.tag.models import Tag
from mist.core.user.migrate_user import MUser


def migrate_personal_users():

    conn = MongoClient(config.MONGO_URI)

    # Remove old logs
    print 'Removing old logs'
    age = 60 * 60 * 24 * 30
    print conn.mist.logging.remove({'time': {'$lt': time.time() - age}})
    print

    # Remove all tags where resource is None
    print 'Removing tags where resource is None'
    i = 0
    for tag in Tag.objects:
        if tag.resource is None:
            tag.delete()
            i += 1
    print 'Deleted %d tags.' % i
    print

    for user in User.objects():

        # check if user already migrated
        try:
            muser = MUser.objects.get(user=user)
        except MUser.DoesNotExist:
            # user not migrated
            if not Cloud.objects(owner=user) and Organization.objects(members=user):
                # user doesn't need migration
                continue
            # create an org for user and set him as owner
            print "Creating org for user '%s'..." % user.email,
            org = Organization(name='')
            org.add_member_to_team('Owners', user)
            org.save()
            muser = MUser(user=user, org=org)
            muser.save()
        else:
            if muser.migrated:
                # user fully migrated, continue to next user
                continue
            # user partially migrated, organization previously created
            org = muser.org
            print "User '%s' partially migrated..." % user.email,

        # Migrate resources from user to org
        for model in (Keypair, Script, Metric, Cloud, Tag):
            for document in model.objects(owner=user):
                document.owner = org
                try:
                    document.save()
                except Exception as exc:
                    print
                    print repr(exc)
                    if hasattr(document, 'as_dict'):
                        print document.as_dict()
                    while True:
                        resp = raw_input('Continue? [y/n] ')
                        if resp == 'n':
                            raise
                        elif resp == 'y':
                            break

        # Migrate attributes from user model to org
        for attr in ('plans', 'rule_counter', 'rules', 'total_machine_count',
                     'card', 'customerId', 'selected_plan', 'enterprise_plan',
                     'promo_codes'):
            val = getattr(user, attr)
            setattr(org, attr, val)
            delattr(user, attr)

        # Save user and org
        user.save()
        org.save()

        # Migrate logs
        conn.mist.logging.update({'owner_id': user.id},
                                  {'$set': {'owner_id': org.id}})

        # change api token from user to org
        for apitoken in ApiToken.objects(user_id=user.id, org=None):
            apitoken.org = org
            apitoken.save()

        # delete all user sessions
        SessionToken.objects(user_id=user.id).delete()

        # mark user as migrated
        muser.migrated = True
        muser.save()

        print "User '%s' migrated." % user.email

    conn.close()


if __name__ == '__main__':
    migrate_personal_users()
