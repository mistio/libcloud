from customerio import CustomerIO

from mist.core import config

from mist.core.user.models import User
from mist.core.cloud.models import Cloud
from mist.core.keypair.models import Keypair


def update_customer_data():
    """Update data in customer.io"""
    counter = 0
    if not config.CUSTOMERIO_SITEID or not config.CUSTOMERIO_APIKEY:
        return

    for user in User.objects.all():
        counter += 1

        clouds = Cloud.objects(owner=user)
        keypairs = Keypair.objects(owner=user)
        monitored = user.count_mon_machines()

        if user.plans:
            plan = user.plans[-1]
        else:
            plan = None

        cio = CustomerIO(config.CUSTOMERIO_SITEID, config.CUSTOMERIO_APIKEY)

        try:
            cio.identify(
                id=user.email,
                email=user.email,
                first_name=user.first_name,
                last_name=user.last_name,
                requested_demo=user.requested_demo,
                status=user.status,
                last_login=user.last_login,
                registation_date=user.registration_date,
                created_at=user.activation_date,
                invitation_date=user.invitation_date,
                invitation_accepted=user.invitation_accepted,
                activation_key=user.activation_key,
                clouds=clouds.count(),
                keypairs=keypairs.count(),
                feedback=user.feedback.submitted,
                number_of_servers=user.feedback.number_of_servers,
                country=user.feedback.country,
                number_of_people=user.feedback.number_of_people,
                # machines = user.total_machine_count,
                monitored_machines=monitored,
                plan_title=plan.title if plan else '',
                plan_trial=plan.isTrial if plan else '',
                plan_expiration=plan.expiration if plan else '',
            )
        except:
            pass
