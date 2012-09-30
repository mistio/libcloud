from logging import getLogger
from time import time
from hashlib import sha256

from random import gauss, getrandbits
import math

import requests

from pyramid.view import view_config
from pyramid.httpexceptions import HTTPFound
from pyramid.response import Response

from pyramid_mailer import get_mailer
from pyramid_mailer.message import Message

from pymongo import Connection

from libcloud.compute.providers import get_driver

from mist.io.helpers import run_command
from mist.io.helpers import connect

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
    session['keypairs'] = user['keypairs']
    
    # TODO: add alerts to the session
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


@view_config(route_name='monitoring', request_method='GET', renderer='jsonp')
def check_monitoring(request):
    """Check if monitoring is enabled for this machine"""
    session = request.environ['beaker.session']
    connection = Connection()
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    
    if not user:
        return Response('NotFound', 404)
    
    hasMonitoring = False
    backend_index = request.matchdict['backend']
    
    try:
        for machine in user['backends'][backend_index]['machines']:
            if machine['id'] == request.matchdict['machine']:
                hasMonitoring = machine['hasMonitoring']
    except:
        pass

    ret = {'monitoring': hasMonitoring}

    return ret


@view_config(route_name='monitoring', request_method='POST', renderer='jsonp')
def update_monitoring(request):
    """Enable/disable monitoring for this machine.

    The first time you enable monitoring for a machine and only then, generate
    a uuid for the machine. Every time to enable monitoring we'll attempt
    to deploy collectd automatically with this uuid.
    """
    session = request.environ['beaker.session']
    connection = Connection()
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})

    machine_index = -1
    monitor_server = None
    deployed = False

    # check if the user is valud
    if not user:
        return Response('NotFound', 404)
        
    # check if the request is valid
    try:
        backend_index = int(request.matchdict['backend'])
        machine_id = request.matchdict['machine']
        monitoring = request.json_body['monitoring']
        host = request.json_body['host']
        provider = request.json_body['provider']        
    except:
        return Response('Bad Request', 400)

    # check if there is a machines array and if the machine is already in it
    if user['backends'][backend_index].has_key('machines'):
        for m in user['backends'][backend_index]['machines']:
            if m['id'] == machine_id:
                machine_index = user['backends'][backend_index]['machines'].index(m)
                break
    else:
        user['backends'][backend_index]['machines'] = []
        
    if machine_index == -1:
        machine_uuid = hex(getrandbits(64))[2:-1]
    else:
        machine_uuid = user['backends'][backend_index]['machines'][machine_index]['uuid']
        monitor_server = user['backends'][backend_index]['machines'][machine_index].get('monitor_server', None)
        
    if monitoring: # enable monitoring
        if not monitor_server:
            monitor_server = choose_monitor_server(host, machine_uuid)        
        log.info('Started collectd deployment for host ' + host)
        try:
            deployed = deploy_collectd(request, user, int(provider), host, machine_uuid, monitor_server)
        except:
            log.error('Failed to deploy collectd to host ' + host + ' for machine ' + machine_uuid)
            return Response('Failed to deploy collectd', 400)
    else:
        # disable collectd
        private_key = user['keypairs']['default'][1]
        machine_id = request.matchdict['machine']
        ssh_user = request.params.get('ssh_user', None)  
        conn = connect(request)      
        run_command(conn, machine_id, host, ssh_user, private_key, 'chmod -x /etc/init.d/collectd && killall -9 collectd')
        # tell monitor server to no longer monitor this uuid
        requests.delete(monitor_server['uri']+'/machines/%s' % machine_uuid)
        monitor_server = None
 
    machine = {
        'id': machine_id,
        'hasMonitoring': monitoring,
        'uuid': machine_uuid,
        'monitor_server': monitor_server
        }
    
    if machine_index > -1:
        user['backends'][backend_index]['machines'][machine_index] = machine
    else:
        user['backends'][backend_index]['machines'].append(machine)        


    users.save(user, safe=True)

    ret = {
        'deployed_collectd': deployed
    }

    return ret


def choose_monitor_server(host, machine_uuid):
    """Returns the server to be responsible for monitoring the specified machine

    Do some nifty balancing and return the IP of the relevant monitor server.
    Dummy ATM.
    """

    connection = Connection()
    monitors = connection['mist'].monitors

    monitor = monitors.find({'status': 'active'})
    min = monitor[0]
    for i in monitor:
        if i['users'] < min['users']:
            min = i

    return min


def deploy_collectd(request, user, provider, host, machine_uuid, monitor_server):
    """Installs and configures a collectd node to a certain host.

    First get the proper key, connect to the machine, download our bash script
    and finally execute it as sudo.

    For sudo to work you must set env.always_use_pty to True.

    TODO: change the url to the correct one
    TODO: for this to work we need the private key... put it in config for now
    """
    conn = connect(request)
    private_key = user['keypairs']['default'][1]
    machine_id = request.matchdict['machine']
    ssh_user = request.params.get('ssh_user', None)

    try:
        run_command(conn, machine_id, host, ssh_user, private_key, 'wget http://bricolage.cslab.ece.ntua.gr/deploy_collectd.sh -O - > deploy_collectd.sh')
    except:
        log.error('Could not download collectd deployment script')
        return False

    env.always_use_pty = True
    collectd_password = hex(getrandbits(64))[2:-1]
    hostname = monitor_server['hostname'] #FIXME: get rid of this field, and parse uri to get the hostname
    uri = monitor_server['uri']   
    payload = {'uuid': machine_uuid, 'passwd': collectd_password}
    try:
        r = requests.put(uri + "/machines", params=payload)
    except:
        log.error('Could not add machine to monitoring server')
        return False
    
    try:
        output = ''
        output += sudo('chmod o+x deploy_collectd.sh')
        output += sudo('./deploy_collectd.sh ' +  hostname + ' ' + machine_uuid + ' ' + collectd_password)
        output += sudo('/etc/init.d/collectd stop')
        output += sudo('sleep 4 && /etc/init.d/collectd start')
        return True
    except:
        log.error('Could not run collectd deployment script.')
        log.debug(output)
        try:
            requests.delete(uri+'/machines/%s' % machine_uuid)
        except:
            log.error('Could not cancel monitoring on %s' %uri)
        return False

    
@view_config(route_name='stats', request_method='GET', renderer='jsonp')
def get_stats(request):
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


@view_config(route_name='realstats', request_method='GET', renderer='jsonp')
def get_real_stats(request):
    """Get all stats for this machine, the client will draw them

    TODO: return real values
    """

 #   import pdb;pdb.set_trace()

    cpu = []
    load = []
    memory = []
    disk = []
    interval = 5000

    r = requests.get("http://experiment.unweb.me:8080/render?target=servers.7f5cf6d177d0cf0.cpu*.*.*&format=json&from=-2hours&until=now")

    for i in range (0, len(r.json[0]['datapoints'])):
        value = r.json[0]['datapoints'][i][0]
        if value:
            cpu.append(r.json[0]['datapoints'][i][0])
        else:
            cpu.append(1)

    r = requests.get("http://experiment.unweb.me:8080/render?target=servers.7f5cf6d177d0cf0.disk*.*.*&format=json&from=-2hours&until=now")

    for i in range (0, len(r.json[0]['datapoints'])):
        value = r.json[0]['datapoints'][i][0]
        if value:
            disk.append(r.json[0]['datapoints'][i][0])
        else:
            disk.append(1)

    r = requests.get("http://experiment.unweb.me:8080/render?target=servers.7f5cf6d177d0cf0.load*.*.*&format=json&from=-2hours&until=now")

    for i in range (0, len(r.json[0]['datapoints'])):
        value = r.json[0]['datapoints'][i][0]
        if value:
            load.append(r.json[0]['datapoints'][i][0])
        else:
            load.append(1)

    r = requests.get("http://experiment.unweb.me:8080/render?target=servers.7f5cf6d177d0cf0.memory*.*.*&format=json&from=-2hours&until=now")

    for i in range (0, len(r.json[0]['datapoints'])):
        value = r.json[0]['datapoints'][i][0]
        if value:
            memory.append(r.json[0]['datapoints'][i][0])
        else:
            memory.append(1)

    #timestamp = r.json[0]['datapoints'][0][1] * 1000
    timestamp = time() * 1000

    ret = {'timestamp': timestamp,
           'interval': interval,
           'cpu': cpu,
           'load': load,
           'memory': memory,
           'disk': disk}

    return ret
