import json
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

    def check_auth(self, email, password='', api_token_name='', ttl='',
                   api_token=None):
        data = {'email': email}
        if password:
            data.update({'password': password})
        if api_token_name:
            data.update({'name': api_token_name})
        if ttl:
            data.update({'ttl': ttl})
        req = MistRequests(uri=self.uri + '/auth', data=data, api_token=api_token)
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
        req = MistRequests(uri=self.uri + '/tokens',
                           params={'id': api_token_id},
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

    def add_cronjob_entry(self, user, name, machines_per_cloud, enabled,
                          cronjob_type, cronjob_entry, api_token,
                          expires='', script_id='', action=''):
        data = {
            'user': user,
            'name': name,
            'script_id': script_id,
            'action': action,
            'machines_per_cloud': machines_per_cloud,
            'enabled': enabled,
            'expires': expires,
            'cronjob_type': cronjob_type,
            'cronjob_entry': cronjob_entry
        }
        req = MistRequests(uri=self.uri + '/cronjobs',
                           data=json.dumps(data), api_token=api_token)
        req.get = req.unavailable_api_call
        req.delete = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req

    def edit_cronjob_entry(self, user, name, machines_per_cloud, enabled,
                           cronjob_type, cronjob_entry, cronjob_id, api_token,
                           expires='', script_id='', action=''):
        data = {
            'user': user,
            'name': name,
            'script_id': script_id,
            'action': action,
            'machines_per_cloud': machines_per_cloud,
            'enabled': enabled,
            'expires': expires,
            'cronjob_type': cronjob_type,
            'cronjob_entry': cronjob_entry
        }

        req = MistRequests(uri=self.uri + '/cronjobs/'+cronjob_id,
                           data=json.dumps(data), api_token=api_token)
        req.get = req.unavailable_api_call
        req.delete = req.unavailable_api_call
        req.post = req.unavailable_api_call
        return req

    def list_cronjobs_entries(self,api_token):
        req = MistRequests(uri=self.uri + '/cronjobs', api_token=api_token)
        req.post = req.unavailable_api_call
        req.delete = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req

    def show_cronjobs_entry(self, cronjob_id, api_token):
        req = MistRequests(uri=self.uri+'/cronjobs/'+cronjob_id,
                           api_token=api_token)
        req.post = req.unavailable_api_call
        req.delete = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req

    def delete_cronjob(self, cronjob_id, api_token):
        req = MistRequests(uri=self.uri+'/cronjobs/'+cronjob_id,
                           api_token=api_token)
        req.get = req.unavailable_api_call
        req.post = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req

    def show_job(self, api_token, job_id):
        req = MistRequests(uri=self.uri + '/jobs/%s' % job_id,
                           api_token=api_token)
        req.post = req.unavailable_api_call
        req.delete = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req

    def add_script(self, api_token, name, exec_type, location_type, script=None,
                   entrypoint=None, description=None):
        data = {
            'name': name,
            'exec_type': exec_type,
            'location_type': location_type
        }
        if script is not None:
            data['script'] = script
        if entrypoint is not None:
            data['entrypoint'] = entrypoint
        if description is not None:
            data['description'] = description
        req = MistRequests(uri=self.uri + '/scripts', api_token=api_token,
                           data=data)
        req.get = req.unavailable_api_call
        req.delete = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req

    def show_script(self, api_token, script_id):
        req = MistRequests(uri=self.uri + '/scripts/%s' % script_id,
                           api_token=api_token)
        req.post = req.unavailable_api_call
        req.delete = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req

    def list_scripts(self, api_token):
        req = MistRequests(uri=self.uri + '/scripts', api_token=api_token)
        req.post = req.unavailable_api_call
        req.delete = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req

    def edit_script(self, api_token, script_id, new_name, new_description=''):
        data = {'new_name': new_name}
        if new_description:
            data.update({'new_description': new_description})

        req = MistRequests(uri=self.uri + '/scripts/%s' % script_id,
                           api_token=api_token, data=data)
        req.get = req.unavailable_api_call
        req.post = req.unavailable_api_call
        req.delete = req.unavailable_api_call
        return req

    def delete_script(self, api_token, script_id):
        req = MistRequests(uri=self.uri + '/scripts/%s' % script_id,
                           api_token=api_token)
        req.get = req.unavailable_api_call
        req.post = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req

    def delete_scripts(self, api_token, script_ids):
        req = MistRequests(uri=self.uri + '/scripts',
                           json={'script_ids': script_ids},
                           api_token=api_token)

        req.get = req.unavailable_api_call
        req.post = req.unavailable_api_call
        req.put = req.unavailable_api_call
        return req
