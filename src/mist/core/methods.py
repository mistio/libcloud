"""Mist Core Methods

Here is where all the logic exists. All operations are implemented here.
They use model classes defined in mist.core.methods.

Here there should be no references to request, session, http redirects,
mongo, memcache. Request and session are pyramid related and only
referenced in views. Mongo and memcache are persistance related and
only referenced in dal. Here there should only exist pure python
functions operating on objects imported from mist.core.model.

"""

import re
import uuid
import json
import datetime
import requests

from time import time

import stripe
import mongoengine as me

from mongoengine import Q
from mongoengine import ValidationError
from mongoengine import NotUniqueError
from mongoengine import OperationError

from celery.schedules import crontab_parser

import yaml
from yaml.parser import ParserError as YamlParserError
from yaml.scanner import ScannerError as YamlScannerError

from mist.core import config
from mist.core.helpers import log_event, get_log_events
from mist.core.helpers import choose_monitor_server
from mist.core.helpers import curr_plan_as_dict
from mist.core.helpers import get_subscription_history
from mist.core.helpers import get_all_user_plan_info

from urlparse import urlparse

# from mist.core.model import Machine, Rule, Plan, Promo, Metric
from mist.core.user.models import Rule, Plan, Promo, Metric, User, Organization, MemberInvitation
from mist.core.cloud.models import Machine, Cloud, InstallationStatus
from mist.core.script.models import Script
from mist.core.keypair.models import Keypair
from mist.core.orchestration.models import Template, Stack
from mist.core.tag.models import Tag

from mist.core.auth.models import get_secure_rand_token

from mist.core.exceptions import BadRequestError, MethodNotAllowedError
from mist.core.exceptions import NotFoundError, ServiceUnavailableError
from mist.core.exceptions import MonitorServerUnavailableError
from mist.core.exceptions import PaymentRequiredError
from mist.core.exceptions import RequiredParameterMissingError
from mist.core.exceptions import ForbiddenError
from mist.core.exceptions import MachineNotFoundError
from mist.core.exceptions import InternalServerError
from mist.core.exceptions import ConflictError
from mist.core.exceptions import ScriptNotFoundError
from mist.core.exceptions import ScriptNameExistsError
from mist.core.exceptions import CronjobNameExistsError
from mist.core.exceptions import CronjobOperationError
from mist.core.exceptions import PeriodicTaskAuthorizationFailure
from mist.core.exceptions import PeriodicTaskNotFound
from mist.core.exceptions import ScriptFormatError
from mist.core.exceptions import InvalidCron
from mist.core.exceptions import PolicyUnauthorizedError

from mist.io.methods import list_keys
from mist.io.methods import list_clouds
from mist.io.methods import list_machines
from mist.io.methods import ssh_command
from mist.io.methods import reboot_machine
from mist.io.methods import destroy_machine
from mist.io.methods import set_machine_tags as io_set_machine_tags
from mist.io.methods import deploy_python_plugin
from mist.io.methods import get_deploy_collectd_command_unix
from mist.io.methods import get_deploy_collectd_command_windows
from mist.io.methods import get_deploy_collectd_command_coreos
from mist.io.methods import notify_admin
from mist.io.methods import delete_cloud

from mist.io.helpers import trigger_session_update

import mist.core.tasks
import mist.io.tasks

from mist.io.exceptions import BadRequestError
from mist.core.cronjobs.models import UserPeriodicTask

from mongoengine import DoesNotExist

import logging
logging.basicConfig(level=config.PY_LOG_LEVEL,
                    format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)
log = logging.getLogger(__name__)
stripe.api_key = config.STRIPE_SECRET_APIKEY


def enable_monitoring(user, cloud_id, machine_id,name='', dns_name='',
                      public_ips=None, private_ips=None, no_ssh=False,
                      dry=False, job_id='', plugins=None, deploy_async=True):
    """Enable monitoring for a machine.

    * Notifies monitor server to enable monitoring for machine.
    * Adds the machine on the monitored machines dict of the cloud and adds
      a uuid entry in user2uuid.
    * If not no_ssh, connect to machine via SSH and deploy collectd.

    """

    log.info("%s: Enabling monitoring for machine '%s' in cloud '%s'.",
             user.id, machine_id, cloud_id)

    extra_vars = _enable_monitoring_prepare(
        user,
        cloud_id=cloud_id,
        machine_id=machine_id,
        name=name,
        dns_name=dns_name,
        public_ips=public_ips,
        private_ips=private_ips
    )

    unix_command = get_deploy_collectd_command_unix(
        **extra_vars
    )
    windows_command = get_deploy_collectd_command_windows(
        **extra_vars
    )
    coreos_command = get_deploy_collectd_command_coreos(
        **extra_vars
    )

    ret_dict = {'extra_vars': extra_vars,
                'command': unix_command,  # for backwards compatibility
                'unix_command': unix_command,
                'windows_command': windows_command,
                'coreos_command': coreos_command}

    if dry:
        return ret_dict


    """
    machine = user.clouds_dict.get
    """
    try:
        cloud = Cloud.objects.get(owner=user, id=cloud_id)
    except Cloud.DoesNotExist:
        raise NotFoundError('Cloud does not exist')

    machine = Machine.objects.get(cloud=cloud, machine_id=machine_id)
    # reset installation status field
    machine.installation_status = InstallationStatus()
    machine.installation_status.started_at = time()
    machine.installation_status.state = 'preparing'
    machine.installation_status.manual = no_ssh
    machine.hasMonitoring = True
    machine.save()
    trigger_session_update(user, ['monitoring'])

    # attempt to contact monitor server and enable monitoring for the machine
    try:
        _enable_monitoring_monitor(user, cloud_id, machine_id)
    except Exception as exc:

        machine.installation_status.state = 'failed'
        machine.installation_status.error_msg = repr(exc)
        machine.installation_status.finished_at = time()
        machine.hasMonitoring = False
        machine.save()
        trigger_session_update(user, ['monitoring'])
        raise

    if no_ssh:
        machine.installation_status.state = 'installing'
    else:
        machine.installation_status.state = 'pending'
    machine.save()
    trigger_session_update(user, ['monitoring'])

    if not no_ssh:
        # install collectd to the machine
        deploy = mist.core.tasks.deploy_collectd
        if deploy_async:
            deploy = deploy.delay
        deploy(
            user.id, cloud_id, machine_id, extra_vars, job_id=job_id,
            plugins=plugins,
        )

    return ret_dict


def _enable_monitoring_prepare(user, cloud_id, machine_id, name='',
                               dns_name='', public_ips=None, private_ips=None):
    """Make all necessary checks and populate all fields in order to proceed
    to enabling monitoring for a machine. Saves the machine in the user object
    with hasMonitoring = False

    """

    log.info("%s: Preparing machine '%s'/'%s' for monitoring.",
             user.id, machine_id, cloud_id)

    # check if monitoring already enabled
    cloud = Cloud.objects.get(owner=user, id=cloud_id)
    machine = Machine.objects(cloud=cloud, machine_id=machine_id).first()
    if machine and machine.hasMonitoring:
        raise BadRequestError("Machine already has monitoring enabled.")

    # check if plan allows to enable monitoring
    plan = user.plans[-1] if user.plans else None
    mon_count = user.count_mon_machines()
    if plan is None and mon_count:
        raise PaymentRequiredError("Please upgrade to a plan to enable"
                                   " monitoring.")
    if plan and plan.has_expired() and mon_count:
        raise PaymentRequiredError("Plan has expired. Please upgrade to a plan"
                                   " to enable monitoring.")
    if plan and mon_count >= plan.machine_limit:
        log.error("User %s tried to enable monitoring for a machine but "
                  "there are already %d machines with monitoring enabled.",
                  user.id, mon_count)
        raise PaymentRequiredError("Monitoring is limited to %s machines for "
                                   "your plan. Please upgrade your plan."
                                   % mon_count)
        # TODO: redirect to plans page?

    # if machine has an entry, just update it
    # else create the machine object
    if not machine:
        machine = Machine(cloud=cloud, machine_id=machine_id)

    if not machine.monitor_server:
        machine.monitor_server = config.MONITOR_URI
    if not machine.collectd_password:
        machine.collectd_password = get_secure_rand_token(16)
    if dns_name:
        machine.dns_name = dns_name  # no DNS name in case of private host
    if name:
        machine.name = name
    if public_ips:
        machine.public_ips = public_ips
    if private_ips:
        machine.private_ips = private_ips
    if not machine.dns_name and (machine.public_ips or machine.private_ips):
        # filter out IPv6 addresses
        ips = filter(lambda ip: ':' not in ip, machine.public_ips)
        if not ips:
            ips = filter(lambda ip: ':' not in ip, machine.private_ips)
            if not ips:
                raise RequiredParameterMissingError(
                    'Trying to enable monitor, but neither public nor private '
                    'IPv4 address specified.'
                )
        else:
            machine.dns_name = ips[0]
    machine.hasMonitoring = False
    machine.save()
    log.debug("Updating user %s monitor information in mongo.", user.id)
    return {
        'uuid': machine.id,
        'password': machine.collectd_password,
        'monitor': config.COLLECTD_HOST,
        'port': config.COLLECTD_PORT if hasattr(config, 'COLLECTD_PORT') else 25826,
    }


def _enable_monitoring_monitor(user, cloud_id, machine_id):
    """Contact monitor server to enable monitoring for machine.
    It assumes that _enable_monitoring_prepare and deployment of collectd agent
    have already taken place.

    """
    cloud = Cloud.objects.get(owner=user, id=cloud_id)
    machine = Machine.objects.get(cloud=cloud, machine_id=machine_id)

    # attempt to contact monitor server and enable monitoring for the machine
    payload = {'passwd': machine.collectd_password}
    try:
        uri = "%s/machines/%s" % (machine.monitor_server, machine.id)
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


def get_metrics_as_dict(owner):
    return {metric.metric_id: {'name': metric.name, 'unit': metric.unit}
            for metric in Metric.objects(owner=owner)}


def check_monitoring(user):
    """ Return the machines with monitoring enabled, the rules and the user
    details
    """
    custom_metrics = get_metrics_as_dict(user)
    for metric in custom_metrics.values():
        metric['machines'] = []
    monitored_machines = []
    monitored_machines_2 = {}
    clouds = Cloud.objects(owner=user)
    machines = Machine.objects(cloud__in=clouds, hasMonitoring=True)
    for machine in machines:
        if machine.hasMonitoring:
            monitored_machines.append([machine.cloud.id, machine.machine_id])
            monitored_machines_2[machine.id] = {
                'cloud_id': machine.cloud.id,
                'machine_id': machine.machine_id,
                'installation_status': machine.installation_status.as_dict(),
            }
            for metric_id in machine.metrics:
                if metric_id in custom_metrics:
                    machines = custom_metrics[metric_id]['machines']
                    machines.append((machine.cloud.id, machine.machine_id))

    # i don't like this hack but we need this for db refs
    rules = {}
    for rule_id in user.rules:
        if not isinstance(user.rules[rule_id], Rule):
            del user.rules[rule_id]
        else:
            rules[rule_id] = user.rules[rule_id].as_dict()
    user.save()
    ret = {
        'current_plan': curr_plan_as_dict(user),
        'machines': monitored_machines,
        'monitored_machines': monitored_machines_2,
        'rules': rules,
        'builtin_metrics': config.BUILTIN_METRICS,
        'custom_metrics': custom_metrics,
        'alerts_email': user.alerts_email
    }
    for key in ('rules', 'builtin_metrics', 'custom_metrics'):
        for id in ret[key]:
            ret[key][id]['id'] = id
    return ret


def show_monitoring_details(user, cloud_id, machine_id):
    """ Return a dict with monitoring rules for this machine
        plus monitoring command
    """
    machine = Machine.objects.get(machine_id=machine_id)

    rules = {}
    for rule_id in user.rules:
        rules[rule_id] = user.rules[rule_id].as_dict()

    monitor_server = machine.monitor_server.split('//')[-1]
    server = monitor_server.split(':')[0]
    port = monitor_server.split(':')[1]
    extra_vars = {
        'uuid': machine.id,
        'password': machine.collectd_password,
        'monitor': server,
        'port': port
    }

    ret = {
        'rules': rules,
        'unix_command': get_deploy_collectd_command_unix(**extra_vars),
        'windows_command': get_deploy_collectd_command_windows(**extra_vars),
        'coreos_command': get_deploy_collectd_command_coreos(**extra_vars),
    }
    return ret


def update_monitoring_options(user, alerts_email):
    """ Set global alerts_email
    """
    if alerts_email:
        # TODO: check if these are valid email addresses, to avoid possible spam
        if isinstance(alerts_email, basestring):
            emails = []
            for email in alerts_email.split(','):
                if re.match("[^@]+@[^@]+\.[^@]+", email):
                    if email.split('@')[1] not in config.BANNED_EMAIL_PROVIDERS:
                        emails.append(email.replace(' ', ''))
            user.alerts_email = emails
            user.save()
    trigger_session_update(user, ['monitoring'])
    ret = {
        'alerts_email': user.alerts_email,
    }
    return ret


def disable_monitoring(user, cloud_id, machine_id, no_ssh=False):
    """Disable monitoring for a machine.

    * Notifies monitor server to disable monitoring for machine.
    * Deletes all rules for machine from db. Rules on monitor server were
      automatically deleted on monitor when disabling monitoring.
    * Unsets the hasMonitoring flag for the machine on db and deletes the uuid
      entry on user2uuid.
    * If not no_ssh connect to machine via SSH and undeploy collectd.

    """

    log.info("%s: Disabling monitoring for machine '%s' in cloud '%s'.",
             user.id, machine_id, cloud_id)

    # check if machine has monitoring enabled
    cloud = Cloud.objects.get(owner=user, id=cloud_id)
    try:
        machine = Machine.objects.get(cloud=cloud, machine_id=machine_id)
    except DoesNotExist:
        raise BadRequestError("Machine doesn't appear to have "
                              "monitoring enabled.")

    if not machine.hasMonitoring:
        raise BadRequestError("Machine doesn't appear to have "
                              "monitoring enabled.")

    if not no_ssh:
        mist.core.tasks.undeploy_collectd.delay(user.id,
                                                cloud_id, machine_id)

    # tell monitor server to no longer monitor this uuid
    try:
        url = "%s/machines/%s" % (machine.monitor_server, machine.id)
        ret = requests.delete(url)
        if ret.status_code == 404:
            log.warning("Monitor server couldn't find uuid, continuing..")
        elif ret.status_code != 200:
            log.error("disable_monitoring: Monitor server bad response %d:%s",
                      ret.status_code, ret.text)
            # raise MonitorServerUnavailableError()
        log.debug("Monitor server good response in disable_monitoring")
    except Exception as exc:
        log.error("Exception %s while asking monitor server in "
                  "disable_monitoring", exc)
        # raise MonitorServerUnavailableError()

    # since we successfully disabled in monitor server, update local database
    # delete rules
    for rule_id, rule in user.rules.items():
        if rule.cloud == cloud_id and rule.machine == machine_id:
            user.rules[rule_id].delete()
            del user.rules[rule_id]
    user.save()
    # update monitoring information
    machine.hasMonitoring = False
    machine.save()

    trigger_session_update(user, ['monitoring'])


def disable_monitoring_cloud(user, cloud_id, no_ssh=False):
    """Disable monitoring for all machines of specified cloud."""
    cloud = Cloud.objects.get(owner=user, id=cloud_id)
    machines = Machine.objects(cloud=cloud, hasMonitoring=True).only("id")
    for machine in machines:
        try:
            disable_monitoring(user, cloud_id, machine.id,
                               no_ssh=no_ssh)
        except Exception as exc:
            log.error("While disabling all monitoring for %s, we got "
                      "error %r. Will continue.", user.id, exc)


def disable_monitoring_all(user, no_ssh=False):
    """Disable monitoring for all machines of all clouds."""
    clouds = Cloud.objects(owner=user).only("id")
    for cloud in clouds:
        disable_monitoring_cloud(user, cloud.id, no_ssh=no_ssh)


def cancel_plan(owner):
    if not owner.plans:
        raise BadRequestError("owner doesn't appear to have any plans.")
    if not owner.customerId:
        raise BadRequestError("owner doesn't appear to have any paid plans.")
    try:
        cu = stripe.Customer.retrieve(owner.customerId)
        cancel = cu.cancel_subscription(at_period_end=True)
        period_end = cancel.get('current_period_end')
    except Exception as exc:
        raise ServiceUnavailableError("stripe error: %r" % exc)
    try:
        # plan will be cancelled at end of period
        owner.plans[-1].expiration = period_end
        owner.save()
    except:
        message = "Cancel plan failed for organization name:" \
                  "%s with org_id: %s" % (owner.name, owner.id)
        notify_admin("Cancel plan failed", message, team = 'dev')
    trigger_session_update(owner, ['monitoring'])


# only for org from now on
def purchase_plan(owner, plan_title, promo_code='', card=''):

    plans = {plan['title']: plan for plan in config.PLANS}
    if owner.enterprise_plan:
        plans['Enterprise'] = owner.enterprise_plan
    else:
        del plans['Enterprise']
    if plan_title not in plans:
        raise NotFoundError("Plan '%s' not found." % plan_title)
    plan = plans[plan_title]

    limit = plan['machine_limit']
    mon_count = owner.count_mon_machines()

    if mon_count > limit:
        raise MethodNotAllowedError("You have %d monitored machines, but the "
                                    "new plan allows only %d."
                                    % (mon_count, limit))

    no_stripe = False
    promo = None
    if promo_code:
        if promo_code not in owner.promo_codes:
            raise ForbiddenError("user doesn't have '%s' promo assigned.",
                                 promo_code)
        try:
            promo = Promo.objects.get(code=promo_code)
        except DoesNotExist:
            raise NotFoundError("promo code")
        if not promo.stripe_coupon_id:
            # no stripe only in case of non-stripe promo
            no_stripe = True

    if not no_stripe:
        stripe.api_key = config.STRIPE_SECRET_APIKEY

        try:
            email = owner.get_email()
        except:
            email = owner.email

        # if owner doesn't exist in stripe, create him first
        if not owner.customerId:
            log.info("Creating user %s in stripe.", owner)
            customer = stripe.Customer.create(
                description=email,
                email=email
            )
            owner.customerId = customer.id
            owner.save()
        # retrieve user and update subscription
        subscription = {'plan': plan.get('stripe_plan_id', plan_title)}
        if card:
            subscription['card'] = card
        if promo:
            subscription['coupon'] = promo.stripe_coupon_id
        customer = stripe.Customer.retrieve(owner.customerId)
        customer.update_subscription(**subscription)
        customer = stripe.Customer.retrieve(owner.customerId)
        # owner.card = customer['cards']['data'][0]['last4']
        owner.card = customer['sources']['data'][0]['last4']
        owner.save()

    # expire previous plan, if it exists
    if owner.plans:
        owner.plans[-1].expiration = time()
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
        owner.promo_codes.remove(promo.code)
    owner.plans.append(new_plan)
    owner.save()
    trigger_session_update(owner, ['monitoring'])

    price = float(plan['price'])
    if promo:
        price *= promo.discount / 100.0
    return price


def delete_user(user):
    """Delete a user, organization and resources"""
    deleted_orgs, deleted_clouds, deleted_scripts = ([], [], [])

    # delete pending invitations
    MemberInvitation.objects(user=user).delete()
    orgs = Organization.objects(members=user)

    for org in orgs:
        # will delete org if user is the only user there
        # or if he is the only owner of that organization
        delete = False

        if len(org.members) == 1:
            delete = True
        else:
            for team in org.teams:
                if team.name == 'Owners':
                    if user in team.members and len(team.members) == 1:
                        delete = True

                # remove user otherwise a DBRef entry will remain
                if user in team.members:
                    try:
                        team.members.remove(user)
                        org.save()
                    except:
                        pass
            try:
                org.members.remove(user)
                org.save()
            except:
                pass

        if delete:
            # delete clouds, machines and rules
            clouds = Cloud.objects(owner=org)
            for cloud in clouds:
                deleted_clouds.append(cloud.title)
                delete_cloud(org, cloud.id)
                m = Machine.objects(cloud=cloud)
                m.delete()
                r = Rule.objects(cloud=cloud.id)
                r.delete()
            # delete scripts
            s = Script.objects(owner=org)
            deleted_scripts.extend([script.name for script in s])
            s.delete()

            # delete keys
            Keypair.objects(owner=org).delete()

            # TODO: delete vpns
            # TODO: delete cronjobs

            # delete tags
            Tag.objects(owner=org).delete()

            # delete organization
            deleted_orgs.append(org.name)
            org.delete()

    # delete user
    user.delete()
    # TODO: remove from newsletter/customer.io???

    ret = {
        'deleted_orgs': deleted_orgs,
        'deleted_clouds': deleted_clouds,
        'deleted_scripts': deleted_scripts,
        'user_status': 'deleted'
    }

    return ret


def add_card(owner, card):
    """Add a credit card to a user's account in stripe."""
    stripe.api_key = config.STRIPE_SECRET_APIKEY
    if owner.customerId:
        customer = stripe.Customer.retrieve(owner.customerId)
        customer.card = card
        customer.save()
        card_last4 = customer['sources']['data'][0]['last4']
        owner.card = card_last4
        owner.save()
        log.info("Updated credit card (%s) for %s.", owner.card, owner)
    else:
        raise BadRequestError("User doesn't have a customer id set.")


def _clean_monitor_metrics(user, data):
    """Get a list of metric dicts as return by mist.monitor and return a dict
    of metric_id/metric data key/value pairs. Any extra metric keys such as
    data points are preserved"""

    def _clean_monitor_metric(user, item):
        metric_id = item['alias']
        del item['alias']
        item['_target'] = item['target']
        del item['target']
        user_metrics = get_metrics_as_dict(user)
        if metric_id in user_metrics:
            metric = user_metrics[metric_id]
            priority = -100
        elif metric_id in config.BUILTIN_METRICS:
            metric = config.BUILTIN_METRICS[metric_id]
            priority = -50
        else:
            return metric_id, item
        if metric.get('name'):
            item['name'] = metric['name']
        if metric.get('unit'):
            item['unit'] = metric['unit']
        if item['priority'] > priority:
            item['priority'] = priority
        return metric_id, item

    return dict([_clean_monitor_metric(user, item) for item in data])


def get_stats(user, cloud_id, machine_id, start='', stop='', step='',
              metrics=''):
    """Get all monitor data for this machine

    We contact the monitor server to get all collected data for a certain
    machine. We send tha data to the client to draw them (js).

    """
    try:
        cloud = Cloud.objects.get(owner=user, id=cloud_id)
        machine = Machine.objects.get(cloud=cloud, machine_id=machine_id)
    except DoesNotExist:
        raise NotFoundError("Machine has no monitoring enabled")

    if not machine.hasMonitoring:
        raise MethodNotAllowedError("Machine doesn't have monitoring enabled.")
    if not machine.monitor_server:
        raise NotFoundError("Monitor server not found.")

    # TODO: This should be defined by the user
    metrics = config.BUILTIN_METRICS.keys() + machine.metrics

    params = {'metrics': metrics, 'start': start, 'stop': stop, 'step': step}
    uri = "%s/machines/%s/stats" % (machine.monitor_server, machine.id)
    try:
        resp = requests.get(uri, data=json.dumps(params), timeout=8)
    except Exception as exc:
        log.error("Error getting stats: %r", exc)
        raise ServiceUnavailableError()
    if resp.status_code != 200:
        log.error("Error getting stats: %d: %s",
                  resp.status_code, resp.text)
        if resp.status_code == 400:
            raise BadRequestError(resp.text.replace('Bad Request: ', ''))
        raise ServiceUnavailableError()
    data = _clean_monitor_metrics(user, resp.json())

    # set activated_at for collectd installation status
    # if no data previously received for machine
    if not machine.installation_status.activated_at:
        for val in (point[0] for item in data.values()
                    for point in item['datapoints']
                    if point[1] >= machine.installation_status.started_at):
            if val is not None:
                if not machine.installation_status.finished_at:
                    machine.installation_status.finished_at = time()
                machine.installation_status.activated_at = time()
                machine.installation_status.state = 'succeeded'
                machine.save()

                trigger_session_update(user, ['monitoring'])
                break

    return data


def update_metric(user, metric_id, name="", unit=""):
    try:
        metric = Metric.objects.get(owner=user, metric_id=metric_id)
        if name:
            metric.name = name
        if unit:
            metric.unit = unit
    except Metric.DoesNotExist:
        metric = Metric(owner=user, metric_id=metric_id, name=name, unit=unit)
    metric.save()
    trigger_session_update(user, ['monitoring'])
    return metric


def find_metrics(user, cloud_id, machine_id):
    try:
        cloud = Cloud.objects.get(owner=user, id=cloud_id)
        machine = Machine.objects.get(cloud=cloud, machine_id=machine_id)
    except DoesNotExist:
        raise NotFoundError("Machine has no monitoring enabled")
    if not machine.hasMonitoring:
        raise ForbiddenError("Machine doesn't have monitoring enabled.")
    if not machine.monitor_server:
        raise NotFoundError("Monitor server not found.")
    url = "%s/machines/%s/metrics" % (machine.monitor_server, machine.id)
    try:
        resp = requests.get(url)
    except Exception as exc:
        log.error("Exception finding metrics: %r", exc)
        raise ServiceUnavailableError()
    if not resp.ok:
        log.error("Got error from monitor server: %s", resp.text)
        raise ServiceUnavailableError()

    metrics = _clean_monitor_metrics(user, resp.json())
    for metric_id in metrics:
        metrics[metric_id]['id'] = metric_id

    # # complex custom metrics won't appear unless manually added
    # for metric_id in machine.metrics:
        # metric = user.metrics.get(metric_id, Metric())
        # log.warning("find_metrics manually adding complex custom metrics!")
        # if "%(head)s" in metrid_id:
        #     metrics.append({
        #         'metric_id': metric_id,
        #         'name': metric.name,
        #         'unit': metric.unit,
        #         '_target': metric_id,
        #         'max_value': None,
        #         'min_value': None,
        #         'priority': -100,
        #     })

    return metrics


def assoc_metric(user, cloud_id, machine_id, metric_id, name='', unit=''):
    try:
        cloud = Cloud.objects.get(owner=user, id=cloud_id)
        machine = Machine.objects.get(cloud=cloud, machine_id=machine_id)
    except DoesNotExist:
        raise ForbiddenError("Machine doesn't have monitoring enabled")
    if not machine.hasMonitoring:
        raise ForbiddenError("Machine doesn't have monitoring enabled")
    metric = update_metric(user, metric_id, name, unit)
    if metric_id not in machine.metrics:
        machine.metrics.append(metric_id)
        machine.save()
    trigger_session_update(user, ['monitoring'])
    return metric


def disassoc_metric(user, cloud_id, machine_id, metric_id):
    try:
        cloud = Cloud.objects.get(owner=user, id=cloud_id)
        machine = Machine.objects.get(cloud=cloud, machine_id=machine_id)
    except DoesNotExist:
        raise ForbiddenError("Machine doesn't have monitoring enabled")
    if not machine.hasMonitoring:
        raise ForbiddenError("Machine doesn't have monitoring enabled")
    try:
        metric = Metric.objects.get(owner=user, metric_id=metric_id)
    except Metric.DoesNotExist:
        raise NotFoundError("Invalid metric_id")
    if metric_id not in machine.metrics:
        raise NotFoundError("Metric isn't associated with this machine")
    for rule_id, rule in user.rules.items():
        if rule.cloud == cloud_id and rule.machine == machine_id:
            if rule.metric == metric_id:
                delete_rule(user, rule_id)
    machine.metrics.remove(metric_id)
    machine.save()
    trigger_session_update(user, ['monitoring'])


# def remove_metric(user, metric_id):
#     with user.lock_n_load():
#         if metric_id not in user.metrics:
#             raise NotFoundError("Invalid metric_id")
#         metric = user.metrics[metric_id]
#         for rule_id, rule in user.rules.items():
#             if rule.metric == metric_id:
#                 delete_rule(user, rule_id)
#         for cloud_id, cloud in user.clouds_dict.items():
#             for machine_id, machine in cloud.machines.items():
#                 if metric_id in machine.metrics:
#                     machine.metrics.remove(metric_id)
#         del user.metrics[metric_id]
#         user.save()


def _alert_pretty_details(owner, rule_id, value, triggered, timestamp,
                          cloud_id='', machine_id='', action=''):
    if rule_id:
        # not a nodata rule
        rule = owner.rules[rule_id]
        cloud_id = rule.cloud
        machine_id = rule.machine
    cloud = Cloud.objects.get(owner=owner, id=cloud_id)
    machine = Machine.objects.get(cloud=cloud, machine_id=machine_id)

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
            mdict = config.BUILTIN_METRICS[rule.metric]
            metric = Metric(metric_id=rule.metric, name=mdict['name'],
                            unit=mdict['unit'])
        else:
            try:
                metric = Metric.objects.get(owner=owner, metric_id=rule.metric)
            except Metric.DoesNotExist:
                raise BadRequestError(
                    "Metric '%s' is not a builtin rule metric, "
                    "nor defined in .metrics." % rule.metric
                )
        label = metric.name or rule.metric.replace(".", " ")
        if rule.operator == 'lt':
            operator = '<'
        elif rule.operator == 'gt':
            operator = '>'
        else:
            operator = rule.operator
        fthresh = metric.format_value(rule.value)
        condition = '%s %s %s' % (label, operator, fthresh)
        if rule.aggregate in ('any', 'avg'):
            condition += ' for %s value' % rule.aggregate
        if rule.reminder_offset:
            # rules are always checked for the last minute and the first
            # notification is sent reminder_offset secs after the rule is
            # triggered. This creates the false impression that the rule is
            # being checked for the last 1 + reminder_offset / 60 minutes
            period = int(1 + rule.reminder_offset / 60)
            condition += ' within %s mins' % period
        fval = metric.format_value(value)

    state = "WARNING" if triggered else "OK"
    # calculate nice host label
    ips = ", ".join(machine.public_ips) if machine.public_ips else ", ".join(machine.private_ips)
    hostname = machine.dns_name if (machine.dns_name and machine.dns_name != 'n/a') else ''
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
    return {
        'cloud_id': cloud_id,
        'machine_id': machine_id,
        'name': machine.name,
        'host': host,  # dns name or ip
        'condition': condition,  # all of load greater than 5 for 2 mins
        'state': state,  # WARNING or OK
        'action': action,  # reboot
        'time': local_time,  # time
        'metric_name': label,  # cpu or my_metric or Mon Data
        'curr_value': fval,  # current metric value
        'since': time_ago,  # relative time of trigger
    }


def _log_alert(owner, rule_id, value, triggered, timestamp, incident_id,
               cloud_id='', machine_id='', action='', **kwargs):
    info = _alert_pretty_details(
        owner, rule_id, value, triggered, timestamp,
        cloud_id, machine_id, action
    )
    event_kwargs = {
        'owner_id': owner.id,
        'event_type': 'incident',
        'action': 'rule_triggered' if triggered else 'rule_untriggered',
        'cloud_id': info['cloud_id'],
        'machine_id': info['machine_id'],
        'condition': info['condition'],
        'state': info['state'],
        'value': info['curr_value'],
        'machine_name': info['name'],
        'host': info['host'],
        'rule_action': info['action'],
        'incident_id': incident_id,
        'rule_id': rule_id,
    }
    event_kwargs.update(kwargs)
    log_event(**event_kwargs)


def _alert_action(owner, rule_id, value, triggered, timestamp, incident_id,
                  cloud_id='', machine_id='', action=''):
    """Notify owner that alert was triggered.

    params:
        owner: The owner object of the owner whose alert is being triggered.
        rule_id: The id of the rule triggered. None if it's a dummy rule.
        value: The current value of the rules metric. None if no data alert.
        cloud_id, machine_id: Required iff rule_id is None.
        action: Optional, will override the action string sent by email
        trigger: Not sure what this is, but it sure is required.
    """

    if isinstance(owner, User):
        email = owner.email
        emails = [email]
    elif isinstance(owner, Organization):
        # list with all email belonging on the Owners team
        emails = owner.get_emails()
    else:
        raise TypeError(repr(owner))

    info = _alert_pretty_details(owner, rule_id, value, triggered, timestamp,
                                 cloud_id, machine_id, action)
    if rule_id:
        # not a nodata rule
        rule = owner.rules[rule_id]
        cloud_id = rule.cloud
        machine_id = rule.machine
        # rule specific email adresses
        if rule.emails:
            for email in rule.emails:
                if email not in emails:
                    emails.append(email)
    # global alert email addresses
    if owner.alerts_email:
        for email in owner.alerts_email:
            if email not in emails:
                emails.append(email)

    cloud = Cloud.objects.get(owner=owner, id=cloud_id)
    machine = Machine.objects.get(cloud=cloud, machine_id=machine_id)
    machine_link = "%s/#/machines/%s" % (config.CORE_URI, machine_id)

    # construct email
    sender = config.EMAIL_ALERTS
    subject = "[mist.io] *** %s *** from %s: %s" % (info['state'],
                                                    machine.name,
                                                    info['metric_name'])
    body = config.ALERT_EMAIL_BODY % (machine.name,
                                      info['host'],
                                      info['condition'],
                                      info['state'],
                                      info['action'],
                                      info['time'],
                                      info['state'],
                                      info['metric_name'],
                                      info['curr_value'],
                                      info['since'],
                                      machine_link)

    return mist.core.tasks.send_email.delay(subject, body, emails, sender,
                                            bcc=config.EMAIL_ALERTS_BCC)


def _nodata_action(owner, cloud_id, machine_id, triggered,
                   notification_level, timestamp, incident_id):
    """This is called when a nodata rule is triggered or when there is no data
    for a owner defined rule."""
    NOTIFICATION_THRESHOLD = 3  # 24 hours
    if triggered and notification_level == NOTIFICATION_THRESHOLD:
        action = "Disable monitoring"
    else:
        action = "Alert"
    if notification_level in (0, NOTIFICATION_THRESHOLD):
        _log_alert(owner, None, None, triggered, timestamp, incident_id,
                   cloud_id, machine_id, action)
    if triggered and notification_level == NOTIFICATION_THRESHOLD:
        disable_monitoring(owner, cloud_id, machine_id, no_ssh=True)
        # extra log for disable_monitoring call to close all incidents
        log_event(owner.id, 'incident', 'disable_monitoring',
                  cloud_id=cloud_id, machine_id=machine_id,
                  incident_id=incident_id)

    _alert_action(
        owner,
        rule_id=None,
        value=None,
        triggered=triggered,
        timestamp=timestamp,
        incident_id=incident_id,
        cloud_id=cloud_id,
        machine_id=machine_id,
        action=action
    )


def rule_triggered(owner, cloud_id, machine_id, rule_id,
                   value, triggered, timestamp, notification_level,
                   incident_id):
    try:
        cloud = Cloud.objects.get(owner=owner, id=cloud_id)
        machine = Machine.objects.get(cloud=cloud, machine_id=machine_id)
    except:
        raise NotFoundError("Machine doesn't have monitoring enabled.")

    if not machine.hasMonitoring:
        raise NotFoundError("Machine doesn't have monitoring enabled.")
    # Check for nodata alerts
    if rule_id == "nodata":
        if triggered:
            log.info("NoData rule triggered for user %s.", owner.id)
        else:
            log.info("NoData rule: back to normal")
        return _nodata_action(owner, cloud_id, machine_id, triggered,
                              notification_level, timestamp, incident_id)
    if rule_id not in owner.rules:
        raise NotFoundError("Rule '%s'." % rule_id)

    # Process alert
    rule = owner.rules[rule_id]
    if rule.action == 'alert':
        if notification_level == 0:
            _log_alert(owner, rule_id, value, triggered, timestamp,
                       incident_id)
        _alert_action(owner, rule_id, value, triggered, timestamp, incident_id)
    elif rule.action == 'command':
        log.info("Executing command '%s' for machine with uuid '%s' for owner "
                 "%s", rule.command, machine.id, owner.id)
        action = "Command: '%s'" % rule.command
        if triggered:
            if notification_level == 0:
                try:
                    hostname = machine.public_ips[0] if machine.public_ips else machine.private_ips[0]
                    output = ssh_command(owner, cloud_id, machine_id,
                                         hostname, rule.command)
                except:
                    _log_alert(owner, rule_id, value, triggered, timestamp,
                               action=action, error="Couldn't execute command.",
                               incident_id=incident_id)
                    # FIXME: we should be doing this over celery
                    # with limited retries
                    return
                    # raise InternalServerError("Could not execute command.")
                _log_alert(owner, rule_id, value, triggered, timestamp,
                           incident_id=incident_id, action=action,
                           output=output)
                action += "\nOutput: %s" % output
            else:
                action += " -- Reminder %d" % (notification_level)
        _alert_action(owner, rule_id, value, triggered, timestamp,
                      incident_id=incident_id, action=action)
    elif rule.action == 'reboot':
        if triggered:
            if notification_level == 0:
                log.info("Rebooting machine with uuid '%s' for owner '%s'.",
                         machine.id, owner.id)
                try:
                    reboot_machine(owner, rule.cloud, rule.machine)
                except Exception as exc:
                    _log_alert(owner, rule_id, value, triggered, timestamp,
                               incident_id, error="Couldn't reboot machine.")
                    log.error("Error %r rebooting machine with uuid '%s'"
                              " for owner '%s'.", exc, machine.id, owner.id)
                    raise InternalServerError()
                action = rule.action
                _log_alert(owner, rule_id, value, triggered, timestamp,
                           incident_id)
            else:
                action = "%s -- Reminder %d" % (rule.action,
                                                notification_level)
            _alert_action(owner, rule_id, value, triggered,
                          timestamp, incident_id, action=action)
    elif rule.action == 'destroy':
        if triggered:
            if notification_level == 0:
                log.info("Destroying machine with uuid '%s' for owner '%s'.",
                         machine.id, owner.id)
                try:
                    destroy_machine(owner, rule.cloud, rule.machine)
                except Exception as exc:
                    _log_alert(owner, rule_id, value, triggered, timestamp,
                               incident_id, error="Couldn't destroy machine.")
                    log.error("Error %r rebooting machine with uuid '%s' for "
                              "owner '%s'.", exc, machine.id, owner.id)
                    raise InternalServerError()
                _log_alert(owner, rule_id, value, triggered, timestamp,
                           incident_id)
                _alert_action(owner, rule_id, value, triggered, timestamp,
                              incident_id)
            else:
                log.error("We still get triggered to destroy!!!")
                raise MachineNotFoundError()
    else:
        log.error("Invalid rule action: '%s'.", rule.action)
        raise BadRequestError("Invalid rule action: '%s'." % rule.action)


def delete_rule(user, rule_id):
    """Delete a rule."""
    rule = user.rules[rule_id]
    try:
        cloud = Cloud.objects.get(id=rule.cloud, owner=user)
        machine = Machine.objects.get(cloud=cloud, machine_id=rule.machine)
    except DoesNotExist:
        raise NotFoundError('Rule does not exist')

    # Remove from monitor server.
    uri = "%s/machines/%s/rules/%s" % \
        (machine.monitor_server, machine.id, rule_id)
    req = requests.delete(uri)
    # TODO: check response?

    # Delete rule from local mongo
    user.rules[rule_id].delete()
    del user.rules[rule_id]
    user.save()
    trigger_session_update(user, ['monitoring'])


def add_rule(user, cloud_id, machine_id, metric_id, operator, emails, value, action,
             command='', aggregate='all', reminder_offset=0):
    """Create a new rule."""
    try:
        cloud = Cloud.objects.get(owner=user, id=cloud_id)
        machine = Machine.objects.get(cloud=cloud, machine_id=machine_id)
    except DoesNotExist:
        raise NotFoundError()
    # update rule locally
    rule = Rule()
    rule.cloud = cloud_id
    rule.machine = machine_id
    rule.metric = metric_id
    rule.operator = operator
    rule.value = value
    rule.command = command
    rule.action = action
    rule.emails = emails
    rule.aggregate = aggregate
    rule.reminder_offset = reminder_offset
    rule_id = 'rule%d' % user.rule_counter
    rule.rule_id = rule_id
    rule.save()
    user.rules[rule_id] = rule
    user.rule_counter += 1
    user.save()
    # push rule to mist.monitor and remove it in case of error
    if not _push_rule(user, rule_id):
        user.rules[rule_id].delete()
        del user.rules[rule_id]
        user.save()
        raise InternalServerError("Rule could not be saved")
    trigger_session_update(user, ['monitoring'])
    return rule_id


def update_rule(user, rule_id, metric_id='', operator='', emails='', value='',
                action='', command='', aggregate='', reminder_offset=None):
    """Update an existing rule."""
    rule = user.rules[rule_id]
    if metric_id:
        rule.metric = metric_id
    if operator:
        rule.operator = operator
    rule.value = value
    if action:
        rule.action = action
    if emails:
        rule.emails = emails
    if command:
        rule.command = command
    if aggregate:
        rule.aggregate = aggregate
    if reminder_offset is not None:
        rule.reminder_offset = reminder_offset
    if not _push_rule(user, rule_id):
        raise InternalServerError("Rule could not be saved")
    rule.save()
    user.rules[rule_id] = rule
    user.save()
    trigger_session_update(user, ['monitoring'])


def _push_rule(user, rule_id):
    """Push a rule to the monitor server.

    This is called whenever updating or adding a new rule.
    """
    rule = user.rules[rule_id]
    cloud = Cloud.objects.get(owner=user, id=rule.cloud)
    machine = Machine.objects.get(cloud=cloud, machine_id=rule.machine)
    payload = {
        'metric': rule.metric,  # aka metric_id
        'operator': rule.operator,
        'value': rule.value,
        'aggregate': rule.aggregate,
        'reminder_offset': rule.reminder_offset,
    }
    json_data = json.dumps(payload)
    headers = {'Content-type': 'application/json', 'Accept': 'text/plain'}
    uri = "%s/machines/%s/rules/%s" % \
        (machine.monitor_server, machine.id, rule_id)
    log.debug("Push rule '%s' payload is '%s'", rule_id, payload)
    try:
        resp = requests.put(uri, headers=headers, data=json_data)
    except Exception as exc:
        log.error("Exception pushing rule to monitor: %r", exc)
        return False
    if not resp.ok:
        log.error("Bad response pushing rule to monitor: %s", resp.text)
        return False
    return True


def add_promo(code, discount, plans=['Small', 'Medium', 'Large'], max_users=0,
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
        # round to multiple of 30
        duration = int(round(float(duration) / 30) * 30) or 30

    promo = Promo()
    promo.code = code.replace(' ', '').upper()
    promo.expiration = expiration
    promo.duration = duration
    promo.plans = plans
    promo.discount = discount
    promo.max_users = max_users
    promo.url_token = get_secure_rand_token(64)

    if use_stripe:
        promo.stripe_coupon_id = promo.code
        if send_to_purchase:
            promo.send_to_purchase = True

        stripe.api_key = config.STRIPE_SECRET_APIKEY
        coupon = {
            'id': promo.code,
            'duration': 'repeating',
            'duration_in_months': promo.duration / 30,
            'percent_off': promo.discount,
            # 'redeem_by': promo.expiration,
        }
        if promo.max_users:
            coupon['max_redemptions'] = promo.max_users
        ret = stripe.Coupon.create(**coupon)
        log.error('stripe create coupon %s', ret)
        # TODO: check all went well
    promo.save()    # TODO vasilis
    return promo


def assign_promo(org, promo_code='', promo_token='', force=False):
    """Assign a promo to some user.

    If user has already been assigned the promo, it won't be read, unless
    force is true.

    """
    if not promo_code and not promo_token:
        raise RequiredParameterMissingError("promo_code or promo_token")
    try:
        promo = Promo.objects.get(code=promo_code)
    except DoesNotExist:
        pass
    try:
        promo = Promo.objects.get(url_token=promo_token)
    except DoesNotExist:
        pass
    if not promo:
        raise NotFoundError("promo")
    if org.get_email() in promo.orgs and not force:
        raise ForbiddenError("user has already been assigned the promo.")
    org.promo_codes.append(promo.code)
    org.save()
    promo.users.append(org.get_email())
    promo.save()


def assign_enterprise_plan(user, price, machine_limit):
    plan = stripe.Plan.create(
        id=get_secure_rand_token(),
        amount=price * 100,
        name='Enterprise plan',
        interval='month',
        currency='usd',
    )
    user.enterprise_plan = {
        'title': 'Enterprise',
        'description': '',
        'price': price,
        'machine_limit': machine_limit,
        'stripe_plan_id': plan.id,
    }
    user.save()


def remove_enterprise_plan(user):
    if not user.enterprise_plan:
        raise BadRequestError("User doesn't have enterprise plan enabled.")
    if user.plans and user.plans[-1].title == 'Enterprise':
        raise ForbiddenError("User has active purchased enterprise plan")
    try:
        plan = stripe.Plan.retrieve(user.enterprise['stripe_plan_id'])
        plan.delete()
    except:
        pass
    user.enterprise_plan.clear()
    user.save()


def list_tags(user, key=None, resource_type=None):
    """List tags"""
    query = {}
    if key:
        query["key"] = key
    if resource_type:
        query["resource_type__exact"] = resource_type

    tags = Tag.objects(owner=user, **query).only("key", "value")
    tags = tags.as_pymongo()
    return tags


def list_tag_resources(user, key, value=None, resource_type=None, resource_property=None):
    """List tag resources"""
    # check deprecated tagging system
    query = {}
    query["key"] = key
    if value:
        query["value"] = value
    if resource_type:
        query["resource_type__exact"] = resource_type
    onlyprops = ["name", "id"]
    if resource_property:
        onlyprops.append(resource_property)
    resources = Tag.objects(owner=user, **query).only("resource")
    resources = resources.only(*onlyprops).as_pymongo()

    return resources


def get_cloud_tags(user, _cloud):
    if isinstance(_cloud, Cloud):
        cloud = _cloud
    else:
        try:
            cloud = Cloud.objects.get(owner=user, id=_cloud)
        except Cloud.DoesNotExist:
            raise NotFoundError('Cloud does not exist')
    cloud_tags = Tag.objects(owner=user, resource=cloud).only("key", "value")
    cloud_tags = [{'key':tag.key, 'value':tag.value} for tag in cloud_tags]
    return cloud_tags


def get_script_tags(user, script_id):
    try:
        script = Script.objects.get(owner=user, id=script_id)
    except DoesNotExist:
        raise NotFoundError('Script does not exist')
    return get_script_tags_no_query(user, script)


def get_script_tags_no_query(user, script):
    script_tags = Tag.objects(owner=user, resource=script).only("key", "value")
    script_tags = [{'key':tag.key, 'value':tag.value} for tag in script_tags]
    return script_tags


def get_template_tags(user, template_id):
    template = Template.objects.get(owner=user, id=template_id)
    template_tags = Tag.objects(owner=user, resource=template).only("key", "value")
    template_tags = [{tag.key: tag.value} for tag in template_tags]
    return template_tags


def get_stack_tags(user, stack_id):
    stack = Stack.objects.get(owner=user, id=stack_id)
    stack_tags = Tag.objects(owner=user, resource=stack).only("key", "value")
    stack_tags = [{tag.key: tag.value} for tag in stack_tags]
    return stack_tags


def get_key_tags(user, key_id):
    try:
        key = Keypair.objects.get(owner=user, id=key_id)
    except DoesNotExist:
        raise NotFoundError('Key does not exist')
    key_tags = Tag.objects(owner=user, resource=key).only("key", "value")
    key_tags = [{'key':tag.key, 'value':tag.value} for tag in key_tags]
    return key_tags


def get_network_tags(user, cloud_id, network_id):
    try:
        cloud = Cloud.objects.get(owner=user, id=cloud_id)
    except Cloud.DoesNotExist:
        raise NotFoundError('Cloud does not exist')
    network = Network.objects.get(cloud=cloud, network_id=network_id)
    network_tags = Tag.objects(owner=user, resource=network).only("key", "value")
    network_tags = [{tag.key:tag.value} for tag in network_tags]
    return network_tags


def get_image_tags(user, cloud_id, image_id):
    try:
        cloud = Cloud.objects.get(owner=user, id=cloud_id)
    except Cloud.DoesNotExist:
        raise NotFoundError('Cloud does not exist')
    image = Image.objects.get(cloud=cloud, image_id=image_id)
    image_tags = Tag.objects(owner=user, resource=image).only("key", "value")
    image_tags = [{tag.key:tag.value} for tag in image_tags]
    return image_tags


def get_machine_tags(user, cloud_id, machine_id):
    try:
        cloud = Cloud.objects.get(owner=user, id=cloud_id)
    except Cloud.DoesNotExist:
        raise NotFoundError('Cloud does not exist')
    machine = Machine.objects(cloud=cloud, machine_id=machine_id).first()
    if machine:
        machine_tags = Tag.objects(owner=user, resource=machine).only(
                                                        "key", "value")
        machine_tags = [{tag.key:tag.value} for tag in machine_tags]
        return machine_tags
    else:
        return []

# def set_network_tags(user, tags, cloud_id, network_id):
#     cloud = Cloud.objects(owner=user, id=cloud_id)
#     network = Network.objects.get(cloud=cloud, network_id=network_id)
#     network = network.modify(upsert=True, new=True, network_id=network_id)
#     for key in tags:
#         value = tags[key]
#         tag = NetworkTag.objects(owner=user, key=key, resource=network)
#         tag.modify(upsert=True, new=True, value=value)
#     return {"ok": True}

# def set_image_tags(user, tags, cloud_id, image_id):
#     cloud = Cloud.objects(owner=user, id=cloud_id)
#     image = Image.objects(cloud=cloud, image_id=image_id)
#     image = image.modify(upsert=True, new=True, image_id=image_id)
#     for key in tags:
#         value = tags[key]
#         tag = ImageTag.objects(owner=user, key=key, resource=image)
#         tag.modify(upsert=True, new=True, value=value)
#     return {"ok": True}


def set_machine_tags(user, tags, cloud_id, machine_id):
    try:
        cloud = Cloud.objects.get(owner=user, id=cloud_id)
    except Cloud.DoesNotExist:
        raise NotFoundError('Cloud does not exist')

    try:
        machine = Machine.objects.get(cloud=cloud, machine_id=machine_id)
    except Machine.DoesNotExist:
        machine = Machine(cloud=cloud, machine_id=machine_id)
        machine.save()

    # FIXME: ui always uses set_machine_tags, never delete
    # This means that if a tag is deleted or its key is modified, the list of
    # tags sent from the frontend will be set, but any previous tags won't be
    # removed. The ui should use delete_machine_tag and perhaps we should also
    # create an update_machine_tags view, but for now a quick fix is to delete
    # all machine tags and then save the new set of tags.
    Tag.objects(owner=user, resource=machine).delete()

    for key, value in tags.items():
        Tag(owner=user, key=key, resource=machine, value=value).save()

    # TODO check this with Markovitch
    # if config.SAVE_TAGS_ON_PROVIDER:
    #     tags = get_machine_tags(user, cloud.id, machine.machine_id)
    #
    # try to set tag in the providers
    # change this to io.methods.set
    # do not break if this fails
    #     try:
    #         io_set_machine_tags(user, cloud.id, machine.machine_id, tags)
    #     except:
    #         pass
    return True


def set_cloud_tags(user, tags, cloud_id):
    try:
        cloud = Cloud.objects.get(owner=user, id=cloud_id)
    except Cloud.DoesNotExist:
        raise NotFoundError('Cloud does not exist')

    Tag.objects(owner=user, resource=cloud).delete()

    for key, value in tags.items():
        Tag(owner=user, key=key, resource=cloud, value=value).save()

    trigger_session_update(user, ['clouds'])
    return True


def set_script_tags(user, tags, script_id):
    try:
        script = Script.objects.get(owner=user, id=script_id)
    except Script.DoesNotExist:
        raise NotFoundError('Script does not exist')

    Tag.objects(owner=user, resource=script).delete()

    for key, value in tags.items():
        Tag(owner=user, key=key, resource=script, value=value).save()

    trigger_session_update(user, ['scripts'])
    return True


def set_template_tags(user, tags, template_id):
    try:
        template = Template.objects.get(owner=user, id=template_id)
    except:
        raise NotFoundError('Template does not exist')
    Tag.objects(owner=user, resource=template).delete()

    for key, value in tags.items():
        Tag(owner=user, key=key, resource=template, value=value).save()

    trigger_session_update(user, ['templates'])
    return True


def set_stack_tags(user, tags, stack_id):
    try:
        stack = Stack.objects.get(owner=user, id=stack_id)
    except:
        raise NotFoundError('Stack does not exist')
    Tag.objects(owner=user, resource=stack).delete()

    for key, value in tags.items():
        Tag(owner=user, key=key, resource=stack, value=value).save()

    trigger_session_update(user, ['stacks'])
    return True


def set_keypair_tags(user, tags, key_id):
    try:
        keypair = Keypair.objects.get(owner=user, id=key_id)
    except:
        raise NotFoundError('Key does not exist')
    Tag.objects(owner=user, resource=keypair).delete()

    for key, value in tags.items():
        Tag(owner=user, key=key, resource=keypair, value=value).save()
    trigger_session_update(user, ['keys'])
    return True


def delete_cloud_tag(user, key, cloud_id):
    try:
        cloud = Cloud.objects.get(owner=user, id=cloud_id)
    except Cloud.DoesNotExist:
        raise NotFoundError('Cloud does not exist')
    Tag.objects(owner=user, resource=cloud, key=key).delete()

    return True


def delete_script_tag(user, key, script_id):
    try:
        script = Script.objects.get(owner=user, id=script_id)
    except DoesNotExist:
        raise NotFoundError('Script does not exist')

    Tag.objects(owner=user, resource=script, key=key).delete()

    return True


def delete_template_tag(user, key, value, template_id):
    template = Template.objects.get(owner=user, id=template_id)
    Tag.objects(owner=user, resource=template, key=key, value=value).delete()

    return {"ok": True}


def delete_stack_tag(user, key, value, stack_id):
    stack = Stack.objects.get(owner=user, id=stack_id)
    Tag.objects(owner=user, resource=stack, key=key, value=value).delete()

    return {"ok": True}


def delete_keypair_tag(user, key, key_id):
    try:
        keypair = Keypair.objects.get(owner=user, id=key_id)
    except DoesNotExist:
        raise NotFoundError('Keypair does not exist')
    Tag.objects(owner=user, resource=keypair, key=key).delete()

    return True


def delete_network_tag(user, key, value, cloud_id, network_id):
    try:
        cloud = Cloud.objects.get(owner=user, id=cloud_id)
    except Cloud.DoesNotExist:
        raise NotFoundError('Cloud does not exist')
    network = Network.objects.get(cloud=cloud, network_id=network_id)
    Tag.objects(owner=user, key=key, value=value, resource=network).delete()

    return {"ok": True}


def delete_image_tag(user, key, value, cloud_id, image_id):
    try:
        cloud = Cloud.objects.get(owner=user, id=cloud_id)
    except Cloud.DoesNotExist:
        raise NotFoundError('Cloud does not exist')
    image = Image.objects.get(cloud=cloud, image_id=image_id)
    Tag.objects(owner=user, key=key, value=value, resource=image).delete()

    return {"ok": True}


def delete_machine_tag(user, key, cloud_id, machine_id):
    try:
        cloud = Cloud.objects.get(owner=user, id=cloud_id)
    except Cloud.DoesNotExist:
        raise NotFoundError('Cloud does not exist')
    try:
        machine = Machine.objects.get(cloud=cloud, machine_id=machine_id)
    except:
        raise NotFoundError('Machine does not exist')
    Tag.objects(owner=user, key=key, resource=machine).delete()

    return True


def untag_resources(user, key, value, resources):
    resource_func = {
        "cloud": delete_cloud_tag,
        "keypair": delete_keypair_tag,
        "script": delete_script_tag,
        "template": delete_template_tag,
        "stack": delete_stack_tag,
        "machine": delete_machine_tag,
        "network": delete_network_tag,
        "image": delete_image_tag
    }
    for resource in resources:
        resource_type = resource[0]
        del resource[0]
        resource_func[resource_type](user, key, value, *resource)

    return {"ok": True}


def set_tags(user, tags, resource):
    resource_func = {
        "cloud": set_cloud_tags,
        "keypair": set_keypair_tags,
        "script": set_script_tags,
        "template": set_template_tags,
        "stack": set_stack_tags,
        "machine": set_machine_tags,
        # "network": set_network_tags,
        # "image": set_image_tags
    }
    resource_type = resource[0]
    del resource[0]
    resource_func[resource_type](user, tags, *resource)


def tag_resources(user, tags, **resource):
    resource_func = {
        "cloud": set_cloud_tags,
        "machine": set_machine_tags,
        "key": set_keypair_tags,
        "script": set_script_tags,
        "template": set_template_tags,
        "stack": set_stack_tags,
        # "network": set_network_tags,
        # "image": set_image_tags
    }

    resource_type = resource['rtype']
    del resource['rtype']

    if 'cloud' in resource:
        resource['cloud_id'] = resource.pop('cloud')

    if resource_type == 'cloud':
        resource['cloud_id'] = resource.pop('id')
    elif resource_type == 'script':
        resource['script_id'] = resource.pop('id')
    elif resource_type == 'key':
        resource['key_id'] = resource.pop('id')

    resource_func[resource_type](user, tags, **resource)

    return True


def add_script(user, name, script, location_type,
               exec_type='executable', entrypoint='', description='',
               **kwargs):
    """
    :param user:
    :param name:
    :param script:
    :param location_type:
    :param exec_type:
    :param entrypoint:
    :param description:
    :param kwargs:
    :return:
    """
    script_obj = Script(owner=user)
    script_obj.name = name
    script_obj.description = description
    script_obj.exec_type = exec_type
    script_obj.location_type = location_type
    script_obj.script = script
    script_obj.entrypoint = entrypoint
    script_obj.extra = kwargs
    # TODO try except for save?
    script_obj.save()

    trigger_session_update(user, ['scripts'])
    return script_obj.id


def add_script_validate(user, name, script, location_type,
               exec_type='executable', entrypoint='', description='', **kwargs):
    """
    :param user:
    :param name:
    :param script:
    :param location_type:
    :param exec_type:
    :param entrypoint:
    :param description:
    :param kwargs:
    """
    for arg in [name, script, location_type]:
        if not arg:
            raise RequiredParameterMissingError()

    if not script:
        raise RequiredParameterMissingError('script')
    if not location_type:
        raise RequiredParameterMissingError('location_type')

    if Script.objects(owner=user, name=name, deleted=False):
        raise ScriptNameExistsError("%s" % name)

    if location_type == 'url':
        if not (script.startswith('http://') or script.startswith('https://')):
            raise BadRequestError("When 'location_type' is 'url', 'script' "
                                  "must be a valid url starting with "
                                  "'http://' or 'https://'.")
    elif location_type == 'github':
#        for prefix in ('http://github.com/', 'https://github.com'):
#            if script.startswith(prefix):
#                script = script[len(prefix):]
#                break
#        parts = filter(bool, script.split('/'))
#        if len(parts) != 2:
#            raise BadRequestError(
#                "When 'location_type' is 'github', then 'script' must be in "
#                "the form of either 'https://github.com/owner/repo' or simply "
#                "'owner/repo'."
#            )
#        script = '/'.join(parts)
        script_url = urlparse(script)
        if len(script_url.path[1:].split('/')) != 2:
            raise BadRequestError(
               "When 'location_type' is 'github', then 'script' must be in "
               "the form of either 'https://github.com/owner/repo' or simply "
               "'owner/repo'."
           )
        script = script_url.path

    elif location_type == 'inline':
        if exec_type == 'executable' and not script.startswith('#!'):
            raise BadRequestError(
                "When 'exec_type' is 'executable' and 'location_type' is "
                "'inline', 'script' must start with a hashbang/shebang ('#!')."
            )
    else:
        raise BadRequestError("Param 'location_type' must be in "
                              "('url', 'github', 'inline').")
    if exec_type not in ('executable', 'ansible', 'collectd_python_plugin'):
        raise BadRequestError(
            "Param 'exec_type' must be in ('executable', 'ansible', "
            "'collectd_python_plugin')."
        )
    if exec_type == 'collectd_python_plugin' and location_type != 'inline':
        raise BadRequestError("When 'exec_type' is 'collectd_python_plugin', "
                              "only allowed 'location_type' is 'inline'.")
    if exec_type == 'ansible':
        try:
            yaml.load(script)
        except (YamlParserError, YamlScannerError):
            raise ScriptFormatError


def add_collectd_python_plugin_as_script(user, name, read_function,
                                         value_type='gauge', value_unit=''):
    script_id = add_script(user, name, read_function, 'inline',
                           exec_type='collectd_python_plugin',
                           value_type=value_type, value_unit=value_unit)
    return script_id


def delete_script(user, script_id):
    try:
        script = Script.objects.get(owner=user, id=script_id)
    except DoesNotExist:
        raise ScriptNotFoundError()
    script.deleted = True
    script.save()
    trigger_session_update(user, ['scripts'])


def edit_script(user, script_id, new_name, new_description):
    log.info("Renaming script '%s' to '%s'.", script_id, new_name)

    try:
        script = Script.objects.get(owner=user, id=script_id)
    except DoesNotExist:
        raise ScriptNotFoundError()
    script.name = new_name
    script.save()
    log.info("Renamed script '%s' to '%s'.", script_id, new_name)
    trigger_session_update(user, ['scripts'])


def run_script(owner, script_id, cloud_id, machine_id, params=None, env=None,
               su=False):
    Script.objects.get(owner=owner, id=script_id)
    job_id = uuid.uuid4().hex
    mist.core.tasks.run_script.delay(owner.id, script_id,
                                     cloud_id, machine_id,
                                     params=params, su=su,
                                     job_id=job_id, env=env)
    return job_id


def edit_script_validate(script_id, new_name):
    if not script_id:
        raise RequiredParameterMissingError("script_id")
    if not new_name:
        raise RequiredParameterMissingError("new_name")


def deploy_and_assoc_python_plugin_from_script(user, cloud_id, machine_id,
                                               script_id, host):
    # script = user.get_script(script_id)
    script = Script.objects.get(owner=user, id=script_id)
    if script.exec_type != 'collectd_python_plugin':
        raise BadRequestError("Script should have exec_type of "
                              "'collectd_python_plugin'.")
    # Construct plugin_id from script name
    plugin_id = script.name.lower()
    plugin_id = re.sub('[^a-z0-9_]+', '_', plugin_id)
    plugin_id = re.sub('_+', '_', plugin_id)
    plugin_id = re.sub('^_', '', plugin_id)
    plugin_id = re.sub('_$', '', plugin_id)
    ret = deploy_python_plugin(
        user, cloud_id, machine_id, plugin_id,
        script.extra.get('value_type', 'gauge'), script.script, host
    )
    metric_id = ret['metric_id']
    update_metric(user, metric_id=metric_id,
                  name=script.name, unit=script.extra.get('value_unit', ''))
    assoc_metric(user, cloud_id, machine_id, metric_id)
    return ret


def fetch_xml_field(route, xml_fragment):
        """ Follow the route and fetch content of tag

        Generic method that will traverse the xml along the route and return
        the string contianed if it exists. If there are more than one elements
        with the same path then a list of strings will be returned. If the fragment
        contains no elements that much the path None will be returned

        :param route: A string or a list of strings to look for
        :param xml_fragment: The xml fragment where the method will search
        :return: List of strings contained within the tags specified

        """
        if xml_fragment is None:
            raise ValueError('No xml provided to traverse')
        if type(route) is not list and type(route) is not str:
            raise TypeError('Path given should be either a string or list of '
                            'strings')
        elif type(route) is str:
            route = [route]

        texts = []
        route = [str(part) if type(part) is not str else part for part in route]
        tag_name = route[0]
        next_route = route[1:len(route)]
        elements = xml_fragment.findall(tag_name)
        if elements is None or len(elements) == 0:
            log.info('No element with that name. Returning []')
            return []
        if not next_route:
            for element in elements:
                if element.text is not None:
                    texts.append(element.text)
        else:
            for element in elements:
                texts += fetch_xml_field(next_route, element)
        return texts


# SEC
def filter_list_logs(auth_context=None, owner_id='', user_id='', event_type='',
                     action='', error=None, start=0, stop=0, limit=0,
                     newest=True, **kwargs):
    """
    Filter list logs.
    It checks for every resource if the owner has permissions for these logs.
    :param owner_id:
    :param user_id:
    :param event_type:
    :param action:
    :param error:
    :param start:
    :param stop:
    :param limit:
    :param newest:
    :param auth_context:
    :param kwargs:
    :return:
    """

    if auth_context.is_owner():
        events =  get_log_events(owner_id=owner_id, user_id=user_id,
                              event_type=event_type, action=action,
                              error=error, start=start, stop=stop,
                              limit=limit, newest=True, **kwargs)
        return events
    else:
        events = get_log_events(owner_id=owner_id, user_id=user_id,
                                event_type=event_type, action=action,
                                error=error, start=start, stop=stop,
                                limit=limit, newest=True, **kwargs)
        ret_list = list()
        # check permission per resource
        for event in events:
            event = filter_log_event(auth_context, event)
            if event:
                ret_list.append(event)
    return ret_list


def filter_log_event(auth_context, event):
    """
    Filter log event for rbac feature.
    For an owner return event.
    For members filter event per resource permission.
    :param auth_context:
    :param event:
    :return:
    """

    if auth_context.is_owner():
        return event
    else:
        # i don't like this filtering way but we are in a hurry!
        # shell, incident, deploy collectd, post deploy, enabling monitoring
        # update metric, update rule
        machines_list = []
        mids = []
        if 'machine_id' in event:
            for cloud in filter_list_clouds(auth_context, perm='read_logs'):
                machines = Machine.objects(cloud=cloud.get('id'))
                mids = [machine.id for machine in
                        filter_list_machines(auth_context,
                                             cloud_id=cloud.get('id'),
                                             machines=machines,
                                             perm='read_logs')]
            if mids:
                machines_list.extend(mids)

            if event['machine_id'] in machines_list:
                return event
        # tags
        elif 'action' in event and event['action'] == 'set_machine_tags':
            machine_id = urlparse(event['request_path']).path[1:].split('/')[-2]
            for cloud in filter_list_clouds(auth_context, perm='read_logs'):
                machines = Machine.objects(cloud=cloud.get('id'))
                mids = [machine.id for machine in
                        filter_list_machines(auth_context,
                                             cloud_id=cloud.get('id'),
                                             machines=machines,
                                             perm='read_logs')]
            machines_list.extend(mids)
            if machine_id in machines_list:
                return event
        # probe, create_machine
        elif 'cloud_id' in event:
            for cloud in filter_list_clouds(auth_context, perm='read_logs'):
                if event['cloud_id'] == cloud['id']:
                    return event
        # delete script
        elif 'script_id' in event:
            for script in filter_list_scripts(auth_context, perm='read_logs'):
                if event['script_id'] == script['id']:
                    return event
        # add_script
        elif 'action' in event and event['action'] == 'add_script':
            if 'response_body' in event and 'id' in event['response_body']:
                for script in filter_list_scripts(auth_context, perm='read_logs'):
                    if json.loads(event['response_body'])['id'] == script['id']:
                        return event
        # key add
        elif 'action' in event and event['action'] == 'add_key':
            if 'response_body' in event and 'id' in event['response_body']:
                for key in filter_list_keys(auth_context, perm='read_logs'):
                    if json.loads(event['response_body'])['id'] == key['id']:
                        return event
        # delete key
        elif 'action' in event and (event['action'] == 'delete_key'
                                    or event['action'] == 'edit_key'):
            key_id = urlparse(event['request_path']).path[1:].split('/')[-1]
            for key in filter_list_keys(auth_context, perm='read_logs'):
                if key_id == key['id']:
                    return event
        # generate keypair
        elif 'action' in event and event['action'] == 'generate_keypair':
            if event['user_id'] == auth_context.user.id:
                return event
        elif 'session_id' in event and event['user_id'] == auth_context.user.id:
            return event
        else:
            return


# SEC
def filter_list_clouds(auth_context, clouds=None, perm='read'):
    if clouds is None:
        clouds = list_clouds(auth_context.owner)
    for i in reversed(range(len(clouds))):
        cloud_id = clouds[i]['id']
        try:
            auth_context.check_perm('cloud', perm, cloud_id)
        except PolicyUnauthorizedError:
            clouds.pop(i)
    return clouds


# SEC
def filter_list_keys(auth_context, keys=None, perm='read'):
    """
    This function will make sure to check every key in the list provided
    from the arguments or the one returned from list_keys and filter out any
    key that the user is not authorized to view.
    # To ensure maximum
    # compatibility with the way that keys are saved in the database for now
    # the query for credentials will be based both on the name of the key (the
    # old id) and the _real_id (the id of every object in the database).
    :param auth_context:
    :param keys:
    :param perm:
    :return:
    """
    if keys is None:
        keys = list_keys(auth_context.owner)

    i = 0
    while i < len(keys):
        key = keys[i]
        key_id = key['id']

        try:
            auth_context.check_perm('key', perm, key_id)
        except PolicyUnauthorizedError:
            keys.pop(i)
        else:
            i += 1
    return keys


# SEC
def filter_list_machines(auth_context, cloud_id='', machines=None, perm='read'):
    try:
        auth_context.check_perm('cloud', 'read', cloud_id)
    except PolicyUnauthorizedError:
        return

    if machines is None:
        if not cloud_id:
            return []
        machines = list_machines(auth_context.owner, cloud_id)
    if not isinstance(machines, list):
        machines = list(machines)

    for i in reversed(range(len(machines))):
        machine_id = machines[i]['id']
        try:
            uuid = Machine.objects.get(cloud=cloud_id,
                                       machine_id=machine_id).id
        except me.DoesNotExist:
            uuid = ''

        try:
            auth_context.check_perm('machine', perm, uuid)
        except PolicyUnauthorizedError:
            machines.pop(i)

    return machines


# SEC
def filter_list_scripts(auth_context, scripts=None, perm='read'):
    if scripts is None:
        scripts = list_scripts(auth_context.owner)
    for i in reversed(range(len(scripts))):
        script_id = scripts[i]['id']

        try:
            auth_context.check_perm('script', perm, script_id)
        except PolicyUnauthorizedError:
            scripts.pop(i)
    return scripts


def list_scripts(user):
    scripts = Script.objects(owner=user, deleted__ne=True)
    script_objects = []
    for script in scripts:
        script_object = {}
        script_object["id"] = script.id
        script_object["name"] = script.name
        script_object["description"] = script.description
        script_object["entrypoint"] = script.entrypoint
        script_object["exec_type"] = script.exec_type
        script_object["extra"] = script.extra
        script_object["script"] = script.script
        script_object["tags"] = get_script_tags(user, script.id)
        script_objects.append(script_object)
    return script_objects


# SEC TODO
def filter_list_tags(auth_context, scripts=None, perm='read'):
    return {}


# SEC
def get_user_data(auth_context):
    """
    This function sends user's data to socket
    :param auth_context:
    :return: dict
    """
    user = auth_context.user
    curr_plan, promos = get_all_user_plan_info(user)
    orgs = [{
        'id': org.id,
        'name': org.name,
        'members': len(org.members),
        'isOwner': user in org.get_team('Owners').members,
        } for org in Organization.objects(members=user)]
    ret = {
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'username': user.username,
        'feedback': user.feedback.as_dict(),
        'has_pass': user.password is not None and user.password != '',
        'current_plan': curr_plan,
        'user_plans': get_subscription_history(user),
        'orgs': orgs}
    return ret


def validate_cronjob_entry(cronj_entry):
    try:
        for k, v in cronj_entry.items():
            if k == 'minute':
                crontab_parser(60).parse(v)
            elif k == 'hour':
                crontab_parser(24).parse(v)
            elif k == 'day_of_week':
                crontab_parser(7).parse(v)
            elif k == 'day_of_month':
                crontab_parser(31, 1).parse(v)
            elif k == 'month_of_year':
                crontab_parser(12, 1).parse(v)
    except Exception:
        raise InvalidCron()


def add_cronjob_entry(owner, params):
    """Add an entry to user cronjobs in the db"""
    name = params.get('name')
    if name is None or name == '':
        raise RequiredParameterMissingError('name')

    script_id = params.get('script_id', '')
    if script_id:
        # if script_id not in Script.objects(owner=owner).only('id'):
        #     raise BadRequestError("Script id is not one of user's scripts")
        try:
            Script.objects.get(
                Q(owner=owner) & (Q(id=script_id) | Q(name=script_id)))
        except me.DoesNotExist:
            raise ScriptNotFoundError('Script with id %s does not '
                                      'exist' % script_id)

    action = params.get('action', '')

    if action not in ['', 'reboot', 'destroy', 'start', 'shutdown']:
        raise BadRequestError("Action is not correct")

    pt_args = {k: v for k, v in params.items()
               if k in UserPeriodicTask.api_fields}
    pt_args.update({
        'owner': owner,
        'kwargs': {},
    })

    if params.get('action'):
        pt_args.update({
            'task': 'mist.core.tasks.group_machines_actions',
            'args': [owner.id, params.get('action'),
                     params.get('name'),
                     params.get('machines_per_cloud')],
        })
    else:
        pt_args.update({
            'task': 'mist.core.tasks.group_run_script',
            'args': [owner.id,
                     script_id,
                     params.get('machines_per_cloud')],
        })

    cronjob_type = params.get('cronjob_type')
    if cronjob_type not in ['crontab', 'interval', 'one_off']:
        raise BadRequestError('Cronjob type must be one off these '
                              '(crontab, interval, one_off)]')

    if cronjob_type == 'crontab' or cronjob_type == 'interval':
        future_date = params.get('expires')
    elif cronjob_type == 'one_off':
        future_date = params.get('cronjob_entry')

    try:
        future_date = datetime.datetime.strptime(future_date,
                                                 '%Y-%m-%d %H:%M:%S')
    except ValueError:
        raise BadRequestError('Expiration date value was not valid')
    now = datetime.datetime.now()
    if future_date < now:
        raise BadRequestError('Date of future task is in the past. Please'
                              ' contact Marty McFly')

    if cronjob_type == 'crontab':
        cronj_entry = json.loads(params.get('cronjob_entry', '[]'))
        validate_cronjob_entry(cronj_entry)
        pt_args.update({'crontab': UserPeriodicTask.UserCrontab(**cronj_entry)})

    elif cronjob_type == 'interval':
        cronj_entry = json.loads(params.get('cronjob_entry', '[]'))
        pt_args.update(
            {'interval': UserPeriodicTask.UserInterval(**cronj_entry)})

    elif cronjob_type == 'one_off':
        delta = future_date - now
        future_date += datetime.timedelta(minutes=1)
        interval = UserPeriodicTask.UserInterval(**{'period': 'seconds',
                                                    'every': delta.seconds})
        pt_args.update({'interval': interval,
                        'expires': future_date.strftime('%Y-%m-%d %H:%M:%S')
                        })

    ptask = UserPeriodicTask(**pt_args)

    # Check if the action succeeded and saved
    try:
        ptask.save()
    except ValidationError as e:
        raise BadRequestError({"msg": e.message, "errors": e.to_dict()})
    except NotUniqueError:
        raise CronjobNameExistsError()
    except OperationError:
        raise CronjobOperationError()
    return ptask


def edit_cronjob_entry(owner, cronjob_id, params):
    """Edit a cronjob entry in the db"""

    # Check if entry exists
    try:
        ptask = UserPeriodicTask.objects.get(id=cronjob_id, owner=owner)
    except UserPeriodicTask.DoesNotExist:
        raise PeriodicTaskNotFound()

    # Check if the user is authorized
    if ptask.owner != owner:
        raise PeriodicTaskAuthorizationFailure()

    script_id = params.get('script_id','')
    if script_id:
        # if script_id not in Script.objects(owner=owner).only('id'):
        #     raise BadRequestError("Script id is not one of user's scripts")
        try:
            Script.objects.get(
                Q(owner=owner) & (Q(id=script_id) | Q(name=script_id)))
        except me.DoesNotExist:
            raise ScriptNotFoundError('Script with id %s does not '
                                      'exist' % script_id)

    action = params.get('action','')
    if action not in ['', 'reboot', 'destroy', 'start', 'shutdown']:
        raise BadRequestError("Action is not correct")

    # check what the user previous has, script or action
    if ptask.script_id and params.get('action'):
        raise BadRequestError("You cannot change from script to action")
    if ptask.action and script_id:
        raise BadRequestError("You cannot change from action to script")

    pt_args = {k: v for k, v in params.items()
               if k in UserPeriodicTask.api_fields}

    name = params.get('name')
    if name is not None and name != '':
        pt_args.update({'name': name})

    if params.get('description'):
        pt_args.update({'description': params.get('description')})

    if params.get('enabled'):
        pt_args.update({'enabled': params.get('enabled')})

    if params.get('run_immediately'):
        pt_args.update({'run_immediately': params.get('run_immediately')})

    cronjob_type = params.get('cronjob_type')
    if cronjob_type not in ['crontab', 'interval', 'one_off']:
        raise BadRequestError('Cronjob type must be one off these '
                              '(crontab, interval, one_off)]')

    if cronjob_type == 'crontab' or cronjob_type == 'interval':
        future_date = params.get('expires')
    elif cronjob_type == 'one_off':
        future_date = params.get('cronjob_entry')

    try:
        future_date = datetime.datetime.strptime(future_date,
                                                 '%Y-%m-%d %H:%M:%S')
    except ValueError:
        raise BadRequestError('Expiration date value was not valid')
    now = datetime.datetime.now()
    if future_date < now:
        raise BadRequestError('Date of future task is in the past. Please'
                              ' contact Marty McFly')

    if params.get('action') or params.get('machines_per_cloud'):
        pt_args.update({'args': [owner, params.get('action', ptask.action),
                                 params.get('machines_per_cloud',
                                            ptask.machines_per_cloud)]})

    if params.get('script_id') or params.get('machines_per_cloud'):
        pt_args.update({'args': [owner, params.get('script_id',
                                                        ptask.script_id),
                                 params.get('machines_per_cloud',
                                            ptask.machines_per_cloud)]})

    if cronjob_type == 'crontab':
        cronj_entry = json.loads(params.get('cronjob_entry', '[]'))
        validate_cronjob_entry(cronj_entry)
        pt_args.update({'expires': future_date.strftime('%Y-%m-%d %H:%M:%S'),
                        'interval': None,
                        'crontab': UserPeriodicTask.UserCrontab(**cronj_entry)})

    elif cronjob_type == 'interval':
        cronj_entry = json.loads(params.get('cronjob_entry', '[]'))
        pt_args.update({'crontab': None,
                        'interval': UserPeriodicTask.UserInterval(**cronj_entry)})

    elif cronjob_type == 'one_off':
        delta = future_date - datetime.datetime.now()
        future_date += datetime.timedelta(minutes=1)
        interval = UserPeriodicTask.UserInterval(**{'period': 'seconds',
                                                    'every': delta.seconds})
        pt_args.update({'interval': interval,
                        'crontab': None,
                        'expires': future_date.strftime('%Y-%m-%d %H:%M:%S')
                        })

    try:
        ptask.update_validate(pt_args)
    except ValidationError as e:
        raise BadRequestError({"msg": e.message, "errors": e.to_dict()})

    return ptask


def modify_security_tags(auth_context, tags, resource=None):
    """
    This method splits the resources' tags in security and non-security
    groups. Security tags are part of team policies. Such tags should only
    be modified by organization owners in order to enforce team policies.
    If a team member attempts to edit a security tag, an UnauthorizedError
    will be thrown
    :param tags: the new tags dict
    :param resource: the resource on which the tags are going to be applied
    :return: False, if a security tag has been modified in the new tags
    dict by someone other than the organization owner, otherwise True
    """
    # private context
    if auth_context.org is None:
        return True

    if auth_context.is_owner():
        return True
    else:
        rtags = mist.core.tag.models.Tag.objects(owner=auth_context.owner.id,
                                                 resource=resource).\
                                                 only('key', 'value')
        rtags = {rtag.key: rtag.value for rtag in rtags}
        security_tags = auth_context.get_security_tags()
        # check whether the new tags tend to modify any of the security_tags
        for security_tag in security_tags:
            for key, value in security_tag.items():
                if key not in rtags.keys():
                    if key in tags.keys():
                        return False
                else:
                    if key not in tags.keys():
                        return False
                    elif value != tags[key]:
                        return False
        return True


def delete_security_tag(auth_context, tag_key):
    """
    This method checks whether the tag to be deleted belongs to the
    secure tags group
    :param tag_key: the key of the tag to be removed
    :return: False in case a security tag is about to be deleted
    """
    # private context
    if auth_context.org is None:
        return True

    if auth_context.is_owner():
        return True
    else:
        security_tags = auth_context.get_security_tags()
        for security_tag in security_tags:
            for key, value in security_tag.items():
                if key == tag_key:
                    return False
        return True
