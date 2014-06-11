"""Mist Core Methods

Here is where all the logic exists. All operations are implemented here.
They use model classes defined in mist.core.methods.

Here there should be no references to request, session, http redirects,
mongo, memcache. Request and session are pyramid related and only
referenced in views. Mongo and memcache are persistance related and
only referenced in dal. Here there should only exist pure python
functions operating on objects imported from mist.core.model.

"""


import logging
import requests
import json
import datetime
import urlparse
import math
from time import time
from StringIO import StringIO

import stripe

from mist.core import config
from mist.core.helpers import send_email, log_event, choose_monitor_server
from mist.core.helpers import get_rand_token
from mist.core.helpers import mac_sign, mac_verify
from mist.core.model import Machine, Rule, Plan, Promo, Metric
from mist.core.exceptions import BadRequestError, MethodNotAllowedError
from mist.core.exceptions import NotFoundError, ServiceUnavailableError
from mist.core.exceptions import MonitorServerUnavailableError
from mist.core.exceptions import PaymentRequiredError
from mist.core.exceptions import RequiredParameterMissingError
from mist.core.exceptions import ForbiddenError
from mist.core.exceptions import MachineNotFoundError
from mist.core.exceptions import InternalServerError
from mist.core.exceptions import ConflictError

from mist.io.methods import ssh_command
from mist.io.methods import reboot_machine, destroy_machine
from mist.io.methods import deploy_collectd_command, _undeploy_collectd

from mist.io.shell import Shell

log = logging.getLogger(__name__)


def enable_monitoring(user, backend_id, machine_id,
                      name='', dns_name='', public_ips=None,
                      no_ssh=False, dry=False):
    """Enable monitoring for a machine.

    * Notifies monitor server to enable monitoring for machine.
    * Adds the machine on the monitored machines dict of the backend and adds
      a uuid entry in user2uuid.
    * If not no_ssh, connect to machine via SSH and deploy collectd.

    """

    log.info("%s: Enabling monitoring for machine '%s' in backend '%s'.",
             user.email, machine_id, backend_id)

    _enable_monitoring_prepare(
        user,
        backend_id=backend_id,
        machine_id=machine_id,
        name=name,
        dns_name=dns_name,
        public_ips=public_ips
    )
    machine = user.backends[backend_id].machines[machine_id]

    deploy_kwargs, deploy_cmd = _enable_monitoring_deploy_info(machine.uuid)
    ret_dict = {'deploy_kwargs': deploy_kwargs, 'command': deploy_cmd}

    if dry:
        return ret_dict

    stdout = ""
    if not no_ssh:
        # install collectd to the machine
        stdout = ssh_command(user, backend_id, machine_id,
                             machine.dns_name, deploy_cmd)
    ret_dict['cmd_output'] = stdout

    # attempt to contact monitor server and enable monitoring for the machine
    _enable_monitoring_monitor(user, backend_id, machine_id)

    # since we succesfully added the machine to the monitor server, save to db
    with user.lock_n_load():
        user.backends[backend_id].machines[machine_id].hasMonitoring = True
        user.save()
        log.debug("Updating user %s monitor information in mongo.", user.email)

    log_event(user.email, action='enableMon', backendId=backend_id,
              machineId=machine_id, mode="method_logging")

    return ret_dict


def _enable_monitoring_prepare(user, backend_id, machine_id, name='',
                               dns_name='', public_ips=None):
    """Make all necessary checks and populate all fields in order to proceed
    to enabling monitoring for a machine. Saves the machine in the user object
    with hasMonitoring = False

    """

    log.info("%s: Preparing machine '%s'/'%s' for monitoring.",
             user.email, machine_id, backend_id)

    # check if monitoring already enabled
    if machine_id in user.backends[backend_id].machines:
        machine = user.backends[backend_id].machines[machine_id]
        if machine.hasMonitoring:
            raise BadRequestError("Machine already has monitoring enabled.")

    # check if plan allows to enable monitoring
    plan = user.plans.get_curr_plan()
    if plan is None:
        raise PaymentRequiredError("Please upgrade to a plan to enable monitoring.")
    if plan.has_expired():
        raise PaymentRequiredError("Plan has expired. Please upgrade to a plan "
                             "to enable monitoring.")
    mon_count = user.count_mon_machines()
    if mon_count >= plan.machine_limit:
        log.error("User %s tried to enable monitoring for a machine but "
                  "there are already %d machines with monitoring enabled.",
                  user.email, mon_count)
        raise PaymentRequiredError("Monitoring is limited to %s machines for "
                                   "your plan. Please upgrade your plan."
                                   % mon_count)
        #TODO: redirect to plans page?

    # if machine has an entry, just update it
    if machine_id in user.backends[backend_id].machines:
        machine = user.backends[backend_id].machines[machine_id]
    else:
    # else create the machine object
        machine = Machine()
    if not machine.monitor_server:
        machine.monitor_server = choose_monitor_server()
    if not machine.uuid:
        machine.uuid = get_rand_token(128)
    if not machine.collectd_password:
        machine.collectd_password = get_rand_token(64)
    if dns_name:
        machine.dns_name = dns_name
    if name:
        machine.name = name
    if public_ips:
        machine.public_ips = public_ips
    if not machine.dns_name and machine.public_ips:
        # filter out IPv6 addresses
        ips = filter(lambda ip: ':' not in ip, machine.public_ips)
        if ips:
            machine.dns_name = ips[0]
        else:
            raise RequiredParameterMissingError(
                "Trying to enable monitor but no DNS name or IPv4 "
                "address specified."
            )
    machine.hasMonitoring = False

    # save to db and create an entry in user2uuid
    with user.lock_n_load():
        user.backends[backend_id].machines[machine_id] = machine
        uuid_entry = user.get_uuid_entry()
        if machine.uuid not in uuid_entry.machine_list:
            uuid_entry.machine_list.append(machine.uuid)
            uuid_entry.save()
        user.save()
        log.debug("Updating user %s monitor information in mongo.", user.email)


def _enable_monitoring_monitor(user, backend_id, machine_id):
    """Contact monitor server to enable monitoring for machine.
    It assumes that _enable_monitoring_prepare and deployment of collectd agent
    have already taken place.

    """
    machine = user.backends[backend_id].machines[machine_id]
    # attempt to contact monitor server and enable monitoring for the machine
    payload = {'passwd': machine.collectd_password}
    try:
        uri = "%s/machines/%s" % (machine.monitor_server.uri, machine.uuid)
        ret = requests.put(uri, params=payload)
        if ret.status_code == 200:
            log.info("Added machine to monitor server.")
        elif ret.status_code == 409:
            log.info("Machine already exists in monitor server.")
            # continue since for some reason it didn't exist in our db
            # update: monitor server will no longer return 409
            # and will update the collectd password
        else:
            log.error("enable_monitoring: Monitor server bad response %d:%s",
                      ret.status_code, ret.text)
            raise MonitorServerUnavailableError()
    except:
        raise MonitorServerUnavailableError()


def _enable_monitoring_deploy_info(uuid):
    """Fetch the necessary parts and the complete command needed to deploy
    collectd to a machine. The deploy script is dynamically generated with
    prefilled values. The http url for the deploy script contains the machine's
    uuid, an expiration timestamp and a HMAC tag. """
    # create signed GET deploy_collectd.sh url
    deploy_kwargs = {'uuid': uuid}
    if not mac_sign(deploy_kwargs, mac_format='b64', mac_len=22, expires=3600):
        log.error("Error signing GET deploy_collectd.sh url params")
        raise InternalServerError()
    command = deploy_collectd_command(deploy_kwargs)
    return deploy_kwargs, command


def disable_monitoring(user, backend_id, machine_id, no_ssh=False):
    """Disable monitoring for a machine.

    * Notifies monitor server to disable monitoring for machine.
    * Deletes all rules for machine from db. Rules on monitor server were
      automatically deleted on monitor when disabling monitoring.
    * Unsets the hasMonitoring flag for the machine on db and deletes the uuid
      entry on user2uuid.
    * If not no_ssh connect to machine via SSH and undeploy collectd.

    """

    log.info("%s: Disabling monitoring for machine '%s' in backend '%s'.",
             user.email, machine_id, backend_id)

    # check if machine has monitoring enabled
    machine = user.backends[backend_id].machines[machine_id]
    if not machine.hasMonitoring:
        raise BadRequestError("Machine doesn't appear to have "
                              "monitoring enabled.")

    stdout = ""
    if not no_ssh:
        #if ssh command fails, or not key on machine, do not return with error
        try:
            stdout = _undeploy_collectd(user, backend_id, machine_id, machine.dns_name)
        except:
            pass

    # tell monitor server to no longer monitor this uuid
    try:
        url = "%s/machines/%s" % (machine.monitor_server.uri, machine.uuid)
        ret = requests.delete(url)
        if ret.status_code == 404:
            log.warning("Monitor server couldn't find uuid, continuing..")
        elif ret.status_code != 200:
            log.error("disable_monitoring: Monitor server bad response %d:%s",
                      ret.status_code, ret.text)
            ## raise MonitorServerUnavailableError()
        log.debug("Monitor server good response in disable_monitoring")
    except Exception as exc:
        log.error("Exception %s while asking monitor server in "
                  "disable_monitoring", exc)
        ## raise MonitorServerUnavailableError()

    # since we succesfully disabled in monitor server, update local database
    with user.lock_n_load():
        # delete rules
        for rule_id, rule in user.rules.items():
            if rule.backend == backend_id and rule.machine == machine_id:
                del user.rules[rule_id]
        # update monitoring information
        user.backends[backend_id].machines[machine_id].hasMonitoring = False
        user.save()

    log_event(user.email, action='disableMon', backendId=backend_id,
              machineId=machine_id, mode="method_logging")
    return stdout


def disable_monitoring_backend(user, backend_id, no_ssh=False):
    """Disable monitoring for all machines of specified backend."""
    backend = user.backends[backend_id]
    for machine_id, machine in backend.machines.items():
        if machine.hasMonitoring:
            try:
                disable_monitoring(user, backend_id, machine_id,
                                   no_ssh=no_ssh)
            except Exception as exc:
                log.error("While disabling all monitoring for %s, we got "
                          "error %r. Will continue.", user.email, exc)


def disable_monitoring_all(user, no_ssh=False):
    """Disable monitoring for all machines of all backends."""
    for backend_id in user.backends:
        disable_monitoring_backend(user, backend_id, no_ssh=no_ssh)


def cancel_plan(user):
    if not user.plans:
        raise BadRequestError("user doesn't appear to have any plans.")
    if not user.customerId:
        raise BadRequestError("user doesn't appear to have any paid plans.")
    try:
        cu = stripe.Customer.retrieve(user.customerId)
        cancel = cu.cancel_subscription(at_period_end=True)
        period_end = cancel.get('current_period_end')
        # plan will be cancelled at end of period
        with user.lock_n_load():
            user.plans[-1].expiration = period_end
            user.save()
    except Exception as exc:
        raise ServiceUnavailableError("stripe error: %r" % exc)


def purchase_plan(user, plan_title, promo_code='', card=''):
    if plan_title not in (plan['title'] for plan in config.PLANS):
        raise NotFoundError("Plan '%s' not found." % plan_title)

    # find plan
    for p in config.PLANS:
        if plan_title == p['title']:
            plan = p
            break

    limit = plan['machine_limit']
    mon_count = 0
    for backend in user.backends.values():
        for machine in backend.machines.values():
            if machine.hasMonitoring:
                mon_count += 1
    if mon_count > limit:
        raise MethodNotAllowedError("You have %d monitored machines, but the "
                                    "new plan allows only %d."
                                    % (mon_count, limit))

    no_stripe = False
    promo = None
    if promo_code:
        if promo_code not in user.promo_codes:
            raise ForbiddenError("User doesn't have '%s' promo assigned.",
                                  promo_code)
        promo = Promo()
        promo.get_from_code(promo_code)
        if not promo:
            raise NotFoundError("promo code")
        if not promo.stripe_coupon_id:
            # no stripe only in case of non-stripe promo
            no_stripe = True

    if not no_stripe:
        stripe.api_key = config.STRIPE_SECRET_APIKEY

        # if user doesn't exist in stripe, create him first
        if not user.customerId:
            log.info("Creating user %s in stripe.", user.email)
            customer = stripe.Customer.create(
                description = user.email,
                email = user.email
            )
            with user.lock_n_load():
                user.customerId = customer.id
                user.save()
        # retrieve user and update subscription
        subscription = {'plan': plan_title}
        if card:
            subscription['card'] = card
        if promo:
            subscription['coupon'] = promo.stripe_coupon_id
        customer = stripe.Customer.retrieve(user.customerId)
        customer.update_subscription(**subscription)
        customer = stripe.Customer.retrieve(user.customerId)
        with user.lock_n_load():
            user.card = customer['cards']['data'][0]['last4']
            user.save()

    with user.lock_n_load():
        # expire previous plan, if it exists
        if user.plans:
            user.plans[-1].expiration = time()
        # create and append new plan
        new_plan = Plan()
        new_plan.title = plan['title']
        new_plan.machine_limit = plan['machine_limit']
        new_plan.started = time()
        if no_stripe:
            # 100% discount non-stripe promo
            new_plan.expiration = time() + promo.duration * 24 * 60 * 60
        if promo:
            new_plan.promo_code = promo.code
            user.promo_codes.remove(promo.code)
        user.plans.append(new_plan)
        user.save()


def add_card(user, card):
    """Add a credit card to a user's account in stripe."""
    stripe.api_key = config.STRIPE_SECRET_APIKEY
    if user.customerId:
        customer = stripe.Customer.retrieve(user.customerId)
        customer.card = card
        customer.save()
        card_last4 = customer['cards']['data'][0]['last4']
        with user.lock_n_load():
            user.card = card_last4
            user.save()
        log.info("Updated credit card (%s) for %s.", user.card, user.email)
    else:
        raise BadRequestError("User doesn't have a customer id set.")


def _decorate_monitor_metric(user, mon_metric, metric_id):
    if not metric_id in user.metrics:
        log.warning("decorate_metric: metric_id %s not found", metric_id)
        return mon_metric
    metric = user.metrics[metric_id]
    if metric.name:
        mon_metric['name'] = metric.name
    if metric.unit:
        mon_metric['unit'] = metric.unit
    mon_metric['priority'] = -100
    mon_metric['metric_id'] = metric_id
    return mon_metric


def get_stats(user, backend_id, machine_id, start='', stop='', step=''):
    """Get all monitor data for this machine

    We contact the monitor server to get all collected data for a certain
    machine. We send tha data to the client to draw them (js).

    """
    machine = user.backends[backend_id].machines[machine_id]
    if not machine.hasMonitoring:
        raise MethodNotAllowedError("Machine doesn't have monitoring enabled.")
    if not machine.monitor_server:
        raise NotFoundError("Monitor server not found.")

    #FIXME
    builtin_metrics = [
        'load.shortterm',
        'memory.nonfree_percent',
        'interface.total.if_octets.rx',
        'interface.total.if_octets.tx',
        'disk.total.disk_octets.write',
        'disk.total.disk_octets.read',
        'cpu.total.nonidle',
    ]
    custom_metrics = {user.metrics[metric_id].target: metric_id
                      for metric_id in machine.metrics
                      if metric_id in user.metrics}
    metrics = builtin_metrics + custom_metrics.keys()
    params = [('metric', metric) for metric in metrics]
    params += [('start', start), ('stop', stop), ('step', step)]
    uri = "%s/machines/%s/stats" % (machine.monitor_server.uri, machine.uuid)
    try:
        resp = requests.get(uri, params=params, timeout=8)
    except Exception as exc:
        log.error("Error getting stats: %r", exc)
        raise ServiceUnavailableError()
    if resp.status_code != 200:
        log.error("Error getting stats: %d: %s",
                  resp.status_code, resp.text)
        raise ServiceUnavailableError()
    data = resp.json()

    for item in data:
        target = item['alias']
        if target in custom_metrics:
            _decorate_monitor_metric(user, item, custom_metrics[target])
        else:
            item['metric_id'] = None
    return data


def find_metrics(user, backend_id, machine_id):
    machine = user.backends[backend_id].machines[machine_id]
    if not machine.hasMonitoring:
        raise ForbiddenError("Machine doesn't have monitoring enabled.")
    if not machine.monitor_server:
        raise NotFoundError("Monitor server not found.")
    url = "%s/machines/%s/metrics" % (machine.monitor_server.uri, machine.uuid)
    try:
        resp = requests.get(url)
    except Exception as exc:
        log.error("Exception finding metrics: %r", exc)
        raise ServiceUnavailableError()
    if not resp.ok:
        log.error("Got error from monitor server: %s", resp.text)
        raise ServiceUnavailableError()
    metrics = resp.json()

    all_custom_metrics = {metric.target: metric_id
                          for metric_id, metric in user.metrics.items()}
    custom_metrics = {user.metrics[metric_id].target: metric_id
                      for metric_id in machine.metrics
                      if metric_id in user.metrics}
    for item in metrics:
        target = item['alias']
        metric_id = custom_metrics.get(target) or all_custom_metrics.get(target)
        if metric_id:
            _decorate_monitor_metric(user, item, metric_id)
        if target in custom_metrics:
            _decorate_monitor_metric(user, item, custom_metrics[target])
            del custom_metrics[target]
        elif target in all_custom_metrics:
            _decorate_monitor_metric(user, item, all_custom_metrics[target])
        else:
            item['metric_id'] = None

    # complex custom metrics won't appear unless manually added
    for target in custom_metrics:
        metric = user.metrics[custom_metrics[target]]
        log.warning("find_metrics manually adding complex custom metrics!")
        if "%(head)s" in target:
            metrics.append({
                'target': metric.target,
                'name': metric.name or metric.target,
                'unit': metric.unit,
                'alias': metric.target,
                'max_value': None,
                'min_value': None,
                'priority': -100,
                'metric_id': metric_id,
            })

    return metrics


def add_metric(user, target, name="", unit="", backend_id="", machine_id=""):

    if target.rfind("%(head)s.") == 0:
        target = target[9:]

    with user.lock_n_load():
        if user.metrics.id_from_target(target):
            raise ConflictError("Metric for this target already exists")
        metric_id = get_rand_token(32)
        metric = Metric()
        metric.name = name
        metric.target = target
        metric.unit = unit
        if backend_id in user.backends:
            if machine_id in user.backends[backend_id].machines:
                machine = user.backends[backend_id].machines[machine_id]
                machine.metrics.append(metric_id)
        user.metrics[metric_id] = metric
        user.save()
    return metric_id


def update_metric(user, metric_id, name=None, unit=None):
    if name is None and unit is None:
        return
    with user.lock_n_load():
        if metric_id not in user.metrics:
            raise NotFoundError("Invalid metric_id")
        metric = user.metrics[metric_id]
        if name is not None:
            metric.name = name
        if unit is not None:
            metric.unit = unit
        user.save()


def assoc_metric(user, metric_id, backend_id, machine_id):
    with user.lock_n_load():
        machine = user.backends[backend_id].machines[machine_id]
        if not machine.hasMonitoring:
            raise ForbiddenError("Machine doesn't have monitoring enabled")
        if metric_id not in user.metrics:
            raise NotFoundError("Invalid metric_id")
        if metric_id not in machine.metrics:
            machine.metrics.append(metric_id)
        user.save()


def disassoc_metric(user, metric_id, backend_id, machine_id):
    with user.lock_n_load():
        machine = user.backends[backend_id].machines[machine_id]
        if not machine.hasMonitoring:
            raise ForbiddenError("Machine doesn't have monitoring enabled")
        if metric_id not in user.metrics:
            raise NotFoundError("Invalid metric_id")
        if metric_id not in machine.metrics:
            raise NotFoundError("Metric isn't associated with this machine")
        metric = user.metrics[metric_id]
        for rule_id, rule in user.rules.items():
            if rule.backend == backend_id and rule.machine == machine_id:
                if rule.metric == metric_id:
                    delete_rule(user, rule_id)
        machine.metrics.remove(metric_id)
        user.save()


## def remove_metric(user, metric_id):
    ## with user.lock_n_load():
        ## if metric_id not in user.metrics:
            ## raise NotFoundError("Invalid metric_id")
        ## metric = user.metrics[metric_id]
        ## for rule_id, rule in user.rules.items():
            ## if rule.metric == metric_id:
                ## delete_rule(user, rule_id)
        ## for backend_id, backend in user.backends.items():
            ## for machine_id, machine in backend.machines.items():
                ## if metric_id in machine.metrics:
                    ## machine.metrics.remove(metric_id)
        ## del user.metrics[metric_id]
        ## user.save()


def deploy_plugin(user, backend_id, machine_id,
                  target, plugin_type, read_function,
                  name=None, unit=None):

    # Sanity checks
    machine = user.backends[backend_id].machines[machine_id]
    if not machine.hasMonitoring:
        raise ForbiddenError("Machine doesn't have monitoring enabled.")
    lc = [chr(ord('a') + i) for i in range(26)]
    nums = list('0123456789')
    chars = lc + nums + ['_', '.']
    for c in target:
        if c not in chars:
            raise BadRequestError("Invalid target '%s'. Target can only "
                                  "lower case chars, numeric digits, "
                                  "underscores and dots" % target)
    if target.startswith('.') or target.endswith('.'):
        raise BadRequestError("Invalid target '%s'. Target can't start or end "
                              "with a period." % target)
    if plugin_type not in ('gauge', 'derivative'):
        raise BadRequestError("Invalid plugin_type '%s'. Must be 'gauge' or "
                              "'derivative'." % plugin_type)
    plugin_id = target.replace('.', '_')

    # Iniatilize SSH connection
    shell = Shell(machine.dns_name)
    key_id, ssh_user = shell.autoconfigure(user, backend_id, machine_id)

    # TODO: test read function

    # Generate plugin script
    plugin = """# Generated by mist.io web ui

import collectd

%(read_function)s

def read_callback():
    vl = collectd.Values(type="%(type)s")
    vl.plugin = "python-webui"
    vl.plugin_instance = "%(plugin_instance)s"
    vl.dispatch(values=[read()])

collectd.register_read(read_callback)
""" % {'read_function': read_function,
       'type': plugin_type,
       'plugin_instance': target}

    sftp = shell.ssh.open_sftp()
    sftp.putfo(StringIO(plugin), "/tmp/%s.py" % plugin_id)
    stdout = shell.command(
        "cd /opt/mistio-collectd/; "
        "$(command -v sudo) mkdir -p python-webui; "
        "$(command -v sudo) mv /tmp/%s.py python-webui/; "
        "$(command -v sudo) chown -R root python-webui; " % plugin_id
    )

    # Prepare collectd.conf
    script = """
sudo=$(command -v sudo)
cd /opt/mistio-collectd/
$sudo mkdir -p python-webui/conf

if ! grep '^Include.*python-webui' collectd.conf; then
    echo "Adding Include line in collectd.conf for python-webui/include.conf"
    $sudo su -c 'echo Include \\"/opt/mistio-collectd/python-webui/include.conf\\" >> collectd.conf'
else
    echo "python-webui/include.conf is already included in collectd.conf"
fi
if [ ! -f python-webui/include.conf ]; then
    echo "Generating python-webui/include.conf"
    $sudo su -c 'echo -e "<LoadPlugin python>\n    Globals true\n</LoadPlugin>\n" > python-webui/include.conf'
else
    echo "python-webui/include.conf already exists, continuing"
fi

echo "Generating config file for plugin"
$sudo su -c 'echo -e "<Plugin python>\n    ModulePath \\"/opt/mistio-collectd/python-webui/\\"\n    LogTraces true\n    Interactive false\n    Import %(plugin_id)s\n</Plugin>\n" > python-webui/conf/%(plugin_id)s.conf'
echo "Adding Include line for plugin conf in python-webui/include.conf"
if ! grep '^Include.*%(plugin_id)s' python-webui/include.conf; then
    $sudo su -c 'echo Include \\"/opt/mistio-collectd/python-webui/conf/%(plugin_id)s.conf\\" >> python-webui/include.conf'
fi
echo "Restarting collectd"
$sudo /opt/mistio-collectd/collectd.sh restart
""" % {'plugin_id': plugin_id}

    print script

    for line in shell.command_stream(script):
        print line
        stdout += line

    shell.disconnect()

    # Add custom metric in the db
    parts = ["python-webui"]  # strip duplicates (bucky also does this)
    for part in target.split("."):
        if part != parts[-1]:
            parts.append(part)
    target = ".".join(parts)
    metric_id = user.metrics.id_from_target(target)
    if not metric_id:
        metric_id = add_metric(user, target, name=name, unit=unit,
                               backend_id=backend_id, machine_id=machine_id)
    else:
        assoc_metric(user, metric_id, backend_id, machine_id)

    return {'stdout': stdout, 'metric_id': metric_id}


def get_loadavg(user, backend_id, machine_id, start='', stop=''):
    """Get the loadavg png displayed in the machines list view."""
    machine = user.backends[backend_id].machines[machine_id]
    if not machine.hasMonitoring:
        raise MethodNotAllowedError("Machine doesn't have monitoring enabled.")
    if not machine.monitor_server:
        raise NotFoundError("Monitor server not found.")

    uri = "%s/machines/%s/loadavg" % (machine.monitor_server.uri, machine.uuid)
    args = []
    if start:
        args.append("start=%s" % start)
    if stop:
        args.append("stop=%s" % stop)
    args = '&'.join(args)
    if args:
        uri += "?%s" % args
    try:
        ret = requests.get(uri, timeout=8)
        headers = {'Content-type': 'image/png', 'Accept': '*/*'}
        ret = requests.get(str(ret.json()), headers=headers)
        return ret.content
    except Exception as exc:
        log.error("Load average png not found: %s", exc)
        raise ServiceUnavailableError()


def _alert_action(user, rule_id, value, triggered, timestamp,
                 backend_id='', machine_id='', action=''):
    """Notify user that alert was triggered.

    params:
        user: The user object of the user whose alert is being triggered.
        rule_id: The id of the rule triggered. None if it's a dummy rule.
        value: The current value of the rules metric. None if no data alert.
        backend_id, machine_id: Required iff rule_id is None.
        action: Optional, will override the action string sent by email
        trigger: Not sure what this is, but it sure is required.
    """

    if rule_id:
        # not a nodata rule
        rule = user.rules[rule_id]
        backend_id = rule.backend
        machine_id = rule.machine
    machine = user.backends[backend_id].machines[machine_id]

    if value is None:
        # no data alert
        condition = "Monitoring data unavailable"
        label = "Monitoring data"
        fval = "unavailable"
    else:
        # regular alert
        if not action:
            action = rule.action
        if rule.metric in config.BUILTIN_METRICS:
            metric = Metric(config.BUILTIN_METRICS[rule.metric])
        elif rule.metric in user.metrics:
            metric = user.metrics[rule.metric]
        else:
            raise BadRequestError("Metric '%s' is not a builtin rule metric, "
                                  "nor defined in user.metrics." % rule.metric)
        label = metric.name
        fval = metric.format_value(value)
        if rule.operator == 'lt':
            operator = "less than"
        elif rule.operator == 'gt':
            operator = "greater than"
        else:
            operator = rule.operator
        fthresh = metric.format_value(rule.value)
        condition = "%s %s %s for %s secs" % (metric.name, operator,
                                              fthresh, rule.time_to_wait)

    state = "WARNING" if triggered else "OK"
    # calculate nice host label
    ips = ", ".join(machine.public_ips)
    hostname = machine.dns_name if machine.dns_name != 'n/a' else ''
    if not hostname:
        host = ips
    else:
        host = "%s (%s)" % (hostname, ips)

    # calculate current time in human readable format
    local_time = datetime.datetime.now().strftime('%a, %d %b %Y %H:%M:%S')
    local_time = "%s PDT (UTC-7)" % local_time

    # calculate time ago in human readable format
    secs = abs(int(time() - timestamp))
    mins, secs = divmod(secs, 60)
    hours, mins = divmod(mins, 60)
    time_ago = ""
    if hours:
        time_ago += "%dh" % hours
    if mins:
        time_ago += "%dm" % mins
    if secs:
        time_ago += "%ds" % secs
    if time_ago:
        time_ago += " ago"
    else:
        time_ago = "just now"

    machine_link = "%s/#/machines/%s" % (config.CORE_URI, machine_id)

    # construct email
    sender = 'alert@mist.io'
    subject = "[mist.io] *** %s *** from %s: %s" % (state,
                                                    machine.name,
                                                    label)
    body = config.ALERT_EMAIL_BODY % (machine.name,
                                      host,
                                      condition,
                                      state,
                                      action,
                                      local_time,
                                      state,
                                      label,
                                      fval,
                                      time_ago,
                                      machine_link)

    return send_email(subject, body, user.email, sender,
                      bcc=config.EMAIL_ALERTS_BCC)


def _nodata_action(user, backend_id, machine_id, triggered,
                   notification_level, timestamp):
    """This is called when a nodata rule is triggered or when there is no data
    for a user defined rule."""
    NOTIFICATION_THRESHOLD = 10  # 24 hours
    if triggered and notification_level == NOTIFICATION_THRESHOLD:
        disable_monitoring(user, backend_id, machine_id, no_ssh=True)
        action = "Disable monitoring"
    else:
        action = "Alert"

    _alert_action(
        user,
        rule_id=None,
        value=None,
        triggered=triggered,
        timestamp=timestamp,
        backend_id=backend_id,
        machine_id=machine_id,
        action=action
    )


def rule_triggered(user, backend_id, machine_id, rule_id,
                   value, triggered, timestamp, notification_level):
    machine = user.backends[backend_id].machines[machine_id]
    if not machine.hasMonitoring:
        raise NotFoundError("Machine doesn't have monitoring enabled.")
    # Check for nodata alerts
    if rule_id == "nodata":
        if triggered:
            log.info("NoData rule triggered for user %s.", user.email)
        else:
            log.info("NoData rule: back to normal")
        return _nodata_action(user, backend_id, machine_id, triggered,
                              notification_level, timestamp)
    if rule_id not in user.rules:
        raise NotFoundError("Rule '%s'." % rule_id)

    # Process alert
    rule = user.rules[rule_id]
    if rule.action == 'alert':
        _alert_action(user, rule_id, value, triggered, timestamp)
    elif rule.action == 'command':
        log.info("Executing command '%s' for machine with uuid '%s' for user "
                 "%s", rule.command, machine.uuid, user.email)
        action = "Command: '%s'" % rule.command
        if triggered:
            if notification_level == 0:
                try:
                    output = ssh_command(user, backend_id, machine_id,
                                         machine.public_ips[0], rule.command)
                    action += "\nOutput: %s" % output
                except:
                    raise InternalServerError("Could not execute command.")
                    action += " Error: couldn't execute command."
            else:
                action += " -- Reminder %d" % (notification_level)
        _alert_action(user, rule_id, value, triggered, timestamp, action=action)
    elif rule.action == 'reboot':
        if triggered:
            if notification_level == 0:
                log.info("Rebooting machine with uuid '%s' for user '%s'.",
                         machine.uuid, user.email)
                try:
                    reboot_machine(user, rule.backend, rule.machine)
                except Exception as exc:
                    log.error("Error %r rebooting machine with uuid '%s' for user "
                              "'%s'.", exc, machine.uuid, user.email)
                    raise InternalServerError()
                action = rule.action
            else:
                action = "%s -- Reminder %d" % (rule.action,
                                                notification_level)
            _alert_action(user, rule_id, value, triggered,
                          timestamp, action=action)
    elif rule.action == 'destroy':
        if triggered:
            if notification_level == 0:
                log.info("Destroying machine with uuid '%s' for user '%s'.",
                         machine.uuid, user.email)
                try:
                    destroy_machine(user, rule.backend, rule.machine)
                except Exception as exc:
                    log.error("Error %r rebooting machine with uuid '%s' for "
                              "user '%s'.", exc, machine.uuid, user.email)
                    raise InternalServerError()
                _alert_action(user, rule_id, value, triggered, timestamp)
            else:
                log.error("We still get triggered to destroy!!!")
                raise MachineNotFoundError()
    else:
        log.error("Invalid rule action: '%s'.", rule.action)
        raise BadRequestError("Invalid rule action: '%s'." % rule.action)


def delete_rule(user, rule_id):
    """Delete a rule."""
    rule = user.rules[rule_id]
    machine = user.backends[rule.backend].machines[rule.machine]

    # Remove from monitor server.
    uri = "%s/machines/%s/rules/%s" % \
        (machine.monitor_server.uri, machine.uuid, rule_id)
    req = requests.delete(uri)
    # TODO: check response?

    # Delete rule from local mongo
    with user.lock_n_load():
        del user.rules[rule_id]
        user.save()


def add_rule(user, backend_id, machine_id, metric_id, operator, value, action,
             command=''):
    """Create a new rule."""
    machine = user.backends[backend_id].machines[machine_id]
    if metric_id not in config.BUILTIN_METRICS and \
       metric_id not in user.metrics:
        raise BadRequestError("Metric '%s' is not a builtin rule metric, "
                              "nor defined in user.metrics." % metric_id)
    rule_id = 'rule%d' % user.rule_counter
    # update rule locally
    rule = Rule()
    rule.backend = backend_id
    rule.machine = machine_id
    rule.rule_id = rule_id
    rule.metric = metric_id
    rule.operator = operator
    rule.value = value
    rule.command = command
    rule.action = action
    with user.lock_n_load():
        user.rules[rule_id] = rule
        user.rule_counter += 1
        _push_rule(user, rule_id)
        user.save()
    return rule_id


def update_rule(user, rule_id, metric_id='', operator='', value='',
                action='', command=''):
    """Update an existing rule."""
    if metric_id and metric_id not in config.BUILTIN_METRICS and \
       metric_id not in user.metrics:
        raise BadRequestError("Metric '%s' is not a builtin rule metric, "
                              "nor defined in user.metrics." % metric_id)
    with user.lock_n_load():
        if metric_id:
            user.rules[rule_id].metric = metric_id
        if operator:
            user.rules[rule_id].operator = operator
        if value:
            user.rules[rule_id].value = value
        if action:
            user.rules[rule_id].action = action
        if command:
            user.rules[rule_id].command = command
        _push_rule(user, rule_id)
        user.save()
    return rule_id


def _push_rule(user, rule_id):
    """Push a rule to the monitor server.

    This is called whenever updating or adding a new rule.
    """
    rule = user.rules[rule_id]
    machine = user.backends[rule.backend].machines[rule.machine]
    if rule.metric in config.BUILTIN_METRICS:
        metric = Metric(config.BUILTIN_METRICS[rule.metric])
    elif rule.metric in user.metrics:
        metric = user.metrics[rule.metric]
    else:
        raise BadRequestError("Metric '%s' is not a builtin rule metric, "
                              "nor defined in user.metrics." % rule.metric)
    payload = {
        'metric': metric.target,
        'operator': rule.operator,
        'value': rule.value,
        'reminder_list': [],  # not yet implemented
    }
    json_data = json.dumps(payload)
    headers = {'Content-type': 'application/json', 'Accept': 'text/plain'}
    uri = "%s/machines/%s/rules/%s" % \
        (machine.monitor_server.uri, machine.uuid, rule_id)
    log.debug("Push rule '%s' payload is '%s'", rule_id, payload)
    req = requests.put(uri, headers=headers, data=json_data)
    # TODO: check response


def add_promo(code, discount, plans=['Startup', 'Basic'], max_users=0,
              duration=30, expiration=0,
              use_stripe=None, send_to_purchase=False):
    """Add a new promo

    code: the promo's title. will become uppercase, spaces removed
    discount: int in [1, 100], discount as percentage.
    max_users: maximum number of users that can user the promo. 0 means inf
    duration: promo's duration in days. will be rounded to months if stripe
    expiration: promo's expiration timestamp. 0 means it doesn't expire.
    stripe: whether this will correspond to a stripe coupon or not.
            has to be true if discount < 100
            if None, it defaults to True for discount != 100, else False
    send_to_purchase: redirect user to buy plan with promo.
                      promo must be stripe compatible and.
                      used for register url's with promo tokens
                      defaults to False

    """

    if discount != 100:
        if use_stripe is None:
            use_stripe = True
        if not use_stripe:
            raise BadRequestError("Can't create non-stripe promo "
                                  "for discount < 100%")
    if not use_stripe and send_to_purchase:
        raise BadRequestError("send_to_purchase supposes stripe promo.")
    if expiration and expiration < time():
        raise BadRequestError("Invalid expiration date")

    if use_stripe:
        duration = int(math.ceil(float(duration)/31) * 30)

    promo = Promo()
    promo.code = code.replace(' ', '').upper()
    promo.expiration = expiration
    promo.duration = duration
    promo.plans = plans
    promo.discount = discount
    promo.max_users = max_users
    promo.url_token = get_rand_token(64)

    if use_stripe:
        promo.duration = int(math.ceil(float(duration)/31) * 30)
        promo.stripe_coupon_id = promo.code
        if send_to_purchase:
            promo.send_to_purchase = True

        stripe.api_key = config.STRIPE_SECRET_APIKEY
        coupon = {
            'id': promo.code,
            'duration': 'repeating',
            'duration_in_months': promo.duration,
            'percent_off': promo.discount,
            #'redeem_by': promo.expiration,
        }
        if promo.max_users:
            coupon['max_redemptions'] = promo.max_users
        ret = stripe.Coupon.create(**coupon)
        log.error('stripe create coupon %s', ret)
        # TODO: check all went well

    promo.create()
    return promo


def assign_promo(user, promo_code='', promo_token='', force=False):
    """Assign a promo to some user.

    If user has already been assigned the promo, it won't be readded, unless
    force is true.

    """
    if not promo_code and not promo_token:
        raise RequiredParameterMissingError("promo_code or promo_token")
    promo = Promo()
    if promo_code:
        promo.get_from_code(promo_code)
    else:
        promo.get_from_token(promo_token)
    if not promo:
        raise NotFoundError("promo")
    if user.email in promo.users and not force:
        raise ForbiddenError("user has already been assigned the promo.")
    with user.lock_n_load():
        user.promo_codes.append(promo.code)
        user.save()
    promo.users.append(user.email)
    promo.save()
