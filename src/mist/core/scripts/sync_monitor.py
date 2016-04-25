import logging
import requests
import json

from mist.core import config
import sys

from mist.core.user.models import User, Rule
from mist.core.cloud.models import Cloud, Machine

log = logging.getLogger(__name__)


def reset(key):
    """Make a reset HTTP request to monitor server.

    This will create a dict containing all machines with enabled monitoring
    and their rules and will send it to monitor. Monitor will drop his data,
    import all data sent to him and restart collectd.

    This is irreversible. A special key is required that must be set in
    settings.py of mist.monitor in the monitor server.

    """

    # create data payload
    data = {}
    for user in User.objects.all():
        for cloud in Cloud.objects(owner=user):
            for machine in Machine.objects(cloud=cloud, hasMonitoring=True):
                data[machine.id] = {
                    'collectd_password': machine.collectd_password,
                    'rules': {},
                }
        for rule_id, rule in user.rules.items():
            if not isinstance(rule, Rule):
                user.rules.pop(rule_id)
                continue
            try:
                machine = Machine.objects.get(cloud=rule.cloud,
                                              machine_id=rule.machine,
                                              hasMonitoring=True)
            except Machine.DoesNotExist:
                user.rules.pop(rule_id)
                continue
            data[machine.id]['rules'][rule_id] = {
                'metric': rule.metric,
                'operator': rule.operator,
                'value': rule.value,
                'aggregate': rule.aggregate,
                'reminder_offset': rule.reminder_offset,
            }
        user.save()
    print_data(data)
    ## # send request
    resp = requests.post(
        "%s/reset" % (config.MONITOR_URI),
        headers={'Content-type': 'application/json', 'Accept': 'text/plain'},
        data=json.dumps({'data': data, 'key': key})
    )
    return resp


def print_data(data):
    i = 0
    for uuid, machine_dict in data.iteritems():
        i += 1
        print "%d) '%s': {" % (i, uuid)
        print "  collectd_password: '%s'" % machine_dict['collectd_password']
        if 'rules' in machine_dict:
            print "  rules: {"
            for rule_id, rule_dict in machine_dict['rules'].iteritems():
                print "    '%s': {" % rule_id
                for key in ['metric', 'operator', 'value', 'aggregate',
                            'reminder_offset']:
                    print "      %s: '%s'" % (key, rule_dict[key])
                print "    }"
            print "  }"
        print "}"


if __name__ == "__main__":
    while True:
        print
        print "WARNING: This will erase all monitor's data with cores."
        resp = raw_input("Are you feeling lucky punk? [y/N] ")
        if resp in ['n', 'N', '']:
            sys.exit(0)
        if resp not in ['y', 'Y']:
            continue
        resp = raw_input("Well, are you? [y/N] ")
        if resp in ['n', 'N', '']:
            sys.exit(0)
        if resp in ['y', 'Y']:
            break
    key = raw_input("Enter reset key: ")
    resp = reset(key)
    print resp
