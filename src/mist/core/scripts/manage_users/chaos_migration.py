"""Actions that need to be run to migrate to chaos.

Note that actions here act on a user, not a collection of users, so that they
can also be used in io
"""


from mist.core.scripts.manage_users.base import action


ACTIONS = []


def register_action(func):
    """Decorator used to register an action to be run by migrate_all."""
    print "registering", func.func_name
    ACTIONS.append(func)
    return func


@register_action
def migrate_name_to_first_last(user):
    """Migrate 'name' field to 'first_name', 'last_name fields'."""
    if not user.first_name and not user.last_name and 'name' in user._dict:
        name = user._dict['name']
        name_parts = name.split()
        if name_parts:
            with user.lock_n_load():
                print "saving"
                user.first_name = name_parts[0]
                user.last_name = ' '.join(name_parts[1:])
                del user._dict['name']
                user.save()


@register_action
def migrate_baremetal_machines(user):
    """Migrate the baremetal machine data (from list_of_machines to machines)."""
    from mist.core.model import Machine
    with user.lock_n_load():
        for backend in user.backends.values():
            if 'list_of_machines' in backend._dict:
                list_of_machines = backend._dict['list_of_machines']
                for old_machine in list_of_machines:
                    machine_id = old_machine.get('id')
                    machine_hostname = old_machine.get('hostname')
                    print ("Migrating %s(%s) for user %s" %
                           (machine_id, machine_hostname, user.email))
                    if not machine_id or not machine_hostname:
                        print " *** ERROR MIGRATING, SKIPPING *** "
                        continue
                    if machine_id not in backend.machines:
                        backend.machines[machine_id] = Machine()
                    machine = backend.machines[machine_id]
                    machine.dns_name = machine_hostname
                    machine.public_ips.append(machine_hostname)
                    machine.name = machine_hostname
                del backend._dict['list_of_machines']
        user.save()


## @register_action
def migrate_key_assocations(user):
    """Migrate key assocations data from a list to a dict that makes sense."""


def gen_doc_all(func):
    """This appends to migrate_chaos docstring for nice display in script."""
    func.__doc__ += " - " + " ".join(
        ["%d: %s" % (i + 1, ACTIONS[i].__doc__) for i in range(len(ACTIONS))]
    )
    return func


@action
@gen_doc_all
def migrate_chaos(users):
    """Perform all actions necessary to migrate db to chaos."""
    # runs all functions decorated with @register_action,
    # in the same order they are defined
    i = 0
    for action in ACTIONS:
        i += 1
        print "Running action %d/%d: %s" % (i, len(ACTIONS), action.__doc__)
        for user in users:
            try:
                action(user)
            except Exception as exc:
                print " *** Error %r for user %s" % (exc, user.email)
        print
