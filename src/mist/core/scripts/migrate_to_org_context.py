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
    for user in User.objects():

        if not Cloud.objects(owner=user) and Organization.objects(members=user):
            continue

        # create an org for user and set him as member in owners' team
        org = Organization(name='')
        org.add_member_to_team('Owners', user)
        org.save()
        if not Cloud.objects(owner=user):
            continue

        for model in (Keypair, Script, Metric, Cloud, Tag):
            for document in model.objects(owner=user):
                document.owner = org
                try:
                    document.save()
                except:
                    print document.as_dict()

        # migrate user details to new org
        # rule_counter, rules, total_machine_count
        # billing related fields customerId, card, plans
        #
        # selected_plan, enterprise_plan, promo_codes

        for attr in ('plans', 'rule_counter', 'rules', 'total_machine_count',
                     'card', 'customerId', 'selected_plan', 'enterprise_plan',
                     'promo_codes'):
            val = getattr(user, attr)
            setattr(org, attr, val)
            delattr(user, attr)

        user.save()

        MUser.user = user
        MUser.enabled = True
        MUser.save()
        org.save()

        # migrate logs
        conn = MongoClient(config.MONGO_URI)
        coll = conn['mist'].logging
        coll.update_many(
            {'owner_id': user.id},
            {'$set': {'owner_id': org.id}}
        )

        # change api token from user to org
        for apitoken in ApiToken.objects(user_id=user.id, org=None):
            apitoken.org = org
            apitoken.save()

        # delete all user sessions
        SessionToken.objects(user_id=user.id).delete()

    conn.close()

if __name__ == '__main__':
    migrate_personal_users()