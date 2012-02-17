import memcache

from logging import getLogger
from pyramid.view import view_config
from pyramid.httpexceptions import HTTPFound
from pyramid.response import Response

from pymongo import Connection

from mist.io import views as ioviews
from mist.core.config import BACKENDS, MEMCACHED_HOST

log = getLogger('mist.core')

    
@view_config(route_name='home', renderer='templates/home.pt')
def home(request):
    return {'project' : 'mist.core'}

@view_config(route_name='login', request_method='POST')
def login(request):
    userid = request.params.get('userid', '')
    session = request.environ['beaker.session']
    connection = Connection()
    users = connection['mist'].users
    user = users.find_one({'userid': userid})
    #if not user:
    #    session['statusmessage'] = 'Unauthorized'
    #    return HTTPFound('/', 301)

    session['userid'] = userid
    session['backends'] = BACKENDS #user.backends
    # TODO: add alerts and keys to the session
    session.save()
    return HTTPFound('/', 301)

@view_config(route_name='logout')
def logout(request):
    session = request.environ['beaker.session']
    session.delete()
    return HTTPFound('/', 301)

@view_config(route_name='backends', request_method='POST')
def add_backend(request):
    connection = Connection()
    db = connection['mist']
    users = db.users
    user = users.find_one({'userid': userid})
    if not user:
        return Response('Unauthorized', 401)
    user['backends'].append
    users.insert
    
@view_config(route_name='alerts', request_method='GET')
def list_alerts(request):
    '''View alert history'''
    #TODO: populate this
    ret = {}
    return Response(json.dumps(ret))

@view_config(route_name='alerts', request_method='POST')
def send_alert(request):
    '''Forwards an alert event'''
    #TODO: populate this
    ret = {}
    return Response(json.dumps(ret))

@view_config(route_name='alert_settings', request_method='GET')
def list_alert_settings(request):
    '''List all the alert rules'''
    #TODO: populate this
    ret = {}
    return Response(json.dumps(ret))

@view_config(route_name='alert_settings', request_method='POST')
def update_alert(request):
    '''Update/set and alert rule'''
    #TODO: populate this
    ret = {}
    return Response(json.dumps(ret))
