from mist.io.tests.api.io import MistIoApi
from mist.io.tests.api.mistrequests import MistRequests


class MistCoreApi(MistIoApi):

    def login(self, email, password, service=None, cookie=None):
        req = MistRequests(uri=self.uri + '/login', cookie=cookie, data={
            'email': email,
            'password': password
        })
        req.delete = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req

    def logout(self, cookie, csrf):
        req = MistRequests(uri=self.uri + '/logout', cookie=cookie, csrf=csrf)
        return req

    def check_auth(self, email='', password='', api_token_name='',
                   api_token=None):
        req = MistRequests(uri=self.uri + '/auth', data={
            'email': email,
            'password': password,
            'name': api_token_name
        }, api_token=api_token)
        req.get = req.unavailable_api_call
        req.delete = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req

    def list_tokens(self, api_token):
        req = MistRequests(uri=self.uri + '/tokens', api_token=api_token)
        req.post = req.unavailable_api_call
        req.delete = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req

    def create_token(self, email, password, api_token, ttl, new_api_token_name=None):
        data = {
            'email': email,
            'password': password,
            'ttl': ttl
        }
        if new_api_token_name:
            data.update({'name': new_api_token_name})
        req = MistRequests(uri=self.uri + '/tokens', data=data, api_token=api_token)
        req.get = req.unavailable_api_call
        req.delete = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req

    def revoke_token(self, api_token, api_token_id):
        req = MistRequests(uri=self.uri + '/tokens', data={'id': api_token_id},
                           api_token=api_token)
        req.get = req.unavailable_api_call
        req.post = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req

    def tokens(self, api_token, **kwargs):
        req = MistRequests(uri=self.uri + '/tokens', data=kwargs, api_token=api_token)
        req.put = req.unavailable_api_call
        return req

    def ping(self, api_token):
        req = MistRequests(uri=self.uri + '/ping', api_token=api_token)
        req.put = req.unavailable_api_call
        req.delete = req.unavailable_api_call
        return req

    def su(self, api_token):
        req = MistRequests(uri=self.uri + '/su', api_token=api_token)
        req.post = req.unavailable_api_call
        req.delete = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req
