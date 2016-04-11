import time

from pymongo import MongoClient

from mist.core import config

from mist.core.deprecated_model import get_all_users
from mist.core.user.models import User, Metric, Feedback, Plan
from mist.core.keypair.models import Keypair
from mist.core.cloud.models import Machine, InstallationStatus
from mist.core.cloud.models import Cloud, KeyAssociation
from mist.core.tag.models import Tag
from mist.core.script.models import Script
from mist.core.user.models import Rule

from mist.core.auth.models import get_secure_rand_token


def migrate_users():

    for model in (User, Cloud, Machine, Keypair, Tag, Script, Rule, Metric):
        model.drop_collection()

    unique_cloud_ids = {}
    for user in get_all_users():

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
            for machine_id, machine in cloud.machines.items():
                new_machine = Machine(
                    id=machine.uuid,
                    machine_id=machine_id,
                    cloud=new_cloud,
                    monitor_server=machine.monitor_server.uri,
                    installation_status = InstallationStatus(
                        **{attr: getattr(machine.installation_status, attr)
                           for attr in ('state', 'manual', 'started_at',
                                        'finished_at', 'stdout', 'error_msg')}
                    ),
                )
                for attr in ('dns_name', 'public_ips', 'name', 'ssh_port',
                             'remote_desktop_port', 'hasMonitoring',
                             'collectd_password', 'metrics'):
                    # simply copy these attributes from old model to new
                    setattr(new_machine, attr, getattr(machine, attr))
                new_machine.save()

        for script in user.get_scripts():
            script_dict = script.as_dict()
            script_id = script_dict["script_id"]
            del script_dict["script_id"]
            del script_dict["user"]
            new_script = Script(**script_dict)
            new_script.id = script_id
            new_script.owner = new_user
            new_script.save()

        for keypair_id, keypair in user.keypairs.items():
            new_keypair = Keypair(
                owner=new_user,
                name=keypair_id,
                private=keypair.private,
                public=keypair.public,
                default=keypair.default,
            )
            new_keypair.save()
            for key_assoc in keypair.machines:
                cloud_id, machine_id = key_assoc[:2]
                try:
                    machine = Machine.objects.get(cloud=cloud_id,
                                                  machine_id=machine_id)
                except Machine.DoesNotExist:
                    machine = Machine(
                        machine_id=machine_id,
                        cloud=cloud_id
                    )
                machine.key_associations.append(KeyAssociation(
                    keypair=new_keypair,
                    last_used=key_assoc[2],
                    ssh_user=key_assoc[3],
                    sudo=key_assoc[4],
                    port=key_assoc[5],
                ))
                machine.save()

        for metric_id, metric in user.metrics.items():
            Metric(owner=new_user, metric_id=metric_id,
                   name=metric.name, unit=metric.unit).save()

        for plan in user.plans:
            plan = plan.as_dict()
            new_plan = Plan(**plan)
            new_user.plans.append(new_plan)

        for rule_id in user.rules:
            rule = user.rules[rule_id].as_dict()
            new_rule = Rule(**rule)
            new_rule.save()
            new_user.rules[rule_id.replace(".","").replace("$","")] = new_rule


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
                try:
                    c = Cloud.objects.get(owner=new_user, id=tag["cloud_id"])
                except Cloud.DoesNotExist:
                    print ("Found tag for cloud with id %s in user %s, but "
                           "cloud doesn't exist." % (tag['cloud_id'],
                                                     user.email))
                    continue
                m = Machine.objects(cloud=c, machine_id=tag["machine_id"])
                m = m.modify(upsert=True, new=True, machine_id=tag["machine_id"])
                tag = Tag.objects(owner=new_user, key=tag["tag_id"],
                                         value=tag["value"], resource=m)
                tag.modify(upsert=True, new=True,
                           resource_type="machine")

        feedback = user.feedback.as_dict()
        new_user.feedback = Feedback(**feedback)
        new_user.save()


def migrate_logs():
    threshold = time.time() - 60 * 60 * 24 * 30
    conn = MongoClient(config.MONGO_URI)

    logs = conn['mist'].logging
    removed = logs.remove({'time': {'$lt': threshold}})
    print "Removed %d logs" % removed['n']
    logs_changed = 0
    for log_entry in logs.find():
        if 'email' in log_entry:
            try:
                user = User.objects.get(email=log_entry['email'])
            except User.DoesNotExist:
                continue
            log_entry['owner_id'] = user.id
            log_entry['user_id'] = user.id
            logs.save(log_entry)
            logs_changed += 1
    print "Changed %d logs." % logs_changed

    stories = conn['mist'].stories
    removed = stories.remove({'started_at': {'$lt': threshold}})
    print "Removed %d stories" % removed['n']
    stories_changed = 0
    for story in stories.find():
        if 'email' in story:
            try:
                user = User.objects.get(email=story['email'])
            except User.DoesNotExist:
                continue
            story['owner_id'] = user.id
            story['user_id'] = user.id
            stories.save(story)
            stories_changed += 1
    print "Changed %d stories." % stories_changed


if __name__ == '__main__':
    migrate_users()
    print
    migrate_logs()
