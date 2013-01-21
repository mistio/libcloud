from logging import getLogger
from time import time
from hashlib import sha256

from random import getrandbits
import math
import urlparse
import json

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

log = getLogger('mist.core')

def send_email(request, subject, sender, recipients, body):
    "" 
    message = Message(subject=subject,
                              sender=sender,
                              recipients=recipients,
                              body=body)
    try:
        request.registry['mailer'].send_immediately(message, fail_silently=False)
    except:
        pass

def authenticate(email, password):
    password = sha256(password).hexdigest()
    connection = Connection()
    users = connection['mist'].users
    user = users.find_one({'email': email})
    if user and user.get('status') == 'confirmed'\
      and password == user.get('password'):
        return user
    return False


@view_config(route_name='manage', renderer='templates/manage.pt')
def manage(request):
    session = request.environ['beaker.session']
    email = session.get('email',None)
    if not email:
        return Response('Unauthorized', 401)

    connection = Connection()
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)

    role = user.get('role', None)
    if role != 'Admin':
        return Response('Unauthorized', 401)        

    js_log_level = request.registry.settings['js_log_level']
    js_build = request.registry.settings['js_build']
    return {'js_build' : js_build,
            'js_log_level': js_log_level}


@view_config(route_name='invitation', request_method='POST', renderer='json')
def invite(request):
    session = request.environ['beaker.session']
    email = session.get('email', None)
    if not email:
        return Response('Unauthorized', 401)

    connection = Connection()
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)

    role = user.get('role', None)
    if role != 'Admin':
        return Response('Unauthorized', 401)        


    emails = request.params.get('emails', '').split('\n')
    #SOS: This needs a \n separated list with email, in order to work!
    subject = request.registry.settings['invitation_email_subject']
    body = request.registry.settings['invitation_email_body']
    sender = request.registry.settings['email_from']

    for email in emails:
        #TODO: regex check this is email indeed
        email = email.replace(' ','')
        user = users.find_one({'email': email})
        activation_key = hex(getrandbits(255))[2:-1]
        if user:
            #status can be pending, confirmed
            status = user.get('status', None)
            if status == 'confirmed':
                continue
        else:
            users.save({'email': email,
                        'backends': [],
                        'keypairs': {},
                        'role': '',
                        'activation_key': activation_key,
                        'registration_date': time(),
                        'status': 'pending'})

        body = body % (email, activation_key)        
        send_email(request, subject, sender, [email], body)
        
    return {}

@view_config(route_name='users', renderer='json')
def users(request):
    session = request.environ['beaker.session']
    email = session.get('email',None)
    if not email:
        return Response('Unauthorized', 401)

    connection = Connection()
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)

    role = user.get('role', None)
    if role != 'Admin':
        return Response('Unauthorized', 401)        

    ret = []
    for user in users.find({}):
        backends = user.get('backends', [])
        backend_ret = []
        for backend_id in backends:
            backend = backends[backend_id]
            backend_ret.append({'id': backend_id,
                        'title': backend['title'],
                        'provider': backend['provider'],
                        'poll_interval': backend['poll_interval'],
                        'state': 'wait',
                        # for Provider.RACKSPACE_FIRST_GEN
                        'region': backend.get('region', None),
                        # for Provider.RACKSPACE (the new Nova provider)
                        'datacenter': backend.get('datacenter', None),
                        'enabled': backend.get('enabled', True),
                         })

        ret.append({'_id': str(user['_id']),
                    'email': user.get('email', None),
                    'password': user.get('password', None),
                    'activation_date': user.get('activation_date', None),
                    'activation_key': user.get('activation_key', None),
                    'status': user.get('status', None),
                    'backends': backend_ret,
                    'keypairs': user.get('keypairs', None)
                   })

    return ret



@view_config(route_name='home', renderer='templates/home.pt')
def home(request):
    return {'project' : 'mist.core'}


# YC temp view
@view_config(route_name='yc', request_method='GET')
def yc(request):
    session = request.environ['beaker.session']
    connection = Connection()
    users = connection['mist'].users
    user = users.find_one({'email': 'mist.io@mist.io'})
    session['email'] = 'mist.io@mist.io'
    session['backends'] = user['backends']
    session['keypairs'] = user['keypairs']
    session.save()

    # Notify when someone gets in this view
    if request.registry.settings['notification_level'] > 0:
        subject = 'YC is watching!'
        sender = request.registry.settings['email_from']
        body = 'Someone has just entered the YC temp view.'
        message = Message(subject=subject,
                          sender=sender,
                          recipients=["we@mist.io"],
                          body=body)
        request.registry['mailer'].send_immediately(message,
                                                    fail_silently=False)
    # redirect to home view
    return HTTPFound(location='https://mist.io')


# YC temp view
@view_config(route_name='sc', request_method='GET')
def sc(request):
    session = request.environ['beaker.session']
    connection = Connection()
    users = connection['mist'].users
    user = users.find_one({'email': 'mist.io@mist.io'})
    session['email'] = 'mist.io@mist.io'
    session['backends'] = user['backends']
    session['keypairs'] = user['keypairs']
    session.save()

    # Notify when someone gets in this view
    if request.registry.settings['notification_level'] > 0:
        subject = 'Seedcamp is watching!'
        sender = request.registry.settings['email_from']
        body = 'Someone has just entered the Seedcamp temp view.'
        message = Message(subject=subject,
                          sender=sender,
                          recipients=["we@mist.io"],
                          body=body)
        request.registry['mailer'].send_immediately(message,
                                                    fail_silently=False)
    # redirect to home view
    return HTTPFound(location='https://mist.io')


@view_config(route_name='login', request_method='GET', renderer='jsonp')
def login_jsonp(request):
    #TODO: get email and hashed password from authkey
    email = eval(request.params.keys()[1])['email']
    password = json.loads(request.params.keys()[1])['password']
    user = authenticate(email, password)
    if not user:
        return {'auth': False}
    return {'auth': True}


@view_config(route_name='login', request_method='POST', renderer='json')
def login(request):
    session = request.environ['beaker.session']
    email = request.params.get('email', '').lower()
    password = request.params.get('password', '')
    user = authenticate(email, password)
    if not user:
        session['statusmessage'] = 'Unauthorized'
        return Response('Unauthorized', 401)

    session['email'] = email
    session['backends'] = user['backends']
    session['keypairs'] = user['keypairs']
    session.save()

    # Notify when someone logs in
    if request.registry.settings['notification_level'] > 0:
        subject = 'Someone logged in!'
        sender = request.registry.settings['email_from']
        body = 'Someone has just logged in using our credentials. Is it you?'
        message = Message(subject=subject,
                          sender=sender,
                          recipients=["we@mist.io"],
                          body=body)
        request.registry['mailer'].send_immediately(message,
                                                    fail_silently=False)

    return {'auth': True}


@view_config(route_name='logout')
def logout(request):
    session = request.environ['beaker.session']
    session.delete()
    return HTTPFound('/', 302)


@view_config(route_name='register', request_method='POST')
def register(request):
    email = request.params.get('email', '').lower()
    banned = request.registry.settings['banned_email_providers']
    if email.split('@')[1] in banned:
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
        subject = request.registry.settings['confirmation_email_subject']
        sender = request.registry.settings['email_from']
        body = request.registry.settings['confirmation_email_body']
        message = Message(subject=subject,
                          sender=sender,
                          recipients=[email],
                          body=body % (email, activation_key, ip_addr))
        request.registry['mailer'].send_immediately(message,
                                                    fail_silently=False)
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

            sender = request.registry.settings['email_from']
            message = Message(subject='[mist.io] new user: %s' % user['email'],
                              sender=sender,
                              recipients=["we@mist.io"],
                              body=body)
            request.registry['mailer'].send_immediately(message,
                                                        fail_silently=False)

            return HTTPFound('/#thankyou', 301)
        else :
            return HTTPFound('/#alreadyconfirmed', 301)


@view_config(route_name='forgot_password', request_method='POST')
def forgot_password(request):
    "User visits password forgot form and submits his email"
    email = request.params.get('email', '')

    if email:
        connection = Connection()
        users = connection['mist'].users
        user = users.find_one({'email': email})
        status = user.get('status', None)

        if not user:
            return Response('Bad Request', 400)

        if status != 'confirmed':
            return Response('Bad Request', 400)
            #TODO: return account not confirmed msg

        token = hex(getrandbits(255))[2:-1]
        user['password_reset_token'] = token
        user['password_reset_token_created'] = time()
        #user['password_reset_token_ip_addr'] = request['REMOTE_ADDR']
        #TODO: get real client ip address
        users.save(user, safe=True)
        
        subject = request.registry.settings['reset_password_email_subject']
        sender = request.registry.settings['email_from']
        body = request.registry.settings['reset_password_email_body']
        message = Message(subject=subject,
                          sender=sender,
                          recipients=[email],
                          body=body % (email, token, email))
        request.registry['mailer'].send_immediately(message,
                                                    fail_silently=False)
        return Response('OK', 200)
        #TODO: return reset password message


@view_config(route_name='reset_password', request_method='GET', renderer='templates/reset_password.pt')
def reset_password_get(request):
    "User visits password reset page"
    token = request.params.get('key', '')
    email = request.params.get('email', '')

    if email:
        connection = Connection()
        users = connection['mist'].users
        user = users.find_one({'email': email})

        if not user:
            return Response('Bad Request', 400)

        status = user.get('status', None)
        token_created = user.get('password_reset_token_created', 0)


        if token != user.get('password_reset_token', None):
            return Response('Bad Request', 400)

        try:
            if time() - request.registry.settings['reset_password_expiration_time'] > token_created:
                return Response('Gone', 410)
        except:
            return Response('Bad Request', 400)

        if status != 'confirmed':
            return Response('Bad Request', 400)
            #TODO: return account not confirmed msg
        
        js_log_level = request.registry.settings['js_log_level']
        js_build = request.registry.settings['js_build']
        return {'js_build' : js_build,
            'js_log_level': js_log_level}


@view_config(route_name='reset_password', request_method='POST')
def reset_password_post(request):
    "User visits password reset form and submits new password"
    token = request.params.get('key', '')
    email = request.params.get('email', '')

    if email:
        connection = Connection()
        users = connection['mist'].users
        user = users.find_one({'email': email})

        if not user:
            return Response('Bad Request', 400)

        status = user.get('status', None)
        token_created = user.get('password_reset_token_created', 0)

        if token != user.get('password_reset_token', None):
            return Response('Bad Request', 400)

        try:
            if time() - request.registry.settings['reset_password_expiration_time'] > token_created:
                return Response('Gone', 410)
        except:
            return Response('Bad Request', 400)

        if status != 'confirmed':
            return Response('Bad Request', 400)
            #TODO: return account not confirmed msg

        #change password    
        password = request.params.get('password', '')
        if password:
            user['password'] = sha256(password).hexdigest()
            users.save(user, safe=True)    
            return Response('OK', 200)
            #TODO: return password changed message

@view_config(route_name='backends', request_method='POST', renderer='json')
def add_backend(request, renderer='json'):
    session = request.environ['beaker.session']
    connection = Connection()
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})

    if not user:
        return Response('Unauthorized', 401)

    params = request.json_body
    provider = params.get('provider', '0')['provider']
    apikey = params.get('apikey', '')
    apisecret = params.get('apisecret', '')
    region = ''
    if not provider.__class__ is int and ':' in provider:
        region = provider.split(':')[1]
        provider = int(provider.split(':')[0])
    
    if not provider or not apikey or not apisecret:
        return Response('Invalid backend data', 400)
    
    backend_id = sha256('%s%s%s' % (provider, region, apikey)).hexdigest()    
    
    backend = {'title': params.get('provider', '0')['title'],
               'provider': provider,
               'apikey': apikey,
               'apisecret': apisecret,
               'region': region,
               'poll_interval': request.registry.settings['default_poll_interval'],
               'enabled': True,
              }

    user['backends'][backend_id] = backend
    users.save(user, safe=True)

    session['backends'] = user['backends']
    session.save()
    ret = {'index'        : len(user['backends']) - 1,
           'id'           : backend_id,
           'title'        : backend['title'],
           'provider'     : backend['provider'],
           'poll_interval': backend['poll_interval'],
           'status'       : 'off',
           'enabled'      : True,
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

    user['backends'].pop(request.matchdict['backend'])

    users.save(user, safe=True)

    session['backends'] = user['backends']
    session.save()

    return Response('OK', 200)


@view_config(route_name='backends', request_method='GET', renderer='json')
def list_backends(request):
    """Gets the available backends.

    .. note:: Currently, this is only used by the backends controller in js.
    """
    from mist.io.views import list_backends
    return list_backends(request)


@view_config(route_name='key', request_method='PUT', renderer='json')
def add_key(request):
    session = request.environ['beaker.session']
    connection = Connection()
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)
        
    params = request.json_body
    id = params.get('name', '')    
    key = {'public':params.get('pub', ''),
           'private':params.get('priv', '')}

    user['keypairs'][id] = key
    users.save(user, safe=True)

    session['keypairs'] = user['keypairs']
    session.save()

    return Response('OK', 200)


@view_config(route_name='key', request_method='DELETE', renderer='json')
def delete_key(request):
    session = request.environ['beaker.session']
    connection = Connection()
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})
    if not user:
        return Response('Unauthorized', 401)
        
    params = request.json_body
    id = params.get('name', '')    

    user['keypairs'].pop(id)
    users.save(user, safe=True)

    session['keypairs'] = user['keypairs']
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
    if session.get('email'):
        user = users.find_one({'email': session['email']})
    else:
        params = json.loads(request.params.keys()[1])
        user = authenticate(params['email'],params['password'])
    if not user:
        return Response('NotFound', 404)

    hasMonitoring = False
    try:
        backend_id = request.matchdict['backend']
    except:
        return Response('Bad Request', 400)

    try:
        for machine in user['backends'][backend_id]['machines']:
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
    disabled = False

    # check if the user is valud
    if not user:
        return Response('NotFound', 404)

    # check if the request is valid
    try:
        backend_id = request.matchdict['backend']
        machine_id = request.matchdict['machine']
        monitoring = request.json_body['monitoring']
        host = request.json_body['host']
        provider = request.json_body['provider']
    except:
        return Response('Bad Request', 400)

    if not user['backends'].get(backend_id):
        user['backends'][backend_id] = {}
    backend = user['backends'][backend_id]

    # check if there is a machines array and if the machine is already in it
    if backend.has_key('machines'):
        machines = user['backends'][backend_id]['machines']
        for machine in machines:
            if machine['id'] == machine_id:
                machine_index = machines.index(machine)
                break
    else:
        user['backends'][backend_id]['machines'] = []
        machines = user['backends'][backend_id]['machines']

    if machine_index == -1:
        machine_uuid = hex(getrandbits(64))[2:-1]
    else:
        machine_uuid = machines[machine_index]['uuid']
        monitor_server = machines[machine_index].get('monitor_server', None)

    if monitoring: # enable monitoring
        if not monitor_server:
            monitor_server = choose_monitor_server(host, machine_uuid)
        log.info('Started collectd deployment for host ' + host)
        try:
            (deployed, output) = deploy_collectd(request, user, int(provider),
                                       host, machine_uuid, monitor_server)
        except:
            log.error('Failed to deploy collectd to host ' + host +
                      ' for machine ' + machine_uuid)
            return Response('Failed to deploy collectd', 400)
    else:
        # disable collectd
        output = []
        private_key = user['keypairs']['default']['private']
        machine_id = request.matchdict['machine']
        ssh_user = request.params.get('ssh_user', None)
        conn = connect(request)
        output.append(run_command(conn, machine_id, host, ssh_user,
                                    private_key, 'ps aux|grep collectd'))
        output.append(sudo('chmod -x /etc/init.d/collectd'))
        output.append(sudo('killall -9 collectd'))
        # tell monitor server to no longer monitor this uuid
        r = requests.delete(monitor_server['uri']+'/machines/%s' % machine_uuid)
        if r.status_code == 200:
            disabled = True
        else:
            output.append(r.text)
        monitor_server = None

    machine = {
        'id': machine_id,
        'hasMonitoring': monitoring,
        'uuid': machine_uuid,
        'monitor_server': monitor_server
        }

    if machine_index > -1:
        machines[machine_index] = machine
    else:
        machines.append(machine)

    users.save(user, safe=True)

    ret = {
        'deployed_collectd': deployed,
        'disabled_collectd': disabled,
        'output': output
    }

    return ret


def choose_monitor_server(host, machine_uuid):
    """Returns the server responsible for monitoring the specified machine.

    Do some nifty balancing and return the IP of the relevant monitor server.

    TODO: Replace dummy code
    """
    connection = Connection()
    monitors = connection['mist'].monitors

    monitor = monitors.find({'status': 'active'})
    min = monitor[0]
    for i in monitor:
        if i['users'] < min['users']:
            min = i

    return min


def count_monitor_active_users(uri):
    """Counts active machines monitored by the specific mist.monitor"""
    connection = Connection()
    monitors = connection['mist'].monitors

    monitor = monitors.find_one({'uri': uri})
    active_users = monitor['users']

    return active_users


def update_monitor_active_users(uri):
    """Counts active machines monitored by the specific mist.monitor"""
    connection = Connection()
    monitors = connection['mist'].monitors

    monitor = monitors.find_one({'uri': uri})
    active_users = monitor['users']
    r = requests.get(uri+"/machines")
    if r.status_code == 200:
        monitor['users'] = len(r.json)
        monitors.save(monitor, safe=True)
        ret = True
    else:
        ret = False
        log.error("Could not count users at mist.monitor: " + uri)

    return ret


def get_hostname_from_uri(uri):
    """Parses URI to get the hostname"""
    ret = urlparse.urlunparse(urlparse.urlparse(uri)[:2] + ("",) * 4).split("//")[1].split(":")[0]

    return ret


def deploy_collectd(request, user, provider, host, machine_uuid, monitor_server):
    """Installs and configures a collectd node to a certain host.

    First get the proper key, connect to the machine, download our bash script
    and finally execute it as sudo.

    For sudo to work you must set env.always_use_pty to True.

    TODO: change the url to the correct one
    """
    conn = connect(request)
    private_key = user['keypairs']['default']['private']
    machine_id = request.matchdict['machine']
    ssh_user = request.params.get('ssh_user', None)

    output = []
    deploy_script_uri = request.registry.settings['deploy_script_uri']
    wget = 'wget ' + deploy_script_uri + ' -O - > /tmp/deploy_collectd.sh'
    try:
        output.append(run_command(conn, machine_id, host, ssh_user, private_key, wget))
    except:
        output.append('Could not download collectd deployment script')
        log.error(output)
        return (False, output)

    env.always_use_pty = True
    collectd_password = hex(getrandbits(64))[2:-1]
    hostname = get_hostname_from_uri(monitor_server['uri'])
    uri = monitor_server['uri']
    payload = {'uuid': machine_uuid, 'passwd': collectd_password}
    try:
        r = requests.put(uri + "/machines", params=payload)
        if r.status_code != 200:
            output.append(r.text)
            raise
    except:
        output.append('Could not add machine to monitoring server')
        log.error(output)
        return (False, output)

    try:
        output.append(sudo('chmod o+x /tmp/deploy_collectd.sh'))
        output.append(sudo('chmod +x /etc/init.d/collectd'))
        # this can fail without try going to except so check the return code
        deploy_result = sudo('su - root -c "sh -x /tmp/deploy_collectd.sh ' +
                             hostname + ' ' + machine_uuid + ' ' +
                             collectd_password + '"')
        output.append(deploy_result)
        if deploy_result.return_code != 0:
            raise
        return (True, output)
    except:
        try:
            r = requests.delete(uri + '/machines/%s' % machine_uuid)
            if r.status_code != 200:
                output.append(r.text)
                raise
        except:
            output.append('Could not cancel monitoring on %s' % uri)
        output.append('Could not run collectd deployment script.')
        log.error(output)
        return (False, output)


@view_config(route_name='stats', request_method='GET', renderer='jsonp')
def get_stats(request):
    """Get all stats for this machine, the client will draw them"""
    start = request.params.get('start', None)
    stop = request.params.get('stop', None)
    step = request.params.get('step', None)
    expression =  request.params.get('expression', None)

    session = request.environ['beaker.session']
    connection = Connection()
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})

    if not user:
        return Response('NotFound', 404)

    backend_id = request.matchdict['backend']
    machine_id = request.matchdict['machine']
    machines = user['backends'][backend_id].get('machines',[])

    machine = None
    for m in machines:
        if m['id'] == machine_id:
            machine = m
            break

    uri = None
    if machine and machine.get('monitor_server', None):
        uuid = machine['uuid']
        uri = machine['monitor_server']['uri'] + '/machines/' + uuid + '/stats?'

    ret = {}
    if uri:
        if expression: uri+='expression=%s&' % expression
        if start: uri+='start=%s&' % start
        if stop: uri+='stop=%s&' % stop
        if step: uri+='step=%s' % step

        try:
            r = requests.get(uri)
            ret = r.json
        except Exception, e:
            log.warn('Cannot get stats from %s: %s' % (uri, e))
            return Response('Service Unavailable', 503)

    return ret
