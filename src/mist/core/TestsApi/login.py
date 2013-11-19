from mist.io.TestsApi.MyRequestsClass import MyRequests


def login(uri, username, password, cookie=None):
    params = {
        'email': username,
        'password': password
    }
    req = MyRequests(uri=uri+'/login', cookie=cookie, data=params)
    response = req.post()
    assert response.ok, u'\nGot %d Response Status: %s \n%s' % (response.status_code, response.reason, response.text)

    return response

