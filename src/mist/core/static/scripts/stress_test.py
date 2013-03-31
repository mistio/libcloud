#!/usr/bin/python

import datetime
import requests
import sys

def issue_request_get(uri, route, param, header):
    
    req = requests.get(uri + route, params=param, headers=header)
    if req.status_code not in [200, 302]:
        print "Error, in req %s" % (route)
        sys.exit(1)
    return req


def stress_test(uri, username, password, notimes):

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
        #print "code %d %s" % (req.status_code, tid)
        if tid == "/backends":
            for ident in req.json:
                backends.append(ident['id'])

    for no in range(0, notimes):
        for tid in routes:
            for backend_id in backends:
                full_route = "/backends/" + backend_id + tid
                req = issue_request_get(uri, full_route, param, header)
                if req.status_code != 200:
                    print "code not 200 %s" % full_route 
                    sys.exit(1)
                #print "code %d %s" % (req.status_code, full_route)

    req = issue_request_get(uri, "/logout", param, header)
    if req.status_code != 200:
        print "code not 200 %s" % tid
    print "code %d /logout" % (req.status_code)


def main():
    if len(sys.argv) < 4:
        print 'Usage: %s uri username password\n' % sys.argv[0].split('/')[-1]
        sys.exit(0)
    
    username=sys.argv[2]
    password=sys.argv[3]
    uri=sys.argv[1]

    if len(sys.argv) < 5:
        nrtimes = 10
    else:
        nrtimes = int(sys.argv[4])

    start = datetime.datetime.now()
    stress_test(uri, username, password, nrtimes)
    end = datetime.datetime.now()
    print "Ran %d times for %s seconds" % (nrtimes, (end - start).seconds)


if __name__ == "__main__":
    main()
