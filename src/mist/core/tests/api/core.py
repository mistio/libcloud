from mist.io.tests.MyRequestsClass import MyRequests


class MistCoreApi(object):

    def __init__(self, uri):
        self.uri = uri

    def login(self, email, password, cookie=None):
        req = MyRequests(uri=self.uri + '/login', cookie=cookie, data={
            'email': email,
            'password': password
        })
        req.delete = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req

    def logout(self, cookie, csrf):
        req = MyRequests(uri=self.uri + '/logout', cookie=cookie, csrf=csrf)
        return req

    def check_auth(self, email='', password='', api_token_name='',
                   api_token=None):
        req = MyRequests(uri=self.uri + '/auth', data={
            'email': email,
            'password': password,
            'name': api_token_name
        }, api_token=api_token)
        req.get = req.unavailable_api_call
        req.delete = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req

    def list_tokens(self, api_token):
        req = MyRequests(uri=self.uri + '/tokens', api_token=api_token)
        req.post = req.unavailable_api_call
        req.delete = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req

    def create_token(self, api_token, new_api_token_name, ttl):
        req = MyRequests(uri=self.uri + '/tokens', data={
            'name': new_api_token_name,
            'ttl': ttl
        }, api_token=api_token)
        req.get = req.unavailable_api_call
        req.delete = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req

    def revoke_token(self, api_token, api_token_id):
        req = MyRequests(uri=self.uri + '/tokens', data={'id': api_token_id},
                         api_token=api_token)
        req.get = req.unavailable_api_call
        req.post = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req

    def tokens(self, api_token, **kwargs):
        req = MyRequests(uri=self.uri + '/tokens', data=kwargs, api_token=api_token)
        req.put = req.unavailable_api_call
        return req
