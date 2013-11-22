"""Mist Core Methods

Here is where all the logic exists. All operations are implemented here.
They use model classes defined in mist.core.methods.

Here there should be no references to request, session, http redirects,
mongo, memcache. Request and session are pyramid related and only
referenced in views. Mongo and memcache are persistance related and
only referenced in dal. Here there should only exist pure python
functions operating on objects imported from mist.core.methods.

"""


from mist.core.helpers import send_email

from mist.io.exceptions import *
from mist.core.exceptions import *
from mist.core import config


def enable_monitoring(user, backend_id, machine_id, name='',
                      dns_name='', public_ips=None):
    """Enable monitoring for a machine.

    * Notifies monitor server to enable monitoring for machine.
    * Adds the machine on the monitored machines dict of the backend and adds
      a uuid entry in user2uuid.

    """

    log.info("%s: Enabling monitoring for machine '%s' in backend '%s'.",
             user.email, machine_id, backend_id)

    # check if monitoring already enabled
    if machine_id in user.backends[backend_id].machines:
        machine = user.backends[backend_id].machines[machine_id]
        if machine.hasMonitoring:
            raise BadRequestError("Machine already has monitoring enabled.")

    # check if plan allows to enable monitoring
    plan = user.plans.get_curr_plan()
    if plan is None:
        PaymentRequiredError("Please upgrade to a plan to enable monitoring.")
    if plan.has_expired():
        PaymentRequiredError("Plan has expired. Please upgrade to a plan "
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

    # prepare the machine object
    machine = MonMachine()
    machine.uuid = hex(getrandbits(128))[2:-1]
    machine.collectd_password = hex(getrandbits(64))[2:-1]
    machine.monitor_server = choose_monitor_server(mongo_uri)
    machine.dns_name = dns_name
    machine.name = name
    machine.public_ips = public_ips
    machine.hasMonitoring = True

    # attempt to contact monitor server and enable monitoring for the machine
    monitor_url = urlparse.urlparse(machine.monitor_server['uri']).hostname
    payload = {
        'uuid': machine.uuid,
        'passwd': machine.collectd_password,
        'monitor_server': monitor_url
    }
    try:
        req = requests.put(monitor_server['uri'] + "/machines", params=payload)
        if req.status_code == 200:
            log.info("Added machine to monitor server.")
        elif req.status_code == 409:
            log.info("Machine already exists in monitor server.")
            # continue since for some reason it didn't exist in our db
        else:
            raise MonitorServerUnavailableError()
    except:
        raise MonitorServerUnavailableError()

    # since we succesfully added the machine to the monitor server, save to db
    # also create an entry in user2uuid
    with user.lock_n_load():
        user.backends[backend_id].machines[machine_id] = machine
        uuid_entry = user.get_uuid_entry()
        uuid_entry.machine_list.append(machine.uuid)
        uuid._entry.save()
        user.save()
        log.debug("Updating user %s monitor information in mongo.", user.email)

    log_event(user.email, action='enableMon', backendId=backend_id,
              machineId=machine_id, payload=payload)

    # FIXME: push dummy rule
    #~ ret = push_dummy_rule(user, backend_id, machine_id)
    #~ if ret != 0:
        #~ log.error("Cannot post dummy rule to mist.monitor")
#~
    #~ log.debug("enable user backends = %s" % user.get('backends', None))
#~
    #~ return payload


def disable_monitoring(user, backend_id, machine_id):
    """Disable monitoring for a machine.

    * Notifies monitor server to disable monitoring for machine.
    * Deletes all rules for machine from db. Rules on monitor server were
      automatically deleted on monitor when disabling monitoring.
    * Unsets the hasMonitoring flag for the machine on db and deletes the uuid
      entry on user2uuid.

    """

    log.info("%s: Disabling monitoring for machine '%s' in backend '%s'.",
             user.email, machine_id, backend_id)

    # check if machine has monitoring enabled
    machine = user.backends[backend_id].machines[machine_id]
    if not machine.hasMonitoring:
        raise BadRequestError("Machine doesn't appear to have "
                              "monitoring enabled.")

    # tell monitor server to no longer monitor this uuid
    try:
        url = "%s/machines/%s" % (machine.monitor_server.uri, machine.uuid)
        req = requests.delete(url)
        if req.status_code != 200:  # FIXME: handle this better
            log.error("Monitor server bad response in disable_monitoring")
            raise MonitorServerUnavailableError()
        log.debug("Monitor server good response in disable_monitoring")
    except Exception as e:
        log.error("Exception %s while asking monitor server in "
                  "disable_monitoring", e)
        raise MonitorServerUnavailableError()

    # since we succesfully disabled in monitor server, update local database
    with user.lock_n_load():
        # delete rules
        ids_to_delete = [rule_id for rule_id in user.rules
                         if user.rules[rule_id].uuid == machine.uuid]
        for rule_id in ids_to_delete:
            del user.rules[rule_id]
        # update monitoring information
        machine.hasMonitoring = False
        user.save()
        # delete uuid_entry
        uuid_entry = user.get_uuid_entry()
        if machine.uuid in uuid_entry.machine_list:
            uuid_entry.machine_list.remove(machine.uuid)
            uuid_entry.save()
        else:
            log.error("While disabling monitoring, couldn't find uuid in "
                      "user2uuid table.")

    log_event(user.email, action='disableMon', backendId=backend_id,
              machineId=machine_id)


def disable_monitoring_all(user):
    for backend_id in user.backends:
        backend = user.backends[backend_id]
        for machine_id in backend.machines:
            machine = backend.machines[machine_id]
            if machine.hasMonitoring:
                disable_monitoring(user, backend_id, machine_id)


def give_trial(user, plan_title, days=15):
    trial_plan = None
    for plan in PLANS:
        if plan_title == plan['title']:
            trial_plan = plan
    if not trial_plan:
        raise NotFoundError("Plan doesn't exist.")

    new_plan = Plan()
    new_plan.title = plan['title']
    new_plan.machine_limit = plan['machine_limit']
    new_plan.started = time()
    new_plan.extend(days)
    new_plan.isTrial = True
    with user.lock_n_load(self):
        user.plans.append(new_plan)
        user.save()

def cancel_plan(user):
    user_plans = user.get('plans', [])
    customerId = user.get('customerId','')
    if not user.plans:
        raise BadRequestError("user doesn't appear to have any plans.")
    if not user.customerId:
        raise BadRequestError("user doesn't appear to have any paid plans.")
    try:
        cu = stripe.Customer.retrieve(customerId)
        cancel = cu.cancel_subscription(at_period_end=True)
        period_end = cancel.get('current_period_end')
        # plan will be cancelled at end of period
        with user.lock_n_load():
            user.plans[-1].expiration = period_end
            user.save()
    except Exception as e:
        raise ServiceUnavailableError("stripe error: %r" % e)

def purchase_plan(user, plan_title, card=''):
    if plan_title not in (plan['title'] for plan in config.PLANS):
        raise NotFoundError("Plan '%s' not found." % plan_title)

    # find plan
    for plan in config.PLANS:
        if plan_title == plan['title']:
            break

    limit = plan['machine_limit']
    mon_count = get_mon_count(user)

    if mon_count > limit:
        raise MethodNotAllowedError("You have %d monnitored machines, but the "
                                    "new plan allows only %d."
                                    % (mon_count, limit))

    stripe.api_key = config.STRIPE_SECRET_APIKEY
    if user.customerId:
        #retrieve user and update plan
        if card:
            customer = stripe.Customer.retrieve(user.customerId)
            customer.update_subscription(
                plan = plan['title'],
                card = card
            )
        else:
            customer = stripe.Customer.retrieve(user.customerId)
            customer.update_subscription(
                plan = plan['title']
            )
    else:
        #create user
        customer = stripe.Customer.create(
            description = user.email,
            email = user.email,
            card = card,
            plan = plan['title']
        )

    with user.lock_n_load():
        user.customerId = customer.id
        user.card = customer['cards']['data'][0]['last4']
        ####

        # expire previous plan, if it exists
        if user.plans:
            user.plans[-1].expiration = time()
        new_plan = Plan()
        new_plan.title = plan['title']
        new_plan.machine_limit = plan['machine_limit']
        new_plan.started = time()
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


def get_stats(user, backend_id, machine_id,
              start='', stop='', step='', expression=''):
    """Get all monitor data for this machine

    We contact the monitor server to get all collected data for a certain
    machine. We send tha data to the client to draw them (js).

    """
    machine = user.backends[backend_id].machines[machine_id]
    if not machine.hasMonitoring:
        raise MethodNotAllowedError("Machine doesn't have monitoring enabled.")
    if not machine.monitor_server:
        raise NotFoundError("Monitor server not found.")

    uri = "%s/machines/%s/stats" % (machine.monitor_server.uri, machine.uuid)
    args = ""
    if expression:
        args += "expression=%s" % expression
    if start:
        args += "start=%s" % start
    if stop:
        args += "stop=%s" % stop
    if step:
        args += "step=%s" % step
    if args:
        uri += "?%s" % args
    try:
        ret = requests.get(uri, timeout=8)
        return ret.json()
    except Exception as exc:
        log.error("Stats not found: %s", exc)
        return ServiceUnavailableError()


def get_loadavg(user, backend_id, machine_id, start='', stop=''):
    """Get the loadavg png displayed in the machines list view."""
    machine = user.backends[backend_id].machines[machine_id]
    if not machine.hasMonitoring:
        raise MethodNotAllowedError("Machine doesn't have monitoring enabled.")
    if not machine.monitor_server:
        raise NotFoundError("Monitor server not found.")

    uri = "%s/machines/%s/loadavg" % (machine.monitor_server.uri, machine.uuid)
    args = ""
    if start:
        args += "start=%s" % start
    if stop:
        args += "stop=%s" % stop
    if args:
        uri += "?%s" % args
    try:
        ret = requests.get(uri, timeout=8)
        headers = {'Content-type': 'image/png', 'Accept': '*/*'}
        ret = requests.get(str(ret.json()), headers=headers)
        return ret.content
    except Exception as exc:
        log.error("Load average png not found: %s", exc)
        return ServiceUnavailableError()
