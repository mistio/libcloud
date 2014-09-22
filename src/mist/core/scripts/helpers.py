from time import time
from hashlib import sha256

from pymongo import MongoClient
from mist.core.carbonclient import bulkupdate

from mist.core import config
from mist.core.helpers import user_from_email
from mist.core.model import get_all_users


def dbinit():
    """Set up an admin account in mongo."""
    # TODO update so that it uses User objects
    backends = config.BACKENDS
    keypairs = config.KEYPAIRS
    uri = config.MONITOR_URI
    with MongoClient(config.MONGO_URI) as conn:
        username = raw_input("email: ")
        password = sha256(raw_input("password: ")).hexdigest()
        users = conn.mist.users
        users.remove({'email' : username})
        user = {'email': username,
                'password': password,
                'status': 'confirmed',
                'backends': backends,
                'keypairs': keypairs,
                'role': 'Admin'}
        users.save(user, safe=True)

    ## monitors = conn.mist.monitors
    ## monitors.remove({'uri' : uri})
    ## monitor = {'uri': uri, 'status': 'invalid', 'users': 0 }
    ## # Mist.monitor must be up and running for this to work
    ## resp = requests.get(uri + "/machines")
    ## if resp.status_code == 200:
        ## monitor['status'] = 'active'
        ## monitor['users'] = len(resp.json())
##
    ## if monitors.save(monitor, safe=True):
        ## print "Added " + uri + " as a monitoring server"


def dbchange():
    """Change password in mongodb"""
    username = raw_input("Username: ")
    password = sha256(raw_input("New Password: ")).hexdigest()
    user = user_from_email(username)
    with user.lock_n_load():
        user.password = password
        user.save()


def update_metrics():
    """Update metrics in mongo and graphite"""

    conn = MongoClient(config.MONGO_URI)
    db = conn['mist']

    # 1. User metrics
    all_users = 0
    confirmed_users = 0
    active_users = 0  # logged in during last week
    backends = 0
    keypairs = 0
    machines = 0
    monitored_machines = 0
    rules = 0
    startup_users = 0  # not admin and not trial and active startup plan
    basic_users = 0  # not admin and not trial and active basic plan
    promo_users = 0  # not admin and active plan has promo
    trial_users = 0  # not admin and active trial plan

    for user in get_all_users():
        all_users += 1

        if user.status != 'confirmed':
            continue
        confirmed_users += 1
        if time() - user.last_login < 60 * 60 * 24 * 7:
            active_users += 1
        backends += len(user.backends)
        keypairs += len(user.keypairs)
        machines += user.total_machine_count
        for backend in user.backends.values():
            for machine in backend.machines.values():
                if machine.hasMonitoring:
                    monitored_machines += 1
        rules += len(user.rules)

        if user.role == 'Admin' or not user.plans:
            continue
        plan = user.plans[-1]
        if plan.has_expired():
            continue
        if plan.isTrial:
            trial_users += 1
        else:
            if plan.title == 'Startup':
                startup_users += 1
            elif plan.title == 'Basic':
                basic_users += 1
            if plan.promo_code:
                promo_users += 1

    # 2. Logging events metrics
    logins = db.logging.find({'action': 'login'}).count()
    logouts = db.logging.find({'action': 'logout'}).count()
    machines_created = db.logging.find({'action': {'$in': ['create', 'create_machine']}}).count()
    machines_destroyed = db.logging.find({'action': {'$in': ['destroy', 'destroy_machine']}}).count()
    backends_added = db.logging.find({'action': {'$in': ['addBackend', 'add_backend']}}).count()
    backends_deleted = db.logging.find({'action': {'$in': ['delBackend', 'delete_backend']}}).count()

    metric = {
        'users': all_users,
        'confirmed_users': confirmed_users,
        'active_users': active_users,
        'backends': backends,
        'backends_added': backends_added,
        'backends_deleted': backends_deleted,
        'machines': machines,
        'monitored_machines': monitored_machines,
        'machines_created': machines_created,
        'machines_destroyed': machines_destroyed,
        'logins': logins,
        'logouts': logouts,
        'startup_users': startup_users,
        'basic_users': basic_users,
        'promo_users': promo_users,
        'trial_users': trial_users,
        'total_keypairs': keypairs,
        'total_rules': rules,
   }
    print metric

    # send to graphite
    servers = [
         ('monitoring.mist.io', 2003),
         ('monitoring-2.mist.io', 2003),
         ('echelon1.mist.io', 2013),
    ]
    from os import uname
    self_hostname = uname()[1].replace('.', '_')
    print 'self_hostname:', self_hostname
    for server, port in servers:
        try:
            bulkupdate(
                carbonserver=server, carbonport=port, group='metrics', data=metric,
                server = self_hostname
            )
            print server, 'OK'
        except Exception as exc:
            print server, repr(exc)
    # save to mongo
    metric['time'] = time()
    db.metrics.save(metric)
