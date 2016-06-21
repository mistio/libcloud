import sys
import time
import logging
import argparse
import datetime

import pymongo
import mixpanel

import httplib, urllib

from mist.core import config
from mist.core.user.models import User, Organization, Team
from mist.core.cloud.models import Cloud, Machine
from mist.core.keypair.models import Keypair
from mist.core.helpers import get_log_events

# Events to be pushed.
EVENTS = {
    'request': (
        'add_cloud',
        'delete_cloud',
        'enable_cloud',
        'disable_cloud',
        'generate_keypair',
        'add_key',
        'delete_key',
        'edit_key',
        'create_machine',
        'destroy_machine',
        'reboot_machine',
        'associate_key',
        'disassociate_key',
        'enable_monitoring',
        'disable_monitoring',
        'update_rule',
        'delete_rule',
        'login',
        'register',
        'logout',
        'purchase_plan',
        'set_password',
        'run_script',
        'add_script',
        'delete_script',
        'edit_team',
        'delete_team',
        'add_team',
        'invite_member_to_team',
        'delete_member_from_team',
        'create_organization',
        'edit_team_policy',
        'revoke_session',
        'reset_password',
        'set_machine_tags',
        'star_image',
        'create_token',
        'revoke_token',
    ),
    'incident': (
        'login_rate_limiting',
        'rule_triggered',
        'rule_untriggered',
    ),
    'session': (
        'connect',
        'disconnect',
    ),
    'shell': (
        'open',
        'close',
    )
}

#Users to be exluded
EXCLUDED = {
    'muzurakis@gmail.com',
    'clopy@mist.io',
    'tester.mist.io@gmail.com',
    'clopy@unweb.me',
    'mgogoulos@gmail.com',
    'mgogoulos@mist.io',
    'mgogoulos@unweb.me',
    'commixon@gmail.com',
    'bluebusforever@gmail.com',
    'loukasc@mist.io',
    'youtsop@gmail.com',
    'gtsop.junk@gmail.com',
    'dimrozakis@gmail.com',
    'dimrozakis@mist.io',
    'dr@mist.io',
    'screwdriver@riseup.net',
    'zorid@riseup.net',
    'igua@riseup.net',
    'el06077@mail.ntua.gr',
    'demo@mist.io',
    'cpsaltis@mist.io',
    'chpsaltis@gmail.com',
    'ananos.priv@mist.io',
    'ananos@cc.ece.ntua.gr',
    'ananos@ece.ntua.gr',
    'ananos@cslab.ece.ntua.gr',
    'ananos@unweb.me',
    'ananos@mist.io',
    'dimo@unweb.me',
    'dimo@mist.io',
    'dimo@timebit.io',
    'dimo@indy.gr',
    'gtsop@mist.io',
    'd@tsiou.gr',
    'info@peroulaki.gr',
    'pr.tester.mist.io@gmail',
}

USERS = []

log = logging.getLogger(__name__)


def nice_date(tstamp):
    if not tstamp:
        return None
    try:
        return str(datetime.datetime.fromtimestamp(int(tstamp)))
    except:
        return 'ERROR'


def push_people(mp=None, pushall=False):
    if mp is None:
        mp = mixpanel.Mixpanel(config.MIXPANEL_TOKEN)
    count = 0
    started = time.time()
    for user in User.objects.all():
        if pushall:
            try:
                push_user(user)
            except Exception as exc:
                log.error("Exception while pushing people info: %r", exc)
                continue
            count += 1
        else:
            if user.id in USERS:
                push_user(user)
                count += 1
    log.info("Pushed info for %d users in %.2f seconds.",
             count, time.time() - started)


def push_user(user,mp=None):
    if mp is None:
        mp = mixpanel.Mixpanel(config.MIXPANEL_TOKEN)

    clouds = Cloud.objects(owner=user)
    keypairs = Keypair.objects(owner=user)


    if not user.plans:
        plan = ''
        trial = False
        expiration = ''
    else:
        plan = user.plans[-1].title
        expiration = user.plans[-1].expiration
        if user.plans[-1].isTrial:
            trial = True
        else:
            trial = False

    orgs = Organization.objects(members=user)
    team_count = 0
    organizations = []
    teams = []
    total_machine_count = 0

    #for users before migration to orgs
    if user.total_machine_count:
        total_machine_count += user.total_machine_count

    for org in orgs:
        team_count += org.teams.count()
        if org.total_machine_count:
            total_machine_count += org.total_machine_count
        organizations.append(org.name)
        for team in org.teams:
            teams.append(team.name)

    if user.requested_demo:
        demo = True
    else:
        demo = False


    mp.people_set(user.id, {
        '$email': user.email,
        '$first_name': user.first_name,
        '$last_name': user.last_name,
        'Requested demo': demo,
        'Status': user.status,
        'Clouds': clouds.count(),
        'Organizations Count': orgs.count(),
        'Organizations': organizations,
        'Team Count': team_count,
        'Teams': teams,
        'Keypairs': keypairs.count(),
        'Machines': total_machine_count,
        'Monitored': user.count_mon_machines(),
        'Rules': len(user.rules),
        'Registration date': nice_date(user.registration_date),
        'Activation date': nice_date(user.activation_date),
        'Last login': nice_date(user.last_login),
        'Role': user.role or 'user',
        'Plan': plan,
        'Trial': trial,
        'Expiration': expiration,
    })
    log.debug("Pushed info for %s.", user.email)


def push_events(start=0, mp=None):
    if mp is None:
        mp = mixpanel.Mixpanel(config.MIXPANEL_TOKEN)
    if not start:
        start = time.time() - 60 * 60 * 24
    stop = time.time()

    count, skipped, error = 0, 0, 0
    log.info("Will scan through and push events from %s until %s",
             nice_date(start), nice_date(stop))
    for event in get_log_events(start=start, stop=stop, newest=False):
        try:
            user_id = event['user_id']
        except:
            try:
                user = User.objects(email=event['email'])[0]
                user_id = user.id
            except:
                continue

        try:
            etype = event['type']
            action = event.pop('action')
        except KeyError as exc:
            log.error("Required param missing from event dict: %s", exc)
            error += 1
            continue

        try:
            email = event['email']
        except:
            email = ''

        if not ((user_id or email) and etype in EVENTS and action in EVENTS[etype]) or email in EXCLUDED:
            log.warning("Will not push event with (email, type, action) -> "
                        "(%s, %s, %s)", email, etype, action)
            skipped += 1
            continue
        ename = action.capitalize().replace('_', ' ')

        #make shell event prettier
        if (ename == "Open") or (ename == "Close"):
            ename += " Shell"

        try:
            if user_id not in USERS:
                USERS.append(user_id)

            mp.track(user_id, ename, event)
            if action == 'connect':
                mp.people_set(user_id, {
                    'Last Connected': nice_date(event['time']),
                })

            if config.GOOGLE_ANALYTICS_ID:
                #Google Analytics events
                if etype == "session":
                    continue

                if event['error']:
                    result = 'Failed'
                else:
                    result = 'Success'

                user = User.objects.get(email=email)
                params = urllib.urlencode({
                    'v': 1,
                    'tid': config.GOOGLE_ANALYTICS_ID,
                    'cid': user.get_external_id('ga'),
                    't': 'pageview',
                    'dp': ename + '/' + result,
                })
                connection = httplib.HTTPConnection('www.google-analytics.com')
                connection.request('POST', '/collect', params)

                #Google Analytics pageviews
                params = urllib.urlencode({
                    'v': 1,
                    'tid': config.GOOGLE_ANALYTICS_ID,
                    'cid': user.get_external_id('ga'),
                    't': 'event',
                    'ec': ename,
                    'ea': result,

                })
                connection = httplib.HTTPConnection('www.google-analytics.com')
                connection.request('POST', '/collect', params)

        except Exception as exc:
            log.error("Error pushing log entry %s, %s, %s: %r",
                      email, ename, event, exc)
            error += 1
            continue
        log.debug("Pushed log entry %s, %s, %s", email, ename, event)
        count += 1
    log.info("Pushed %d log entries in %.2f seconds. "
             "ok/skipped/error/total: %s/%s/%s/%s",
             count, time.time() - stop,
             count, skipped, error, count + skipped + error)
    return stop


def main():
    parser = argparse.ArgumentParser(
        description="Push events and user info to mixpanel."
    )
    parser.add_argument(
        '-s', '--start', type=float,
        help=("Parse logged events since this timestamp. If not provided, it "
              "will look for a file 'mixpanel_last_run' in current working "
              "directory, otherwise it will default to one hour ago).")
    )
    parser.add_argument('-v', '--verbose', action='store_true',
                        help="Set log level to debug")
    parser.add_argument('-p', '--push_users', action='store_true',
                        help="Push all users")
    args = parser.parse_args()

    if args.push_users:
        pushall = True
    else:
        pushall = False

    log.setLevel(logging.DEBUG if args.verbose else logging.INFO)
    log.addHandler(logging.StreamHandler())

    if args.start:
        start = args.start
    else:
        try:
            start = float(open("mixpanel_last_run").read())
        except Exception as exc:
            log.warning("Couldn't read last run tstamp from file in cwd: %r",
                        exc)
            start = time.time() - 3600

    if not config.MIXPANEL_TOKEN:
        log.critical("Parameter config.MIXPANEL_TOKEN not configured.")
        sys.exit(1)
    mp = mixpanel.Mixpanel(config.MIXPANEL_TOKEN)

    try:
        stop = push_events(start, mp)
    except Exception as exc:
        log.critical("Error pushing events: %r", exc)
    else:
        try:
            open("mixpanel_last_run", "w").write(str(stop))
        except Exception as exc:
            log.error("Error saving last run timestamp: %r", exc)

    try:
        push_people(mp, pushall)
    except Exception as exc:
        log.critical("Error pushing people: %r", exc)



if __name__ == "__main__":
    main()
