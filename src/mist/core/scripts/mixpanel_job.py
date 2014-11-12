import sys
import time
import logging
import argparse
import datetime

import pymongo
import mixpanel


from mist.core import config
from mist.core.model import get_all_users


# Events to be pushed. If mapped to '', they won't be pushed, else they will
# be pushed with given name. If not in dict, they will be pushed capitalized
# and underscores will be replaced by spaces.
EVENTS = {
    'add_backend': 'Add backend',
    'delete_backend': 'Delete backend',
    'add_key': 'Add keypair',
    'delete_key': 'Delete keypair',
    'create_machine': 'Create machine',
    'destroy_machine': 'Destroy machine',
    'associate_key': 'Associate key',
    'disassociate_key': 'Disassociate key',
    'enableMon': 'Enable monitoring',
    'disableMon': 'Disable monitoring',
    'bad_login': '',
}


log = logging.getLogger(__name__)


def nice_date(tstamp):
    if not tstamp:
        return None
    try:
        return str(datetime.datetime.fromtimestamp(int(tstamp)))
    except:
        return 'ERROR'


def push_people(mp=None):
    if mp is None:
        mp = mixpanel.Mixpanel(config.MIXPANEL_TOKEN)
    count = 0
    for user in get_all_users():
        try:
            mp.people_set(user.email, {
                '$email': user.email,
                '$first_name': user.first_name,
                '$last_name': user.last_name,
                'Status': user.status,
                'Backends': len(user.backends),
                'Keypairs': len(user.keypairs),
                'Machines': user.total_machine_count,
                'Monitored': sum([machine.hasMonitoring
                                  for backend in user.backends.values()
                                  for machine in backend.machines.values()]),
                'Rules': len(user.rules),
                'Registration date': nice_date(user.registration_date),
                'Activation date': nice_date(user.activation_date),
                'Last login': nice_date(user.last_login),
            })
        except Exception as exc:
            log.error("Exception while pushing people info: %r", exc)
            continue
        log.debug("Pushed info for %s.", user.email)
        count += 1
    log.info("Pushed info for %d users.", count)


def push_events(since=0, mp=None):
    if mp is None:
        mp = mixpanel.Mixpanel(config.MIXPANEL_TOKEN)
    if not since:
        since = time.time() - 60 * 60 * 24
    conn = pymongo.MongoClient(config.MONGO_URI)
    coll = conn['mist'].logging
    count = 0
    last = time.time()
    for entry in coll.find({'mode': 'method_logging',
                            'time': {'$gt': since}}).sort('time'):
        try:
            email = entry.pop('email')
            event = entry.pop('action')
            if event in EVENTS:
                event = EVENTS[event]
                if not event:
                    continue
            else:
                event = event.capitalize().replace('_', ' ')
            entry.pop('mode')
            entry.pop('_id')
            last = entry.get('time')
            mp.track(email, event, entry)
        except Exception as exc:
            log.error("Error pushing log entry: %r", exc)
            continue
        log.debug("Pushed log entry %s for %s.", event, email)
        count += 1
    conn.close()
    log.info("Pushed %d log entries.", count)
    return last


def main():
    parser = argparse.ArgumentParser(
        description="Push events and user info to mixpanel."
    )
    parser.add_argument(
        '-s', '--since', type=float,
        help=("Parse logged events since this timestamp. If not provided, it "
              "will look for a file 'mixpanel_last_run' in current working "
              "directory, otherwise it will default to one hour ago).")
    )
    args = parser.parse_args()
    if args.since:
        since = args.since
    else:
        try:
            since = float(open("mixpanel_last_run").read())
        except Exception as exc:
            log.warning("Couldn't read last run tstamp from file in cwd: %r",
                        exc)
            since = time.time() - 3600

    log.setLevel(logging.INFO)
    log_handler = logging.StreamHandler()
    log.addHandler(log_handler)

    if not config.MIXPANEL_TOKEN:
        log.critical("Parameter config.MIXPANEL_TOKEN not configured.")
        sys.exit(1)
    mp = mixpanel.Mixpanel(config.MIXPANEL_TOKEN)

    try:
        push_people(mp)
    except Exception as exc:
        log.error("Error pushing people: %r", exc)
    try:
        since = push_events(since, mp)
    except Exception as exc:
        log.error("Error pushing events: %r", exc)
    try:
        open("mixpanel_last_run", "w").write(str(since))
    except Exception as exc:
        log.error("Error saving last run timestamp: %r", exc)


if __name__ == "__main__":
    main()
