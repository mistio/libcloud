"""Here we define actions for the manage_users script.

Functions that are actions should be decorated accordingly.
They should take as input a collection of User instances.

"""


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
def migrate_name_to_first_last(users):
    """Migrate name field to first_name, last_name fields."""
    for user in users:
        if not user.first_name and not user.last_name and 'name' in user._dict:
            name = user._dict['name']
            name_parts = name.split()
            if name_parts:
                with user.lock_n_load():
                    print "saving"
                    user.first_name = name_parts[0]
                    user.last_name = ' '.join(name_parts[1:])
                    user.save()


@action
def disable_monitoring(users):
    """Disable monitoring for all machines."""
    from mist.core.methods import disable_monitoring_all
    for user in users:
        disable_monitoring_all(user)


## @action
## def stress(users):
    ## counter = 0
    ## for user in users:
        ## with user.lock_n_load():
            ## user.first_name = '1'
            ## user.save()
        ## counter += 1
        ## print counter
