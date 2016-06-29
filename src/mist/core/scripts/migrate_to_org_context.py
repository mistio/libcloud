from mist.core.user.models import User, Organization, Metric
from mist.core.cloud.models import Cloud, Machine
from mist.core.keypair.models import Keypair
from mist.core.script.models import Script
from mist.core.auth.models import ApiToken, SessionToken

from mist.core.tag.models import Tag


def migrate_personal_users():
    for user in User.objects():
        print user
        if not Organization.objects(members=user):
            if not Cloud.objects(owner=user):
                # create an org for user and set him as member in owners' team
                org = Organization(name='')
                org.add_member_to_team('Owners', user)
                org.save()
            else:
                # for user with clouds
                org = Organization(name='')
                org.add_member_to_team('Owners', user)
                org.save()

                # migrate keypairs
                for keypair in Keypair.objects(owner=user):
                    keypair_dict = keypair.as_dict()
                    keypair_dict['id'] = keypair.id
                    del keypair_dict['_id']
                    tr_keypair = Keypair(**keypair_dict)
                    tr_keypair.owner = org
                    tr_keypair.save()
                    print tr_keypair
                    print 'xxx'

                # migrate scripts
                for script in Script.objects(owner=user):
                    script_dict = script.as_dict()
                    # script_dict['id'] = script.id
                    # del script_dict['_id']
                    tr_script = Script(**script_dict)
                    tr_script.owner = org
                    tr_script.save()
                    print tr_script
                    print 'xxx'

                # migrate metrics
                for metric in Metric.objects(owner=user):
                    metric_dict = metric.as_dict()
                    tr_metric = Metric(**metric_dict)
                    tr_metric.owner = org
                    tr_metric.save()
                    print tr_metric
                    print 'xxx'

                for cloud in Cloud.objects(owner=user):
                    # migrate clouds
                    cloud_dict = cloud.as_dict()
                    cloud_dict['id'] = cloud.id
                    del cloud_dict['_id']
                    tr_cloud = Cloud(**cloud_dict)
                    tr_cloud.owner = org
                    tr_cloud.save()
                    print tr_cloud
                    print 'xxx'

                    # # migrate machines
                    # for machine in Machine.objects(cloud=cloud):
                    #     machine_dict = machine.as_dict()
                    #     machine_dict['id'] = machine.id
                    #     del machine_dict['_id']
                    #     tr_machine = Machine(**machine_dict)
                    #     tr_machine.save()
                    #     print tr_machine
                    #     print 'xxx'

                # migrate tags
                for tag in Tag.objects(owner=user):
                    new_tag = Tag()
                    new_tag = tag
                    new_tag.owner = org
                    new_tag.save()
                    print new_tag
                    print 'xxx'

                # migrate user details to new org
                # rule_counter, rules, total_machine_count
                # billing related fields customerId, card, plans
                #
                # selected_plan, enterprise_plan, promo_codes

                org.plans = user.plans
                org.rule_counter = user.rule_counter
                org.rules = user.rules
                org.total_machine_count = user.total_machine_count

                org.card = user.card
                org.customerId = user.customerId

                org.selected_plan = user.selected_plan
                org.enterprise_plan = user.enterprise_plan
                org.promo_codes = user.promo_codes

                org.save()
                print org.plans
                print org.rule_counter
                print org.rules
                print org.total_machine_count
                print org.card
                print org.customerId


            # change api token from user to org
            for apitoken in ApiToken.objects(user_id=user.id, org=None):
                apitoken.org = org
                apitoken.save()

            # delete all user sessions
            SessionToken.objects(user_id=user.id).delete()

    # no shell capture migration

if __name__ == '__main__':
    migrate_personal_users()