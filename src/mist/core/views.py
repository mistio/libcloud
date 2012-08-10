import memcache

from logging import getLogger
from random import getrandbits
from time import time

from pyramid.view import view_config
from pyramid.httpexceptions import HTTPFound
from pyramid.response import Response

from pyramid_mailer import get_mailer
from pyramid_mailer.message import Message

from pymongo import Connection

from libcloud.compute.providers import get_driver

from mist.io import views as ioviews
from mist.core.config import *

log = getLogger('mist.core')


@view_config(route_name='home', renderer='templates/home.pt')
def home(request):
    return {'project' : 'mist.core'}


@view_config(route_name='login', request_method='POST')
def login(request):
    email = request.params.get('email', '')
    password = request.params.get('password', '')
    session = request.environ['beaker.session']
    connection = Connection()
    users = connection['mist'].users

    user = users.find_one({'email': email})

    if not user or user.get('status') != 'confirmed' \
        or password != 'b923f1A3@4':
        session['statusmessage'] = 'Unauthorized'
        return Response('Unauthorized', 401)

    session['email'] = email
    session['backends'] = user['backends']
    # TODO: add alerts and keys to the session
    session.save()
    
    for backend in user['backends']:
        driver = get_driver(int(backend['provider']))
        if 'host' in backend.keys():
            conn = driver(backend['id'],
                      backend['secret'],
                      False,
                      host=backend['host'],
                      ex_force_auth_url=backend.get('auth_url', None),
                      ex_force_auth_version=backend.get('auth_version', '1.0'),
                      port=80)
        else:
            conn = driver(backend['id'], backend['secret'])
        try:    
            machines = conn.list_nodes()
        except:
            continue
        
        if not user.has_key('machines'):
            user['machines'] = []
            users.save(user, safe=True)
        
        dbmachines = user['machines']
            
        for m in machines:
            machine_exists = False
            
            for dbm in dbmachines:
                if dbm['id'] == m.id:
                    machine_exists = True
            
            if not machine_exists:
                machine = {'id': m.id,
                               'hasMonitoring': False,
                               }
                user['machines'].append(machine)
    
        users.save(user, safe=True)
   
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
    backend = {'provider'       : params.get('provider', ''),
               'id'             : params.get('apikey', ''),
               'title'          : PROVIDER_TITLES[params.get('provider', '0')],
               'secret'         : params.get('apisecret', ''),
               'poll_interval'  : DEFAULT_POLL_INTERVAL,
               'enabled'        : True,
               }

    user['backends'].append(backend)
    users.save(user, safe=True)

    session['backends'] = user['backends']
    session.save()

    return backend


@view_config(route_name='alerts', request_method='GET', renderer='json')
def list_alerts(request, renderer='json'):
    '''View alert history'''
    #TODO: populate this
    ret = {}
    return ret


@view_config(route_name='alerts', request_method='POST', renderer='json')
def send_alert(request, renderer='json'):
    '''Forwards an alert event'''
    #TODO: populate this
    ret = {}
    return ret


@view_config(route_name='alert_settings', request_method='GET', renderer='json')
def list_alert_settings(request, renderer='json'):
    '''List all the alert rules'''
    #TODO: populate this
    ret = {}
    return ret


@view_config(route_name='alert_settings', request_method='POST', renderer='json')
def update_alert(request, renderer='json'):
    '''Update/set and alert rule'''
    #TODO: populate this
    ret = {}
    return ret


@view_config(route_name='monitoring', request_method='GET', renderer='json')
def check_monitoring(request, renderer='json'):
    '''Check if monitoring is enabled for this machine'''
    session = request.environ['beaker.session']
    connection = Connection()
    db = connection['mist']
    users = db.users
    
    user = users.find_one({'email': session['email']})

    hasMonitoring = False
    # can I not search?
    for machine in user['machines']:
        if machine['id'] == request.matchdict['machine']:
            hasMonitoring = machine['hasMonitoring']
    
    ret = {'monitoring': hasMonitoring}
    # TODO: we should store in each user the machine ids for which 
    # monitoring is enabled. Not sure which is the best way in mongodb
    # now it always returns the initial value False
    '''
    monitoring_active = users.find_one({'email': session['email'],
                                        'machine': session['machine']})

    if monitoring_active:
        ret['monitoring'] = True
    '''

    return ret


@view_config(route_name='monitoring', request_method='POST', renderer='json')
def update_monitoring(request, renderer='json'):
    '''Enable/disable monitoring for this machine'''
    # this should also be in mist.io, pointed to https://mist.io/.../monitoring
    # so we could charge guys using the FOSS package with our monitoring
    session = request.environ['beaker.session']
    connection = Connection()
    db = connection['mist']
    users = db.users
    user = users.find_one({'email': session['email']})

    monitoring = True #pick from POST

    machine = None
    # can I not search?
    for m in user['machines']:
        if m['id'] == request.matchdict['machine']:
            machine = m
            break
    
    monitoring = request.json_body['monitoring']
    machine['hasMonitoring'] = monitoring
    users.save(user, safe=True)
    
    ret = {}
    return ret


@view_config(route_name='stats', request_method='GET', renderer='json')
def get_stats(request, renderer='json'):
    '''Get all stats for this machine, the client will draw them'''
    session = request.environ['beaker.session']
    connection = Connection()
    db = connection['collectd']
    # TODO: the machine id should be written in mongo and not just host name
    '''
    machine_id = session['machine']
    '''

    # TODO: period could be set to 
    #   hour - realtime data with 10sec full resolution
    #   day - less resolution
    #   week - ....
    # for now we return data from a certain hour, check ISODate lines
    '''
    period = session['period']
    '''

    cpu_data = db.cpu.find({'host': 'monit.mist.io',
                            'type_instance': 'idle',
                            'plugin_instance': 1}, limit=200)

    stats = []

    for point in cpu_data:
        stats.append(point)

    # TODO: others include df, disk, entropy, interface, irq, load, memory,
    # network, processes, users
    
    ret = {'cpu':stats}
    
    return ret

