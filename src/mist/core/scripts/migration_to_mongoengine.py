from mist.core.model import get_all_users
from mist.core.user.models import User, Metric, Feedback, Plan, SocialAuthUser
from mist.core.keypair.models import Keypair
from mist.core.cloud.models import Machine, InstallationStatus, MonitorServer
from mist.core.cloud.models import Cloud, KeyAssociation
from mist.core.tag.models import Tag
from mist.core.script.models import Script
from mist.core.user.models import Rule

from mist.core.auth.models import get_secure_rand_token


def migrate_users():
    Cloud.drop_collection()
    User.drop_collection()
    Machine.drop_collection()
    Keypair.drop_collection()
    Tag.drop_collection()
    Script.drop_collection()
    Rule.drop_collection()
    users = get_all_users()
    unique_cloud_ids = {}
    for user in users:
        user_dict = user.as_dict()
        del user_dict["clouds"]
        del user_dict["feedback"]
        del user_dict["keypairs"]
        del user_dict["metrics"]
        del user_dict["plans"]
        del user_dict["rules"]
        del user_dict["social_auth_users"]
        del user_dict["script_ids"]
        new_user = User(**user_dict)
        new_user.id = user.get_id()
        new_user.save()
        for cloud_id in user.clouds:
            cloud = user.clouds[cloud_id]
            cloud_dict = cloud.as_dict()
            if cloud_id in unique_cloud_ids:
                old_cloud_id = cloud_id
                cloud_id = get_secure_rand_token(num_of_chars=32)
                unique_cloud_ids[cloud_id] = old_cloud_id
            else:
                unique_cloud_ids[cloud_id] = ""
            del cloud_dict["machines"]
            cloud_dict["id"] = cloud_id
            # cloud_dict["owner_id"] = new_user.id
            new_cloud = Cloud(**cloud_dict)
            new_cloud.owner = new_user
            new_cloud.save()
            for machine_id in cloud.machines:
                machine = cloud.machines[machine_id]
                installation_status = machine.installation_status.as_dict()
                monitor_server = machine.monitor_server.as_dict()
                uuid = machine.uuid
                machine = machine.as_dict()
                del machine["installation_status"]
                del machine["monitor_server"]
                del machine["uuid"]
                new_machine = Machine(**machine)
                new_machine.installation_status = InstallationStatus(**installation_status)
                new_machine.monitor_server = MonitorServer(**monitor_server)
                new_machine.machine_id = machine_id
                new_machine.cloud = cloud_id
                new_machine.uuid = uuid
                new_machine.cloud = new_cloud
                # new_cloud.machines.append(new_machine)
            # new_cloud.save()
            # new_user.clouds.append(new_cloud)
        for script in user.get_scripts():
            script_dict = script.as_dict()
            script_id = script_dict["script_id"]
            del script_dict["script_id"]
            del script_dict["user"]
            new_script = Script(**script_dict)
            new_script.id = script_id
            new_script.owner = new_user
            new_script.save()

    # keypair = me.ReferenceField(Keypair)
    # last_used = me.IntField(default=0)
    # ssh_user = me.StringField()
    # sudo = me.BooleanField()
    # port = me.IntField(default=22)

        for keypair_id in user.keypairs:
            keypair = user.keypairs[keypair_id].as_dict()
            key_associations = keypair["machines"]
            del keypair["machines"]

            new_keypair = Keypair(**keypair)
            new_keypair.name = keypair_id
            new_keypair.owner = new_user
            new_keypair.save()
            for key_assoc in key_associations:
                s_cloud = Cloud.objects(owner=new_user, id=key_assoc[0]).first()
                if s_cloud:
                    machine = Machine.objects(cloud=s_cloud, machine_id=key_assoc[1])
                    new_key_assoc = KeyAssociation(last_used=key_assoc[2],
                                                   ssh_user=key_assoc[3],
                                                   sudo=key_assoc[4],
                                                   port=key_assoc[5],
                                                   keypair=new_keypair)
                    machine.modify(upsert=True, new=True, add_to_set__key_associations=new_key_assoc)
            # new_user.keypairs.append(new_keypair)

        for metric_id in user.metrics:
            metric = user.metrics[metric_id].as_dict()
            new_metric = Metric(**metric)
            new_metric.save()
            new_user.metrics[metric_id.replace(".","").replace("$","")] = new_metric

        for plan in user.plans:
            plan = plan.as_dict()
            new_plan = Plan(**plan)
            new_user.plans.append(new_plan)
        for rule_id in user.rules:
            rule = user.rules[rule_id].as_dict()
            new_rule = Rule(**rule)
            new_rule.save()
            new_user.rules[rule_id.replace(".","").replace("$","")] = new_rule
        # for social_auth_user_id in user.social_auth_users:
        #     social_auth_user = user.social_auth_users[social_auth_user_id].as_dict()
        #     new_social_auth_user = SocialAuthUser(**social_auth_user)
        #     new_social_auth_user.id = social_auth_user_id
        #     new_social_auth_user.save()
        #     new_user.social_auth_users[social_auth_user_id] = new_social_auth_user


        tags = user.get_tags_for_resource_type(resource_type="machine")
        if tags:
            for tag in tags:
                resource = {
                    "resource_type": "machine",
                    "primary_id": tag["cloud_id"],
                    "secondary_id": tag["machine_id"]
                }
                if not tag["value"]:
                    tag["value"] = None
                c = Cloud.objects.get(owner=new_user, id=tag["cloud_id"])
                m = Machine.objects(cloud=c, machine_id=tag["machine_id"])
                m = m.modify(upsert=True, new=True, machine_id=tag["machine_id"])
                tag = Tag.objects(owner=new_user, key=tag["tag_id"],
                                         value=tag["value"], resource=m)
                tag.modify(upsert=True, new=True,
                           resource_type="machine")

        feedback = user.feedback.as_dict()
        new_user.feedback = Feedback(**feedback)
        new_user.save()
        print(new_user.to_json())
