from pyramid.view import view_config
from pyramid.response import Response

@view_config(route_name='home', renderer='templates/home.pt')
def home(request):
    return {'project' : 'mist.core'}
    
@view_config(route_name='login')
def login(request):
    # TODO: authenticate
    session = request.environ['beaker.session']
    session['userid'] = request.params.get('userid','guest')
    session.save()
    return Response('OK',200)

@view_config(route_name='logout')
def logout(request):
    session = request.environ['beaker.session']
    session.delete()
    return Response('OK',200)