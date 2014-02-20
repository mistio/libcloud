"""Here we define actions for the manage_users script.

Functions that are actions should be decorated accordingly.
They should take as input a collection of User instances.

"""


from mist.core.helpers import send_email
from mist.core.model import Promo
from mist.core.scripts.manage_users.base import action
from mist.core.scripts.manage_users.chaos_migration import migrate_chaos

from mist.core import config


@action
def print_users(users):
    """Print all users."""
    index = 1
    for user in users:
        print "%3d: %s %s %s" % (index, user.email, user.first_name, user.last_name)
        index += 1
    print


@action
def print_long(users):
    """Print all users with their details."""
    for user in users:
        print user
        print


@action
def print_csv(users):
    """Print user information in csv format (to import to mailchimp)"""
    for user in users:
        print "%s,%s,%s" % (user.email, user.first_name, user.last_name)


def _print_plan(users):
    """Helper functions that prints user plans"""
    # first sort users based on their plans expiration date
    expiration = lambda user: user.plans[-1].expiration if user.plans else 0
    users = sorted(users, key=expiration, reverse=True)
    index = 1
    msg = ""
    for user in users:
        msg += "%3d: %s - %s %s\n" % (index, user.email, user.first_name, user.last_name)
        if user.plans:
            msg += str(user.plans[-1]) + "\n"
            msg += "monitored machines: %d\n" % user.count_mon_machines()
        else:
            msg += "no plans found\n"
        msg += "\n"
        index += 1
    return msg


@action
def print_plan(users):
    """Print current plan of users."""
    print _print_plan(users)
    print


@action
def email_plan(users):
    """Like print plan only also sends the output with email to admins."""
    msg = _print_plan(users)
    if not msg:
        print "No matching users found, will not send email"
        return
    print msg
    print
    print "Sending email to admins..."
    subject = "Plans status (from manage_users script)"
    body = msg
    send_email(subject, body, config.NOTIFICATION_EMAIL)
    print


def assign_promo(users, code):
    """Helper function to create promo assignment actions."""
    promo = Promo()
    promo.get_from_code(code)
    if not promo:
        raise Exception("promo_code_not_found")
    for user in users:
        user.promo_codes.append(promo.code)
        promo.users.append(user.email)
        user.save()
    promo.save()


@action
def assign_promo_cybermonday(users):
    """Assign promo code CYBERMONDAY2013."""
    return assign_promo(users, "CYBERMONDAY2013")


@action
def disable_monitoring(users):
    """Disable monitoring for all machines (will disable in mist but will not
    run SSH command to undeploy collectd)."""
    from mist.core.methods import disable_monitoring_all
    for user in users:
        disable_monitoring_all(user, no_ssh=True)


@action
def extend_plan_week(users):
    """Extend current plan for a week."""
    for user in users:
        if user.plans:
            with user.lock_n_load():
                user.plans[-1].extend(7)
                user.save()


@action
def delete_users(users):
    """Delete users from database"""
    for user in users:
        user.delete()


## @action
## def stress(users):
    ## counter = 0
    ## for user in users:
        ## with user.lock_n_load():
            ## user.first_name = '1'
            ## user.save()
        ## counter += 1
        ## print counter
