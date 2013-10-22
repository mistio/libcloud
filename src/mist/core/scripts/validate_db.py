"""Validate DB Script

 * Cross-checks monitored machines with monitor server.
 * Cross-checks rules with monitored machines.
 * Cross-checks keypairs.

 Try running it like this:
 $ cd mist.core
 $ ./bin/cloudpy -c "%run src/mist/core/scripts/validate_db.py -a"

 use --help for a list of all available options
"""


# Useful note: If testing from local machine but you want to test with
# dev server's data, do the following to your local machine:
#
# echo "127.0.0.1	monitor-2.mist.io" >> /etc/hosts
# ssh -L 27017:localhost:27017 -L 6545:198.100.161.237:6545 mist@core-2.mist.io
#
# That creates ssh forwarded ports, so localhost:27017 is now dev's mongo,
# and monitor-2.mist.io resolves as localhost, and localhost's port 6545
# is redirected to the monitor server. This way you can run the script
# as if you were in dev.mist.io


import sys
import logging as log
import requests
import argparse
from time import time


from pymongo import MongoClient


CORE_URI = 'https://dev.mist.io'
CORE_USER = ''
CORE_PASS = ''
MONGO_URI = 'localhost:27017'


class Printer(object):
    """Provides nested output formatting."""
    erase = '\x1b[2K'

    def __init__(self, no_status_bar=False):
        self.headers = []
        self.printed = 0
        self.footers = []
        self.no_status_bar = no_status_bar

    def add_header(self, string):
        self.headers.append(string)

    def pop_header(self):
        self.headers.pop()
        if self.printed > len(self.headers):
            self.printed = len(self.headers)

    def write(self, string):
        if not self.no_status_bar:
            print self.erase, "\r",
        if self.printed < len(self.headers):
            i = 0
            for header in self.headers[self.printed:]:
                print "  " * (self.printed + i) + header
                i += 1
            self.printed = len(self.headers)
        print "  " * self.printed + "* " + string
        self.write_foot()

    def write_foot(self):
        if self.no_status_bar:
            return
        print self.erase, "\r",
        for footer in self.footers:
            print footer,
        sys.stdout.flush()

    def add_foot(self, string):
        self.footers.append(string)
        self.write_foot()

    def pop_foot(self):
        self.footers.pop()
        self.write_foot()


class Session(object):
    """Takes care of su on users, handles cookies etc."""

    def __init__(self, core_uri, username,
                 password, timeout=10, ssl=True):
        """Connect with an admin account to core."""

        self.uri = core_uri
        self.timeout = timeout
        self.ssl = ssl
        self.who = ''
        self.headers = {}
        params = {'email': username, 'password': password}
        resp = self.post("/login", params)
        if resp is None:
            log.critical("Couldn't connect to core.")
            sys.exit(1)
        elif not resp:
            log.critical("Couldn't authenticate to server. "
                         "Got status code %d.",
                         resp.status_code)
            sys.exit(1)
        cookie = resp.headers['set-cookie'].split(';')[0]
        self.headers = {'Cookie': cookie}

    def _su(self, email):
        params = {'email': email}
        return self.get('/su', params)

    def _unsu(self):
        return self.get('/logout', su=self.who)

    def post(self, route, params=None, su=''):
        """Send a post request, optionally passing params and optionally
        executing as some other user."""
        return self._req(requests.post, route, params, su)

    def get(self, route, params=None, su=''):
        """Send a get request, optionally passing params and optionally
        executing as some other user."""
        return self._req(requests.get, route, params, su)

    def _req(self, request, route, params, su):

        if su != self.who:
            if self.who:
                resp = self._unsu()
                if not resp:
                    log.error("Got error while trying to unsu from "
                              "user with email '%s'. Error %d: %s",
                              self.who, resp.status_code, resp.text)
                    return None
                self.who = ''
            if su:
                resp = self._su(su)
                if not resp:
                    log.error("Got error while trying su on user "
                              "with email '%s'. Error %d: %s",
                              su, resp.status_code, resp.text)
                    return None
                self.who = su

        try:
            resp = request(self.uri + route,
                           params=params,
                           headers=self.headers,
                           verify=self.ssl,
                           timeout=self.timeout)
            if not resp:
                log.error("Got error trying request %s, route %s, "
                          "params %s. Response %d: %s",
                          request, route, params,
                          resp.status_code, resp.text)
            return resp
        except Exception as e:
            log.error("Got error trying request %s, route %s, "
                      "params %s. Exception: %s",
                      request, route, params, e)
            return None


class MistApi(object):
    """Fetches and caches information by using mist.io's web api."""

    def __init__(self, session, printer=None):
        self.session = session
        self.printer = printer
        self.store = {}
        self.index = {'machines': self._list_machines}

    def get(self, user, key):
        email = user.get('email')
        user_store = self.store.get(email)
        if not user_store:
            user_store = {}
            self.store[email] = user_store
        if key in self.index and key not in user_store:
            user_store[key] = self.index[key](user)
        if key in user_store:
            return user_store[key]
        return None

    def _list_machines(self, user):
        email = user.get('email')
        if self.printer:
            self.printer.add_foot("List machines.")
        machines = {}
        backends = user.get('backends', {})
        i = 0
        for backend_id in backends:
            i += 1
            if self.printer:
                self.printer.add_foot("%d/%d - backend '%s'"
                                       % (i, len(backends), backend_id))
            backend = backends[backend_id]
            resp = self.session.get('/backends/%s/machines' % backend_id,
                                    {}, email)
            if resp:
                machines[backend_id] = resp.json()
                #~ import pdb;pdb.set_trace()
            if self.printer:
                self.printer.pop_foot()
        if self.printer:
            self.printer.pop_foot()
        return machines

    def get_machine(self, user, backend_id, machine_id):
        list_machines = self.get(user, 'machines')
        machines = list_machines.get(backend_id, [])
        for machine in machines:
            if machine['id'] == machine_id:
                return machine
        return None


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


def check_monitored_machines(user, mist, db, printer=None,
                             timeout=15, ssl=True):
    """Cross-check monitored machines with monitor server.
    - checks if machine in user2uuid collection
    - checks if monitor server recognizes the machines
    - checks if machine exists by listing machines via http api
    - checks if it can get stats
    - checks if the stats contain actual data
    """

    if printer is None:
        printer = Printer()
    printer.add_foot("Check monitored machines.")
    email = user['email']
    user2uuid = None
    backends = user.get('backends', {})
    for backend_id in backends:
        printer.add_header("backend with id '%s'" % backend_id)
        backend = backends[backend_id]
        machines = backend.get('machines', {})
        for machine_id in machines:
            printer.add_header("machine with id '%s'" % machine_id)
            machine = machines[machine_id]
            if not machine.get('hasMonitoring'):
                printer.pop_header()
                continue
            uuid = machine.get('uuid', '')
            if user2uuid is None:
                user2uuid = db.user2uuid.find_one({'email': email})
                if user2uuid is None:
                    printer.write("user doesn't have an entry "
                                  "in user2uuid table. that's weird.")
                    user2uuid = {}
            if not uuid in user2uuid.get('machine_list', []):
                printer.write("has monitoring but is missing "
                              "in user2uuid machine_list.")
            if not machine.get('monitor_server'):
                printer.write("has monitoring but couldn't "
                              "determine monitor server.")
            else:
                monitor_server = machine['monitor_server']
                stop = int(time())
                start = stop - 3600
                step = 10000
                uri = "%s/machines/%s/stats?start=%s&stop=%s&step=%s" \
                      % (monitor_server['uri'], uuid, start, stop, step)
                try:
                    ret = requests.get(uri, timeout=timeout, verify=ssl)
                except Exception as e:
                    printer.write("exception while connecting "
                                  "to monitor server: '%s'" % e)
                else:
                    code = ret.status_code
                    data = ret.json()
                    if code != 200:
                        printer.write("got bad response (%d) "
                                      "from monitor server."
                                      % code)
                    if not has_data(data):
                        prefix = ''
                        if mist is not None:
                            api_mach = mist.get_machine(user,
                                                        backend_id,
                                                        machine_id)
                            if api_mach:
                                prefix = (" Its state is '%s'."
                                         % api_mach.get('state'))
                        printer.write("has monitoring and mon server "
                                      "acks but null data recieved "
                                      "for last hour." + prefix)
            if mist is not None:
                if not mist.get_machine(user, backend_id, machine_id):
                    printer.write("machine missing from "
                                  "backend's list_machines.")
                    printer.write("perhaps the machine "
                                  "has been destroyed.")
            printer.pop_header()
        printer.pop_header()
    printer.pop_foot()


def check_rules(user, mist, printer=None):
    """Check rules consistency
    - checks if backend and machine exist in mongo
    - checks if machine seems to have enabled monitoring (hasMonitoring)
    - checks if machine exists by listing machines via http api
    - #TODO: Cross-check rules with monitor server
    """

    if printer is None:
        printer = Printer()
    printer.add_foot("Check rules.")
    rules = user.get('rules', {})
    for rule_id in rules:
        rule = rules[rule_id]
        backend_id = rule.get('backend')
        machine_id = rule.get('machine')
        printer.add_header("rule with id '%s' for machine "
                           "'%s' in backend '%s'"
                           % (rule_id, machine_id, backend_id))
        if not backend_id:
            printer.write("missing backend_id. that's weird.")
            printer.pop_header()
            continue
        if not machine_id:
            printer.write("missing machine_id. that's weird.")
            printer.pop_header()
            continue
        backends = user.get('backends', {})
        if backend_id not in backends:
            printer.write("backend missing from user's backends.")
            printer.write("perhaps the user removed the backend, "
                          "can't tell if machine still exists.")
            printer.pop_header()
            continue
        backend = backends[backend_id]
        machines = backend.get('machines', {})
        if machine_id not in machines:
            printer.write("machine missing from backend's "
                          "monitored machines list.")
            printer.write("perhaps monitoring was "
                          "disabled at some point.")
        else:
            machine = machines[machine_id]
            if not machine.get('hasMonitoring'):
                printer.write("machine doesn't seem to have "
                              "monitoring (hasMonitoring=False).")
                printer.write("perhaps monitoring was "
                              "disabled at some point.")
        if mist is not None:
            if not mist.get_machine(user, backend_id, machine_id):
                printer.write("machine missing from "
                              "backend's list_machines.")
                printer.write("perhaps the machine has been destroyed.")
        printer.pop_header()
    printer.pop_foot()


def check_keypairs(user, mist, printer=None):
    """Check ssh keypairs consistency
    - checks if backends of associated machines actually exist
    - checks if machines exist by listing machines via http api
    """

    if printer is None:
        printer = Printer()
    printer.add_foot("Check keys.")
    keypairs = user.get('keypairs', {})
    backends = user.get('backends', {})
    for key_id in keypairs:
        printer.add_header("ssh keypair with id '%s'" % key_id)
        keypair = keypairs[key_id]
        machines = keypair.get('machines', [])
        for machine in machines:
            backend_id, machine_id = machine[:2]
            printer.add_header("machine with id '%s' in "
                               "backend with id '%s'"
                               % (machine_id, backend_id))
            if backend_id not in backends:
                printer.write("backend missing from user's backends.")
                printer.write("perhaps the user removed the backend, "
                              "can't tell if machine still exists.")
            else:
                if mist is not None:
                    if not mist.get_machine(user, backend_id, machine_id):
                        printer.write("machine missing from "
                                      "backend's list_machines.")
                        printer.write("perhaps the machine has "
                                      "been destroyed. ")
            printer.pop_header()
        printer.pop_header()
    printer.pop_foot()


def main(core_uri, username, password, mongo_uri, monitored=True,
         keypairs=True, rules=True, search_email='', no_mist=False,
         no_cert=False, timeout=20, no_status=False):

    print "Connecting to mongo '%s'..." % mongo_uri,
    sys.stdout.flush()
    try:
        conn = MongoClient(mongo_uri)
    except Exception as e:
        print "Can't connect to mongodb. Exception: %s" % e
        sys.exit(1)
    print "Connected."
    db = conn['mist']
    search_dict = {'email': search_email} if search_email else {}
    count = db.users.find(search_dict).count()
    print "Found %d users in total." % count
    users = db.users.find(search_dict)
    printer = Printer(no_status)
    if not no_mist:
        print ("Connecting to core at '%s' as user '%s'..."
               % (core_uri, username)),
        sys.stdout.flush()
        session = Session(core_uri, username, password,
                          timeout=timeout, ssl=not no_cert)
        print "Connected and authenticated."
        mist = MistApi(session, printer)
    else:
        mist = None
    print
    i = 0
    emails = []
    for user in users:
        i += 1
        email = user.get('email')

        printer.add_header("user with email '%s'" % email)
        printer.add_foot("%d/%d - user '%s'." % (i, count, email))

        if not email:
            email = '<EMAIL MISSING>'
            printer.write("found user without an email address. _id=%s"
                           % user.get('_id'))
        else:
            if email in emails:
                printer.write("found duplicate email '%s'" % email)
        emails.append(email)

        if monitored:
            check_monitored_machines(user, mist=mist, db=db,
                                     printer=printer, timeout=timeout,
                                     ssl=not no_cert)
        if rules:
            check_rules(user, mist=mist, printer=printer)
        if keypairs:
            check_keypairs(user, mist=mist, printer=printer)

        printer.pop_header()
        printer.pop_foot()


if __name__ == '__main__':
    ap = argparse.ArgumentParser(
        description="Check database consistency. Try running with -a "
                    "and --no-check-cert if testing on dev or staging.")
    ap.add_argument(
        '-a',
        '--all',
        help="Equivalent to -rkm",
        action="store_true"
    )
    ap.add_argument(
        '-m',
        '--monitored-machines',
        help="Cross-check monitored machines with monitor server.",
        action="store_true"
    )
    ap.add_argument(
        '-k',
        '--keypairs',
        help="Check if machines associated with keys actually exist.",
        action="store_true"
    )
    ap.add_argument(
        '-r',
        '--rules',
        help="Check if the machines rules refer to actually exist. "
             "Cross-checking with monitor soon.",
        action="store_true"
    )
    ap.add_argument(
        '-e',
        '--email',
        help="Scan only for a specific email, not all users."
    )
    ap.add_argument(
        '--no-mist-http-api',
        help="Don't make http requests to core uri, to list machines "
             "for example.",
        action="store_true"
    )
    ap.add_argument(
        '-c',
        '--core-uri',
        help="Location of core, ex: https://dev.mist.io"
    )
    ap.add_argument(
        '-u',
        '--core-user',
        help="Must be an admin user on core."
    )
    ap.add_argument(
        '-p',
        '--core-pass',
        help="Admin user's password on core."
    )
    ap.add_argument(
        '-d',
        '--mongo-uri',
        help="Core's mongo uri."
    )
    ap.add_argument(
        '-t',
        '--timeout',
        help="Timeout connections after N seconds.",
        type=int
    )
    ap.add_argument(
        '--no-check-cert',
        help="Don't verify ssl certificates.",
        action="store_true"
    )
    ap.add_argument(
        '--no-interactive',
        help="Disable the status line in the output, for writing to "
             "files for example.",
        action="store_true"
    )
    args = ap.parse_args()

    print "====== Validate DB Script ======"
    main(core_uri=args.core_uri or CORE_URI,
         username=args.core_user or CORE_USER,
         password=args.core_pass or CORE_PASS,
         mongo_uri=args.mongo_uri or MONGO_URI,
         monitored=args.monitored_machines or args.all,
         rules=args.rules or args.all,
         keypairs=args.keypairs or args.all,
         timeout=args.timeout,
         no_mist=args.no_mist_http_api,
         no_cert=args.no_check_cert,
         search_email=args.email,
         no_status=args.no_interactive
    )
    print
    print "hm, that doesn't look consistent to me,"
    print "but then again i'm just a python script..."
