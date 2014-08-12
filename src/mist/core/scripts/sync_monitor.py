import logging
import requests
import json

from mist.core import config
import sys

from mist.core.model import get_all_users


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
    for user in get_all_users():
        for backend in user.backends.values():
            for machine in backend.machines.values():
                if machine.hasMonitoring:
                    if machine.uuid:
                        data[machine.uuid] = {
                            'collectd_password': machine.collectd_password,
                            'rules': {},
                        }
                    else:
                        log.error("Found machine without uuid")
        for rule_id, rule in user.rules.items():
            uuid = ""
            if rule.backend in user.backends:
                backend = user.backends[rule.backend]
                if rule.machine in backend.machines:
                    uuid = backend.machines[rule.machine].uuid
            if uuid not in data:
                log.error("We found a rule for a non existing machine...")
                continue
            data[uuid]['rules'][rule_id] = {
                'metric': rule.metric,
                'operator': rule.operator,
                'value': rule.value,
                'aggregate': rule.aggregate,
                'reminder_offset': rule.reminder_offset,
            }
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
