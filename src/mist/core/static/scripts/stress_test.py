#!/home/ananos/develop/unweb/mist.core/bin/cloudpy

import datetime
import requests
import sys


username=''
password=''
uri=''

def issue_request_get(uri, route, param, header):
    
    req = requests.get(uri + route, params=param, headers=header)
    if req.status_code not in [200, 302]:
        print "Error, in req %s" % (route)
        sys.exit(1)
    return req


def stress_test(uri, username, password):

    param = { 'email': username, 'password': password }
    loginreq = requests.post(uri + "/login", params=param)
    
    if loginreq.status_code != 200:
        print "Unauthorized"
        sys.exit(1) 
    else:
        print "Login Successful"
    
    cookie = loginreq.headers['set-cookie'].split(';')[0]
    print cookie
    
    param=None
    
    header={'Cookie': cookie}
    
    basic_routes = [
        "/",
        "/keys",
        "/backends",
        "/monitoring",
        "/logout"
        ]
    
    routes = [
        "/images",
        "/machines",
        "/sizes",
        "/locations",
        ]
    
    backends = []
    for tid in basic_routes[:-1]:
        req = issue_request_get(uri, tid, param, header)
        if req.status_code != 200:
            print "code not 200 %s" % tid
        print "code %d %s" % (req.status_code, tid)
        if tid == "/backends":
            for ident in req.json:
                backends.append(ident['id'])
    
    for tid in routes:
        for backend_id in backends:
            full_route = "/backends/" + backend_id + tid
            req = issue_request_get(uri, full_route, param, header)
            if req.status_code != 200:
                print "code not 200 %s" % full_route 
                sys.exit(1)
            print "code %d %s" % (req.status_code, full_route)
    
start = datetime.datetime.now()
stress_test(uri, username, password)
end = datetime.datetime.now()
print "Total time = %s" % (end - start).seconds
