"""Here we define filters and metrics for the manage_users script.

Functions that are filters or metrics should be decorated accordingly.
They should take as input a User instance. Filters should return bool,
Metrics can return any value.

"""


import time
import datetime

from mist.core.scripts.manage_users.base import Metric, Filter


@Metric
def plan_exp_ts(user):
    """Get last plan's expiration as a timestamp."""
    return user.plans and user.plans[-1].expiration or 0


@Metric
def plan_exp_days(user):
    """Get last plan's expiration as number of days from today."""
    return (datetime.fromtimestamp(plan_exp_ts(user)) - datetime.today()).days()


@Metric
def plan_title(user):
    """Get last plan's title."""
    return user.plans and user.plans[-1].title or ''


@Metric
def plan_promo(user):
    """Get last plan's promo code, if any."""
    return user.plans and user.plans[-1].promo_code or ''


@Metric
def customer_id(user):
    """Get user's id in customer.io."""
    return user.customerId


@Metric
def backends(user):
    """Get number of backends for user."""
    return len(user.backends)


@Metric
def keypairs(user):
    """Get number of keypairs for user."""
    return len(user.keypairs)


@Metric
def rules(user):
    """Get number of rules for user."""
    return len(user.rules)


@Metric
def machines(user):
    """Get the number of machines for user."""
    return user.total_machine_count


@Metric
def mon_machines(user):
    """Get the number of monitored machines for user."""
    counter = 0
    for backend in user.backends.values():
        for machine in backend.machines.values():
            if machine.hasMonitoring:
                counter += 1
    return counter


@Filter
def all(user):
    """Always True. (get all users)"""
    return True


@Filter
def plan_trial(user):
    """Returns True if last plan is trial."""
    return user.plans and user.plans[-1].isTrial or False


## @Filter
## def has_mon(user):
    ## """Return True if user has any machines with monitoring enabled."""
    ## for backend in user.backends.values():
        ## for machine in backend.machines.values():
            ## if machine.hasMonitoring:
                ## return True
    ## return False


@Filter
def plan_active(user):
    """Return True only if user in a plan that hasn't expired."""
    if user.plans:
        return not user.plans[-1].has_expired()
    return False


@Filter
def admin(user):
    """Return True if user is admin."""
    return user.role == 'Admin'
