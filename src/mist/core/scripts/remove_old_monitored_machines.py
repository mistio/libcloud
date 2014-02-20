"""Interactive script to fix inconsistencies with monitored machines."""


import argparse
import logging
from time import time


from mist.core.model import get_all_users

from mist.core.methods import get_stats
from mist.core.methods import disable_monitoring as _disable_monitoring


methods_log = logging.getLogger('mist.core.methods')
sh = logging.StreamHandler()
methods_log.addHandler(sh)


def prompt(question, default=True):
    choises = "[Y/n]" if default else "[y/N]"
    msg = "%s %s:" % (question, choises)
    ret = None
    while ret is None:
        resp = raw_input(msg)
        if not resp:
            ret = default
        elif resp in ('y', 'Y'):
            ret = True
        elif resp in ('n', 'N'):
            ret = False
    return ret


def has_data(x):
    """Checks if the stats returned by monitor server contain data."""
    ignore_keys = ('disks', 'cores')
    if type(x) not in (dict, list):
        return bool(x)
    if type(x) is dict:
        vals = [x[key] for key in x if key not in ignore_keys]
    else:
        vals = x
    data_found = False
    for val in vals:
        data_found |= has_data(val)
    return data_found


def disable_monitoring(user, backend_id, machine_id):
    print "Disabling monitoring!"
    try:
        _disable_monitoring(user, backend_id, machine_id, no_ssh=True)
        return True
    except Exception as exc:
        print "Error disabling monitoring: %r" % exc
        return False


def check_monitored_machine(user, backend_id, machine_id, dry_run=True):

    machine = user.backends[backend_id].machines[machine_id]

    if not machine.hasMonitoring:
        print "Machine doesn't appear to have monitoring enabled."
        return

    # try to see if we have any recent monitoring data for the machine
    stop = int(time())  # until now
    start = stop - 60 * 60 * 24 * 10  # since 10 days ago
    step = 1000 * 60 * 5  # with 5 minutes step (step is in ms)
    try:
        stats = get_stats(user, backend_id, machine_id,
                          start=start, stop=stop, step=step)
    except Exception as exc:
        print "Error fetching stats for %s/%s/%s: %r" % (user.email, backend_id,
                                                         machine_id, exc)
        if not dry_run:
            if prompt("Disable monitoring for machine?", False):
                disable_monitoring(user, backend_id, machine_id)
        return
    else:
        if not has_data(stats):
            print "No data for %s/%s/%s" % (user.email, backend_id, machine_id)
            if not dry_run:
                disable_monitoring(user, backend_id, machine_id)
            return

    # if all went well, check also that machine's uuid exists in user2uuid
    uuid_entry = user.get_uuid_entry()
    if machine.uuid not in uuid_entry.machine_list:
        print "No uuid entry for %s/%s/%s" % (user.email, backend_id,
                                              machine_id)
        if not dry_run:
            print "Adding uuid entry"
            with user.lock_n_load():
                uuid_entry.machine_list.append(machine.uuid)
                uuid_entry.save()
        return

    print "All seems good for %s/%s/%s" % (user.email, backend_id, machine_id)


def check_user_monitoring(user, dry_run=True):
    for backend_id, backend in user.backends.items():
        for machine_id, machine in backend.machines.items():
            if machine.hasMonitoring:
                check_monitored_machine(user, backend_id, machine_id,
                                        dry_run=dry_run)


def main(dry_run=True):
    t0 = time()
    for user in get_all_users():
        check_user_monitoring(user, dry_run=dry_run)
    t1 = time()
    print "Check completed in %.1f seconds" % (t1 - t0)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(
        description="Clean up inconsistencies with monitored machines."
    )
    ap.add_argument(
        '-w',
        '--write',
        help="Don't just report inconsistencies but actually try to fix them. "
             "If what should be done is unclear, the script will ask how to "
             "proceed.",
        action="store_true"
    )
    args = ap.parse_args()
    main(dry_run=not args.write)
