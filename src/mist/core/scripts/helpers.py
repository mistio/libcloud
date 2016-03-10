from time import time
from hashlib import sha256

from pymongo import MongoClient
from mist.core.carbonclient import bulkupdate

from mist.core import config
from mist.core.helpers import user_from_email
from mist.core.user.methods import get_all_users

from mist.core.swagger.models import Swagger, Operation, Parameter
import re
import inspect
import yaml


def dbinit():
    """Set up an admin account in mongo."""
    # TODO update so that it uses User objects
    clouds = config.CLOUDS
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
                'clouds': clouds,
                'keypairs': keypairs,
                'role': 'Admin'}
        users.save(user)

    ## monitors = conn.mist.monitors
    ## monitors.remove({'uri' : uri})
    ## monitor = {'uri': uri, 'status': 'invalid', 'users': 0 }
    ## # Mist.monitor must be up and running for this to work
    ## resp = requests.get(uri + "/machines")
    ## if resp.status_code == 200:
        ## monitor['status'] = 'active'
        ## monitor['users'] = len(resp.json())
##
    ## if monitors.save(monitor):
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
    clouds = 0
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
        clouds += len(user.clouds)
        keypairs += len(user.keypairs)
        machines += user.total_machine_count
        for cloud in user.clouds.values():
            for machine in cloud.machines.values():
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
    clouds_added = db.logging.find({'action': {'$in': ['addCloud', 'add_cloud']}}).count()
    clouds_deleted = db.logging.find({'action': {'$in': ['delCloud', 'delete_cloud']}}).count()

    metric = {
        'users': all_users,
        'confirmed_users': confirmed_users,
        'active_users': active_users,
        'clouds': clouds,
        'clouds_added': clouds_added,
        'clouds_deleted': clouds_deleted,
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



def method_from_view_fun(fun):
    view_conf_args = inspect.getsource(fun).split("def")[0]
    method_regx = re.compile("route_name='api_v.*request_method='(.*)',")
    method = method_regx.findall(view_conf_args)
    if method:
        return method[0]
    return None



def mongo_view(swag,view,path,methods):
    if view.__doc__ and view.__doc__.find("---") == -1:
        return swag
    if isinstance(methods, basestring):
        methods = [methods]
    if methods and len(methods):
        swagmethod = methods[0].lower()
    else:
        swagmethod = "get"
    operation = Operation(operationId=view.__name__)
    operation.path = path
    operation.method = swagmethod
    if view.__doc__:
        if view.__doc__.find("---") != -1:
            docstring = view.__doc__.split("---")
            info = docstring[0].splitlines()
            operation.summary = info[1].strip()
            del info[1]
            desc ="\n".join(info)
            desc= desc.strip()
            operation.description = desc
            if len(docstring) > 1:
                details = docstring[1]
                try:
                    details = yaml.load(details)
                except:
                    details = {}
                    print "Not a yaml string on path {0} {1}".format(swagmethod, path)
        else:
            try:
                details = yaml.load(view.__doc__)
            except:
                details = {}
                print "Not a yaml string on path {0} {1}".format(swagmethod, path)
        path_regex = re.compile(r'{(.*?)}')
        path_params = path_regex.findall(path)
        if type(details) == dict:
            for param in details:
                required = details[param].get("required",False)
                x_in = details[param].get("in", "body")
                x_type = details[param].get("type", "string")
                if param in path_params:
                    p = Parameter(name=param,x_in="path",x_type="string",required=True)
                elif x_in == "query":
                    p = Parameter(name=param,x_in="query",x_type=x_type,required=required)
                elif x_in == "body":
                    p = Parameter(name=param,x_in="body",x_type=x_type,required=required)
                elif x_in == "header":
                    p = Parameter(name=param,x_in="header",x_type=x_type,required=required)
                # p.save()
                operation.parameters.append(p)
            # operation.save()
        swag.operations.append(operation)
        return swag

def save_swagger_spec():
    protocol, host = config.CORE_URI.split('://')
    swag = Swagger.objects.get(version="latest")
    spec = {
        "produces": ["application/json"],
        "schemes": [protocol],
        "swagger": "2.0",
        "basePath": "/",
        "host": host,
        "info": {
            "description": "Manage your clouds",
            "title": "Mist.io",
            "version": "1.0"
        },
        "security": [{
            "api_token": []
        }],
        "securityDefinitions": {
            "api_token": {
                "type": "apiKey",
                "name": "Authorization",
                "in": "header"
            }
        },
        "externalDocs": {
            "description": "Find out more about Mist.io",
            "url": "http://docs.mist.io"
        }
    }
    spec["paths"] = swag.paths()
    yamlspec = yaml.safe_dump(spec, allow_unicode=True,
                              default_flow_style=False)
    with open("api_spec.yaml", "wb") as specfile:
        specfile.write(yamlspec)
        specfile.close()



def generate_swagger():
    """Swagger generation based on pyramid views and docstrings."""
    from mist.core.__init__ import main
    import mist.core.views
    import mist.io.views

    from pyramid.config.views import MultiView
    from pyramid.interfaces import IRouteRequest
    from pyramid.interfaces import IRoutesMapper
    from pyramid.interfaces import IView
    from pyramid.interfaces import IViewClassifier

    from zope.interface import Interface

    app = main({})
    registries = {}
    registries["io"] = app.app.app.app_io.app.registry
    registries["core"] = app.app.app.app_core.registry

    try:
        swag = Swagger.objects.get(version="latest")
        exists = True
    except:
        swag = Swagger()
        exists = False
    for cont in registries:
        registry = registries[cont]
        mapper = registry.queryUtility(IRoutesMapper)
        routes = mapper.get_routes()

        for route in routes:
            request_iface = registry.queryUtility(IRouteRequest,
                                                  name=route.name)
            if request_iface is not None and route.path.startswith("/api/"):
                view_fun = registry.adapters.lookup((IViewClassifier,
                                                     request_iface, Interface),
                                                    IView, name='',
                                                    default=None)
                funs = []
                if isinstance(view_fun, MultiView):
                    for v in view_fun.views:
                        funs.append(v[1])
                else:
                    funs.append(view_fun)
                for view_fun in funs:
                    try:
                        if cont == "io":
                            if hasattr(mist.io.views, view_fun.__name__):
                                view_fun = getattr(mist.io.views,
                                                   view_fun.__name__)
                        else:
                            if hasattr(mist.core.views, view_fun.__name__):
                                view_fun = getattr(mist.core.views,
                                                   view_fun.__name__)
                        method = method_from_view_fun(view_fun)
                        if method:
                            mongo_view(swag, view_fun, route.path, method)
                    except:
                        pass

    print("Swagger spec generated")
    swag.save()
    save_swagger_spec()


def swagIt(request,response,func):
    """This will be used in a proxy mode to autogenerate response and check
       request parameters.
    """
    def types(p):
        if p in ["true", "false"]:
            p = json.loads(p)
        return {
            str: "string",
            bool: "boolean",
            list: "array",
            dict: "object",
            unicode: "string",
            type(None): "null",
            int: "integer",
            float: "float"
        }[type(p)]
    swag = Swagger.objects.get(version="latest")
    try:
        path = request.current_route_path()
        for p in request.matchdict:
            path = path.replace(request.matchdict[p],"{"+p+"}")
        op = swag.operations.get(path=path,method=request.method.lower())
        valid = True
    except Exception, e:
        valid = False
    try:
        for p in request.json_body:
            param = op.parameters.get(name=p)
            if param.x_type == types(request.json_body[p]):
                try:
                    param.example = str(request.json_body[p])
                except:
                    pass
            param.save()
    except:
        pass
    try:
        for p in request.matchdict:
            param = op.parameters.get(name=p)
            if param.x_type == types(request.matchdict[p]):
                param.example = request.matchdict[p]
            param.save()
    except:
        pass
    if valid:
        op.add_response(response.status_code,response.body)
        op.save()
