"""Here we define actions for the manage_users script.

Functions that are actions should be decorated accordingly.
They should take as input a collection of User instances.

"""

from datetime import datetime


from mist.core.model import Promo
from mist.core.scripts.manage_users.base import action
from mist.core.scripts.manage_users.chaos_migration import migrate_chaos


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


def ts_to_str(timestamp):
    """Return a timestamp as a nicely formated datetime string."""
    date = datetime.fromtimestamp(timestamp)
    date_string = date.strftime("%d/%m/%Y %H:%M %Z")
    return date_string


@action
def print_plan(users):
    """Print all users."""
    index = 1
    for user in users:
        print "%3d: %s %s %s" % (index, user.email, user.first_name, user.last_name)
        if user.plans:
            plan = user.plans[-1]
            print "title: %s" % plan.title
            print "trial: %s" % plan.isTrial
            print "machine_limit: %s" % plan.machine_limit
            print "promo: %s" % plan.promo_code
            print "started: %s (%s)" % (plan.started, ts_to_str(plan.started))
            print "expires: %s (%s)" % (plan.expiration, ts_to_str(plan.expiration))
        else:
            print "no plans found"
        print
        index += 1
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
    """Disable monitoring for all machines."""
    from mist.core.methods import disable_monitoring_all
    for user in users:
        disable_monitoring_all(user)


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
