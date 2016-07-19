import sys
import time
import logging
import argparse
import datetime

import pymongo
from zohocrm.crm import CRM

import httplib, urllib

from mist.core import config
from mist.core.user.models import User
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
}

#Users to be exluded
EXCLUDED = {
    'clopy@mist.io',
    'tester.mist.io@gmail.com',
    'muzurakis@gmail.com',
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
NEW_CONTACTS = []
ACCOUNTS =[]
ZOHO_TOKEN = config.ZOHO_TOKEN

crm = CRM(authtoken=ZOHO_TOKEN, scope="crmapi")

log = logging.getLogger(__name__)


def nice_date(tstamp):
    if not tstamp:
        return None
    try:
        return str(datetime.datetime.fromtimestamp(int(tstamp)))
    except:
        return 'ERROR'

def getRecordbyEmail(email):
    return crm.search_records('Email', email, selectColumns='contacts(First Name,Last Name,Email,Action Score,Events)')


def clear_str(text):
    for ch in [",`*_{}[]()>+-!$?"]:
        if ch in text:
            text = text.replace(ch,"")
    return text


def push_people(pushall=False):
    count = 0
    started = time.time()

    for user in User.objects.all():
        if pushall:
            try:
                if not user.email in EXCLUDED:
                    push_user(user,pushall)
                else:
                    pass
            except Exception as exc:
                log.error("Exception while pushing people info: %r", exc)
                pass
            count += 1
        else:
            if user.id in USERS:
                push_user(user)
                count += 1

    if ACCOUNTS and (len(ACCOUNTS) <= 100):
        crm.insert_records('Accounts', ACCOUNTS)
        
    elif ACCOUNTS and (len(ACCOUNTS) > 100):
        splitlist = [ACCOUNTS[x:x+100] for x in range(0, len(ACCOUNTS),100)]
        for accounts in splitlist:
            crm.insert_records('Accounts', accounts, {'duplicateCheck':'2'})
    log.info("Accounts: Pushed info for %d users in %.2f seconds.",
             count, time.time() - started)
    zoho_accounts = []
    for y in range (1, 200001, 200):
        tmp_accounts = crm.get_records('(Account Name,Account Site)', {'fromIndex':y,'toIndex':y+199})
        if tmp_accounts == []:
           break
        for tmp_account in tmp_accounts:
            zoho_accounts.append(tmp_account)

    for zoho_account in zoho_accounts:
        for contact in NEW_CONTACTS:
            if zoho_account['Account Site'] == contact['Email']:
                contact['ACCOUNTID'] = zoho_account['ACCOUNTID']

    if NEW_CONTACTS and (len(NEW_CONTACTS) <= 100):
        crm.insert_records('Contacts', NEW_CONTACTS)
    elif NEW_CONTACTS and (len(NEW_CONTACTS) > 100):
        splitlist = [NEW_CONTACTS[x:x+100] for x in range(0, len(NEW_CONTACTS),100)]
        for contacts in splitlist:
            crm.insert_records('Contacts', contacts, {'duplicateCheck':'2'})
    log.info("Contacts: Pushed info for %d users in %.2f seconds.",
             count, time.time() - started)


def push_user(user,pushall=False):

    if user.first_name:
        first_name = user.first_name.encode('utf-8')
        first_name = first_name.decode('unicode_escape').encode('ascii','ignore')
    else:
        first_name = '.'

    if user.last_name:
        last_name = user.last_name.encode('utf-8')
        last_name = last_name.decode('unicode_escape').encode('ascii','ignore')
    else:
        last_name = '.'

    name = first_name + ' ' + last_name
    if name == '. .':
        name = user.email

    try:
        plan = user.plans.get_curr_plan().title
    except:
        plan = ''

    if user.requested_demo:
        demo = True
    else:
        demo = False

    contact = {
            u"First Name" : first_name,
            u"Last Name" : last_name,
            u"Email" : user.email,
            u"Registration Date" : nice_date(user.registration_date) or nice_date(time.time()),
            u"Requested Demo": demo,
            u"Source": 'SaaS',
            u"Clouds": Cloud.objects(owner=user).count(),
            u"Last Seen": nice_date(user.last_login) or nice_date(time.time()),
            u"Monitored": user.count_mon_machines(),
            u"Plan": plan
    }

    account = {
            u"Account Name" : name,
            u"Account Site" : user.email
    }

    NEW_CONTACTS.append(contact)
    ACCOUNTS.append(account)
    log.debug("Processed info for %s.", user.email)


def push_events(start=0, end=0):
    if not start:
        start = time.time() - 60 * 60 * 24
    stop = end

    count, skipped, error = 0, 0, 0
    log.info("Will scan through events from %s until %s",
             nice_date(start), nice_date(stop))
    for event in get_log_events(start=start, stop=stop, newest=False):
        try:
            try:
                user_id = event['user_id']
            except:
                user_id = ''
            if not user_id:
                continue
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

        if user_id and user_id not in USERS:
            USERS.append(user_id)
        count += 1
    log.info("Scanned %d log entries in %.2f seconds. "
             "ok/skipped/error/total: %s/%s/%s/%s",
             count, time.time() - stop,
             count, skipped, error, count + skipped + error)
    return stop


def main():
    parser = argparse.ArgumentParser(
        description="Push user info to zoho."
    )
    parser.add_argument(
        '-s', '--start', type=float,
        help=("Parse logged events since this timestamp. If not provided, it "
              "will look for a file 'zoho_last_run' in current working "
              "directory, otherwise it will default to one hour ago).")
    )
    parser.add_argument('-v', '--verbose', action='store_true',
                        help="Set log level to debug")
    parser.add_argument('-p', '--push_users', action='store_true',
                        help="Push all users")
    parser.add_argument('-e', '--end', type=float,
                        help="Parse logged events until this timestamp")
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
            start = float(open("zoho_last_run").read())
        except Exception as exc:
            log.warning("Couldn't read last run tstamp from file in cwd: %r",
                        exc)
            start = time.time() - 86400

    if args.end:
        end = args.end
    else:
        end = time.time()

    if not pushall:
        try:
            stop = push_events(start,end)
        except Exception as exc:
            log.critical("Error pushing events: %r", exc)
        else:
            try:
                open("zoho_last_run", "w").write(str(stop))
            except Exception as exc:
                log.error("Error saving last run timestamp: %r", exc)

    try:
        push_people(pushall)
    except Exception as exc:
        log.critical("Error pushing people: %r", exc)



if __name__ == "__main__":
    main()
