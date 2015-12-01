from mist.io.tests.MyRequestsClass import MyRequests


def login(uri, email, password, cookie=None):
    req = MyRequests(uri=uri + '/login', cookie=cookie, data={
        'email': email,
        'password': password
    })
    req.delete = req.unavailable_api_call
    req.put = req.unavailable_api_call
    return req


def logout(uri, cookie, csrf):
    req = MyRequests(uri=uri + '/logout', cookie=cookie, csrf=csrf)
    return req


def check_auth(uri, email, password, api_token=None):
    req = MyRequests(uri=uri + '/auth', data={
        'email': email,
        'password': password
    }, api_token=api_token)
    req.get = req.unavailable_api_call
    req.delete = req.unavailable_api_call
    req.put = req.unavailable_api_call
    return req
