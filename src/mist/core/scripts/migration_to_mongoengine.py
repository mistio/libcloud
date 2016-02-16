from mist.core.model import get_all_users
from mist.core.user.models import User, Metric, Feedback, Plan, SocialAuthUser
from mist.core.keypair.models import Keypair
from mist.core.machine.models import Machine, InstallationStatus, MonitorServer
from mist.core.cloud.models import Cloud


def migrate_users():
    users = get_all_users()
    for user in users:
        user_dict = user.as_dict()
        del user_dict["clouds"]
        del user_dict["feedback"]
        del user_dict["keypairs"]
        del user_dict["metrics"]
        del user_dict["plans"]
        del user_dict["rules"]
        del user_dict["social_auth_users"]
        new_user = User(**user_dict)
        for cloud_id in user.clouds:
            cloud = user.clouds[cloud_id]
            cloud_dict = cloud.as_dict()
            del cloud_dict["machines"]
            new_cloud = Cloud(**cloud_dict)
            for machine_id in cloud.machines:
                machine = cloud.machines[machine_id]
                installation_status = machine.installation_status.as_dict()
                monitor_server = machine.monitor_server.as_dict()
                machine = machine.as_dict()
                del machine["installation_status"]
                del machine["monitor_server"]
                new_machine = Machine(**machine)
                new_machine.installation_status = InstallationStatus(**installation_status)
                new_machine.monitor_server = MonitorServer(**monitor_server)
                new_machine.provider_id = machine_id
                new_machine.save()
                new_cloud.machines[machine_id] = new_machine
            new_cloud.save()
            new_user.clouds[cloud_id] = new_cloud

        for keypair_id in user.keypairs:
            keypair = user.keypairs[keypair_id].as_dict()
            new_keypair = Keypair(**keypair)
            new_keypair.name = keypair_id
            new_keypair.save()
            new_user.keypairs[keypair_id] = new_keypair

        for metric_id in user.metrics:
            metric = user.metrics[metric_id].as_dict()
            new_metric = Metric(**metric)
            new_metric.id = metric_id
            new_metric.save()
            new_user.metrics[metric_id] = new_metric

        for plan_id in user.plans:
            plan = user.plans[plan_id].as_dict()
            new_plan = Plan(**plan)
            new_plan.id = plan_id
            new_plan.save()
            new_user.plans[plan_id] = new_plan

        for social_auth_user_id in user.social_auth_users:
            social_auth_user = user.social_auth_users[social_auth_user_id].as_dict()
            new_social_auth_user = SocialAuthUser(**social_auth_user)
            new_social_auth_user.id = social_auth_user_id
            new_social_auth_user.save()
            new_user.social_auth_users[social_auth_user_id] = new_social_auth_user

        feedback = user.feedback.as_dict()
        new_user.feedback = Feedback(**feedback)
        new_user.save()
        print(new_user.to_json())
