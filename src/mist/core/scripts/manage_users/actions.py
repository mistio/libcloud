"""Here we define actions for the manage_users script.

Functions that are actions should be decorated accordingly.
They should take as input a collection of User instances.

"""

import csv

from time import time
from datetime import datetime

from mist.core.helpers import send_email
from mist.core.helpers import ts_to_str
from mist.core.model import Promo
from mist.core.scripts.manage_users.base import action
from mist.core.scripts.manage_users.chaos_migration import migrate_chaos

from mist.core import config


@action
def print_csv(users):
    """Export all users to csv."""
    with open('mist-%s.csv' % int(time()), 'wb') as csvfile:
        mistwriter = csv.writer(csvfile)
        index = 1
        mistwriter.writerow([
            'email',
            'first_name',
            'last_name',
            'status',
            'registration_date',
            'activation_date',
            'last_login',
            'total_machine_count',
            'monitored_machines',
            'rule_counter',
            'selected_plan',
            'plan_started',
            'plan_expires',
            'feedback',
        ])
        for user in users:
            mistwriter.writerow([
                user.email,
                user.first_name,
                user.last_name,
                user.status,
                datetime.fromtimestamp(user.registration_date).strftime('%Y-%m-%d %H:%M:%S'),
                user.activation_date and datetime.fromtimestamp(user.activation_date).strftime('%Y-%m-%d %H:%M:%S') or '',
                user.last_login and datetime.fromtimestamp(user.last_login).strftime('%Y-%m-%d %H:%M:%S') or '',
                user.total_machine_count,
                user.count_mon_machines(),
                user.rule_counter,
                len(user.plans) and user.plans[-1].title or '',
                len(user.plans) and datetime.fromtimestamp(user.plans[-1].started).strftime('%Y-%m-%d %H:%M:%S') or '',
                len(user.plans) and datetime.fromtimestamp(user.plans[-1].expiration).strftime('%Y-%m-%d %H:%M:%S') or '',
                user.feedback.submitted,
            ])
        index += 1


@action
def print_users(users):
    """Print all users."""
    index = 1
    for user in users:
        print "%3d: %s %s %s" % (index, user.email,
                                 user.first_name, user.last_name)
        index += 1


@action
def print_long(users):
    """Print all users with their details."""
    for user in users:
        print user
        print


def _print_plan(users):
    """Helper functions that prints user plans"""
    # first sort users based on their plans expiration date
    expiration = lambda user: user.plans[-1].expiration if user.plans else 0
    users = sorted(users, key=expiration, reverse=True)
    index = 1
    msg = ""
    for user in users:
        msg += "%3d: %s - %s %s\n" % (index, user.email,
                                      user.first_name, user.last_name)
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


@action
def _print_status(users):
    msg = ""
    for user in sorted(users,
                       key=lambda user: user.password_set_token_created,
                       reverse=True):
        msg += "User: %s\n" % user.email
        msg += "Conf url visited: %s\n" % ts_to_str(user.password_set_token_created)
        msg += "Conf url user agent: %s\n" % user.password_set_user_agent
        msg += "-" * 10
        msg += "\n"
    return msg


@action
def print_status(users):
    """Print info about user confirmation status"""
    print _print_status(users)
    print


@action
def email_status(users):
    """Email info about user confirmation status"""
    msg = _print_status(users)
    if not msg:
        print "No matching users found, will not send email"
        return
    print msg
    print
    print "Sending email to admins..."
    subject = "Pending users status (from manage_users script)"
    body = msg
    send_email(subject, body, config.NOTIFICATION_EMAIL)
    print


@action
def assign_promo(users):
    """Assign specified promo to selected users."""
    while True:
        code = raw_input("Specify promo's code:")
        promo = Promo()
        promo.get_from_code(code)
        if promo:
            break
        print "Promo not found, try again.."
    for user in users:
        with user.lock_n_load():
            user.promo_codes.append(promo.code)
            user.save()
        promo.users.append(user.email)
    promo.save()
    print


@action
def disable_monitoring_all(users):
    """Disable monitoring for all machines (will disable in mist but will not
    run SSH command to undeploy collectd)."""
    from mist.core.methods import disable_monitoring_all as _disable_monitoring_all
    for user in users:
        _disable_monitoring_all(user, no_ssh=True)


@action
def extend_plan(users):
    """Extend current plan for a given number of days."""
    days = None
    while days is None:
        resp = raw_input("Specify number of days:")
        try:
            days = int(resp)
        except Exception as exc:
            print repr(exc)
            print "Try again.."
    for user in users:
        if user.plans:
            with user.lock_n_load():
                user.plans[-1].extend(days)
                user.save()


@action
def delete_users(users):
    """Delete users from database"""
    for user in users:
        user.delete()


def prompt(question, default=None):
    if default is None:
        choises = "[y/n]"
    elif default:
        choises = "[Y/n]"
    else:
        choises = "[y/N]"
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


@action
def check_monitoring(users):
    """Check inconsistencies with monitored machines and optionally try to fix them."""

    import logging
    from time import time

    from mist.core.methods import get_stats
    from mist.core.methods import disable_monitoring as _disable_monitoring

    # printing logging information of mist.core.methods is useful
    methods_log = logging.getLogger('mist.core.methods')
    sh = logging.StreamHandler()
    methods_log.addHandler(sh)

    # simply check and report or try to fix issues?
    dry_run = prompt("Run in read-only mode?", True)
    if not dry_run:
        always_confirm = prompt(
            "Do you want to be asked for each machine that the script "
            "believes it should disable monitoring? (In any case confirmation "
            "will be asked if the script is unsure about how to proceed)"
        )
    else:
        always_confirm = True

    def disable_monitoring(user, backend_id, machine_id):
        """Wrapper of core's disable_monitoring"""
        print "Disabling monitoring!"
        try:
            _disable_monitoring(user, backend_id, machine_id, no_ssh=True)
            return True
        except Exception as exc:
            print "Error disabling monitoring: %r" % exc
            return False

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

    def check_monitored_machine(user, backend_id, machine_id):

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
            print "Error fetching stats for %s/%s/%s: %r" % (user.email,
                                                             backend_id,
                                                             machine_id, exc)
            if not dry_run:
                if prompt("Disable monitoring for machine?", False):
                    disable_monitoring(user, backend_id, machine_id)
            return
        else:
            if not has_data(stats):
                print "No data for %s/%s/%s" % (user.email, backend_id,
                                                machine_id)
                if not dry_run:
                    if not always_confirm or prompt("Disable monitoring for machine?", False):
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

    for user in users:
        for backend_id, backend in user.backends.items():
            for machine_id, machine in backend.machines.items():
                if machine.hasMonitoring:
                    check_monitored_machine(user, backend_id, machine_id)


@action
def send_conf_email(users):
    subject = "[mist.io] Confirm your registration"
    body_template = """Hi %(name)s,

A while ago, on %(reg_date)s, you registered for Mist.io using this email
address. Mist.io brings cloud management in your pocket and simplifies server
monitoring across providers.

To see how Mist.io can help you improve your system's uptime and take advantage
of our 15 day free trial, you need to activate your account.

Starting next week, inactive accounts will be periodically deleted, so please
go ahead and activate yours now by clicking the link below:

%(core_uri)s/confirm?key=%(key)s

Best regards,
mist.io
"""
    for user in users:
        if user.status != 'pending':
            print "User %s has status '%s', will NOT send confirmation email"
            continue
        body = body_template % {
            'name': user.first_name or "there",
            'core_uri': config.CORE_URI,
            'email': user.email,
            'key': user.activation_key,
            'reg_date': ts_to_str(user.registration_date),
        }
        print "sending email to %s" % user.email
        print send_email(subject, body, user.email)


@action
def migrate_rules_custom_metrics(users):
    """Migrate old rule target for 1st custom metrics deployment"""

    new_metrics = {
        'cpu': 'cpu.total.nonidle',
        'load': 'load.shortterm',
        'ram': 'memory.nonfree_percent',
        'disk-read': 'disk.total.disk_octets.read',
        'disk-write': 'disk.total.disk_octets.write',
        'disk': 'disk.total.disk_octets.write',
        'network-rx': 'interface.total.if_octets.rx',
        'network-tx': 'interface.total.if_octets.tx',
    }
    for user in users:
        if user.rules:
            with user.lock_n_load():
                for rule_id, rule in user.rules.items():
                    new_metric = new_metrics.get(rule.metric)
                    msg = "%s %s: %s -> %s" % (user.email, rule_id, rule.metric, new_metric)
                    if new_metric:
                        print msg
                        rule.metric = new_metric
                    else:
                        print "ERROR:", msg
                user.save()
