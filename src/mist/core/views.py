from logging import getLogger
from time import time
from hashlib import sha256

# TODO: these are used just for random samples in get_stats
from random import gauss
import math

from pyramid.view import view_config
from pyramid.httpexceptions import HTTPFound
from pyramid.response import Response

from pyramid_mailer import get_mailer
from pyramid_mailer.message import Message

from pymongo import Connection

from libcloud.compute.providers import get_driver

from mist.io.helpers import run_command

from fabric.api import env
from fabric.api import run
from fabric.api import sudo

from mist.core.config import *

log = getLogger('mist.core')


@view_config(route_name='home', renderer='templates/home.pt')
def home(request):
    return {'project' : 'mist.core'}


@view_config(route_name='login', request_method='POST')
def login(request):
    email = request.params.get('email', '').lower()
    password = sha256(request.params.get('password', '')).hexdigest()
    session = request.environ['beaker.session']
    connection = Connection()
    users = connection['mist'].users

    user = users.find_one({'email': email})

    if not user or user.get('status') != 'confirmed' \
        or password != user.get('password'):
        session['statusmessage'] = 'Unauthorized'
        return Response('Unauthorized', 401)

    session['email'] = email
    session['backends'] = user['backends']
    # TODO: add alerts and keys to the session
    session.save()

    return Response('OK', 200)


@view_config(route_name='logout')
def logout(request):
    session = request.environ['beaker.session']
    session.delete()
    return HTTPFound('/', 302)


@view_config(route_name='register', request_method='POST')
def register(request):
    email = request.params.get('email', '').lower()
    if email.split('@')[1] in BANNED_EMAIL_PROVIDERS:
        return Response('Bad Request', 400)

    connection = Connection()
    users = connection['mist'].users
    user = users.find_one({'email': email})
    activation_key = hex(getrandbits(255))[2:-1]
    if not user:
        users.save({'email': email,
                    'backends': [],
                    'activation_key': activation_key,
                    'registration_date': time(),
                    'status': 'pending'})
    elif user['status'] == 'pending':
        activation_key = user['activation_key']
    else:
        activation_key = None

    if activation_key:
        ip_addr = request['REMOTE_ADDR']
        message = Message(subject = CONFIRMATION_EMAIL_SUBJECT,
                          sender = EMAIL_FROM,
                          recipients = [email],
                          body = CONFIRMATION_EMAIL_BODY % (email,
                                                            activation_key,
                                                            ip_addr))
        request.registry['mailer'].send_immediately(message,
                                                    fail_silently =
                                                    False)
        return Response('OK', 200)

    return Response('Found', 302)


@view_config(route_name='confirm', request_method='GET')
def confirm(request):
    key = request.params.get('key', '')
    if key:
        connection = Connection()
        users = connection['mist'].users
        user = users.find_one({'activation_key': key})

        if not user:
            return HTTPFound('/#badkey', 301)

        if user.get('status') == 'pending':
            user['status'] = 'confirmed'
            user['activation_date'] = time()
            users.save(user)

            body = """one step closer to world domination!\n%s/%s confirmed""" \
                    % (users.find({'status':'confirmed'}).count(),
                       users.find().count())

            message = Message(subject = '[mist.io] new user: %s' % user['email'],
                              sender = EMAIL_FROM,
                              recipients = ["we@mist.io"],
                              body = body)
            request.registry['mailer'].send_immediately(message,
                                                        fail_silently=False)
            return HTTPFound('/#thankyou', 301)
        else :
            return HTTPFound('/#alreadyconfirmed', 301)



@view_config(route_name='backend_action', request_method='PUT', renderer='json')
def add_backend(request, renderer='json'):
    session = request.environ['beaker.session']
    connection = Connection()
    db = connection['mist']
    users = db.users

    user = users.find_one({'email': session['email']})

    if not user:
        return Response('Unauthorized', 401)

    params = request.json_body
    backend = {'provider'       : params.get('provider', '0')['provider'],
               'title'          : params.get('provider', '0')['title'],
               'id'             : params.get('apikey', ''),
               'secret'         : params.get('apisecret', ''),
               'poll_interval'  : DEFAULT_POLL_INTERVAL,
               'public_key': PUBLIC_KEYS['user'],
               'private_key': PRIVATE_KEY,
               'enabled'        : True,
              }

    user['backends'].append(backend)
    users.save(user, safe=True)

    session['backends'] = user['backends']
    session.save()
    ret = {'index'        : len(user['backends']) - 1,
           'id'           : backend['id'],
           'title'        : backend['title'],
           'provider'     : backend['provider'],
           'poll_interval': backend['poll_interval'],
           'status'       : 'off',
          }
    return ret


@view_config(route_name='backend_action', request_method='DELETE', renderer='json')
def delete_backend(request, renderer='json'):
    session = request.environ['beaker.session']
    connection = Connection()
    db = connection['mist']
    users = db.users

    user = users.find_one({'email': session['email']})

    if not user:
        return Response('Unauthorized', 401)

    user['backends'].remove(user['backends'][int(request.matchdict['backend'])])

    users.save(user, safe=True)

    session['backends'] = user['backends']
    session.save()

    return Response('OK', 200)


@view_config(route_name='alerts', request_method='GET', renderer='json')
def list_alerts(request, renderer='json'):
    """View alert history"""
    #TODO: populate this
    ret = {}
    return ret


@view_config(route_name='alerts', request_method='POST', renderer='json')
def send_alert(request, renderer='json'):
    """Forwards an alert event"""
    #TODO: populate this
    ret = {}
    return ret


@view_config(route_name='alert_settings', request_method='GET', renderer='json')
def list_alert_settings(request, renderer='json'):
    """List all the alert rules"""
    #TODO: populate this
    ret = {}
    return ret


@view_config(route_name='alert_settings', request_method='POST', renderer='json')
def update_alert(request, renderer='json'):
    """Update/set and alert rule"""
    #TODO: populate this
    ret = {}
    return ret


@view_config(route_name='monitoring', request_method='GET', renderer='json')
def check_monitoring(request, renderer='json'):
    """Check if monitoring is enabled for this machine"""
    session = request.environ['beaker.session']
    connection = Connection()
    db = connection['mist']
    users = db.users

    user = users.find_one({'email': session['email']})

    hasMonitoring = False
    # can I not search?
    if user.has_key('machines'):
        for machine in user['machines']:
            if machine['id'] == request.matchdict['machine']:
                hasMonitoring = machine['hasMonitoring']

    ret = {'monitoring': hasMonitoring}
    # TODO: we should store in each user the machine ids for which
    # monitoring is enabled. Not sure which is the best way in mongodb
    # now it always returns the initial value False
    """
    monitoring_active = users.find_one({'email': session['email'],
                                        'machine': session['machine']})

    if monitoring_active:
        ret['monitoring'] = True
    """

    return ret


@view_config(route_name='monitoring', request_method='POST', renderer='json')
def update_monitoring(request, renderer='json'):
    """Enable/disable monitoring for this machine.

    The first time you enable monitoring for a machine and only then, attempt
    to deploy automatically collectd.

    TODO: mist.io machine model should point here for monitoringChanged. This
          way we can charge guys using the free app for mist monitoring
    TODO: ideally the user should choose if he wishes us to deploy collectd
          automatically
    """
    session = request.environ['beaker.session']
    connection = Connection()
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})

    machine = None
    monitoring = request.json_body['monitoring']

    if user.has_key('machines'):
        for m in user['machines']:
            if m['id'] == request.matchdict['machine']:
                machine = m
                break

    deployed = False
    if not machine:
        if not user.has_key('machines'):
            user['machines'] = []

        machine = {
            'id': request.matchdict['machine'],
            'hasMonitoring': monitoring
            }
        user['machines'].append(machine)

        host = request.json_body['host']
        provider = request.json_body['provider']
        log.warn('Started collectd deployment for host ' + host)
        try:
            deployed = deploy_collectd(user, int(provider), host)
        except:
            log.error('Failed to deploy collectd to host ' + host)
    else:
        machine['hasMonitoring'] = monitoring

    users.save(user, safe=True)

    ret = {
        'deployed_collectd': deployed
    }

    return ret


def deploy_collectd(user, provider, host):
    """Installs and configures a collectd node to a certain host.

    First get the proper key, connect to the machine, download our bash script
    and finally execute it as sudo.

    For sudo to work you must set env.always_use_pty to True.

    TODO: change the url to the correct one
    TODO: for this to work we need the private key... put it in config for now
    """
    private_key = request.registry.settings['keypairs'][0][1]

    try:
        run_command('wget http://bricolage.cslab.ece.ntua.gr/deploy_collectd.sh',
                    host, user)
    except:
        log.error('Could not download collectd deployment script')
        return False

    try:
        env.always_use_pty = True
        sudo('chmod o+x deploy_collectd.sh')
        sudo('./deploy_collectd.sh')
    except:
        log.error('Could not run collectd deployment script')
        return False

    return True


@view_config(route_name='stats', request_method='GET', renderer='json')
def get_stats(request, renderer='json'):
    """Get all stats for this machine, the client will draw them

    TODO: return real values
    """
    interval = 5000 # in milliseconds
    timestamp = time() * 1000 # from seconds to milliseconds
    # check if you just need an update or the full list
    changes_since = request.GET.get('changes_since', None)

    if changes_since:
        # how many samples were created in this interval
        samples = timestamp - float(changes_since)
        samples = math.floor(samples / interval)
        samples = int(samples)
    else:
        # set maximum number of samples
        samples = 1000

    cpu = []
    load = []
    memory = []
    disk = []

    for i in range(0, samples):
        cpu.append(abs(gauss(70.0, 5.0)))
        load.append(abs(gauss(4.0, 0.02)))
        memory.append(abs(gauss(4000.0, 10.00)))
        disk.append(abs(gauss(40.0, 3.0)))

    ret = {'timestamp': timestamp,
           'interval': interval,
           'cpu': cpu,
           'load': load,
           'memory': memory,
           'disk': disk}

    return ret

