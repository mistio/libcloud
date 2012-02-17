import memcache

from logging import getLogger
from pyramid.view import view_config
from pyramid.httpexceptions import HTTPFound
from pyramid.response import Response

from pymongo import Connection

from mist.io import views as ioviews
from mist.core.config import BACKENDS, MEMCACHED_HOST, DEFAULT_POLL_INTERVAL

log = getLogger('mist.core')

    
@view_config(route_name='home', renderer='templates/home.pt')
def home(request):
    return {'project' : 'mist.core'}

@view_config(route_name='login', request_method='POST')
def login(request):
    email = request.params.get('email', '')
    session = request.environ['beaker.session']
    connection = Connection()
    users = connection['mist'].users
    user = users.find_one({'email': email})
    if not user:
        session['statusmessage'] = 'Unauthorized'
        return HTTPFound('/', 301)

    session['email'] = email
    session['backends'] = user['backends']
    # TODO: add alerts and keys to the session
    session.save()
    return HTTPFound('/', 301)

@view_config(route_name='logout')
def logout(request):
    session = request.environ['beaker.session']
    session.delete()
    return HTTPFound('/', 301)

@view_config(route_name='register', request_method='POST')
def register(request):
    email = request.params.get('email', '')
    connection = Connection()
    users = connection['mist'].users
    user = users.find_one({'email': email})
    if not user:
        users.save({'email':email, 'backends': []})
        
    return HTTPFound('/', 301)

def provider_title(id):
    if id == 1: return "EC2-US-EAST"
    if id == 10: return "EC2-US-WEST"
    if id == 2: return "EC2-EU-WEST"
    if id == 3: return "RACKSPACE"
    if id == 23: return "RACKSPACE-UK"
    if id == 41: return "OPENSTACK"
    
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
               'title'          : provider_title[int(params.get('provider', '0'))],
               'secret'         : params.get('apisecret', ''),
               'poll_interval'  : DEFAULT_POLL_INTERVAL,
               'enabled'        : True,
               }
    
    user['backends'].append(backend)
    session['backends'] = user['backends']
    users.save(user, safe=True)
    print "ok"
    return {}
    
    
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
