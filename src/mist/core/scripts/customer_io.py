from customerio import CustomerIO

from mist.core import config
import mist.core.model


def update_customer_data():
    """Update data in customer.io"""
    counter = 0
    for user in mist.core.model.get_all_users():
        counter +=1
        print counter
        mon_count = 0
        for backend in user.backends.values():
            for machine in backend.machines.values():
                if machine.hasMonitoring:
                    mon_count += 1
        if user.plans:
            plan = user.plans[-1]
        else:
            plan = None
        cio = CustomerIO(config.CUSTOMERIO_SITEID, config.CUSTOMERIO_APIKEY)
        cio.identify(
            id = user.email,
            email = user.email,
            first_name = user.first_name,
            last_name = user.last_name,
            status = user.status,
            last_login = user.last_login,
            registation_date = user.registration_date,
            created_at = user.activation_date,
            invitation_date = user.invitation_date,
            invitation_accepted = user.invitation_accepted,
            activation_key = user.activation_key,
            backends = len(user.backends),
            keypairs = len(user.keypairs),
            feedback = user.feedback.submitted,
            number_of_servers = user.feedback.number_of_servers,
            country = user.feedback.country,
            number_of_people = user.feedback.number_of_people,
            machines = user.total_machine_count,
            monitored_machines = mon_count,
            # TODO: wtf is this token for?
            ## token = "%s" % encrypt("%s:%s:%s" % (user['_id'], user['email'],\
            ## timestamp), secret),
            plan_title = plan.title if plan else '',
            plan_trial = plan.isTrial if plan else '',
            plan_expiration = plan.expiration if plan else '',
        )
