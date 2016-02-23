import json
import string
import random
import requests

bash_script_no_shebang = """
touch ~/bla
echo "whatever" > ~/bla
echo "what else" >> ~/bla
"""

bash_script = """#!/bin/bash
touch ~/bla
echo "whatever" > ~/bla
echo "what else" >> ~/bla
"""

ansible_script_with_error = """
- name: Dummy ansible playbook
hosts: localhost
  tasks:
   - name: Dummy task
     debug:
       msg: "Hello World"
"""

ansible_script = """#!bla
- name: Dummy ansible playbook
  hosts: localhost
  tasks:
   - name: Dummy task
     debug:
       msg: "Hello World"
"""


def get_scripts_with_name(name, scripts):
    return filter(lambda x: x['name'] == name, scripts)


def get_random_script_name(existing_scripts):
    while True:
        random_script_name = ''.join([random.choice(string.ascii_letters +
                                                    string.digits) for _ in
                                      range(6)])
        scripts = get_scripts_with_name(random_script_name, existing_scripts)
        if len(scripts) == 0:
            return random_script_name


def test_001_list_scripts(pretty_print, mist_core, valid_api_token):
    response = mist_core.list_scripts(api_token=valid_api_token).get()
    assert response.status_code == requests.codes.ok, response.content
    print response.content
    print "Success!!!"


def test_002_add_script_with_no_name(pretty_print, mist_core, valid_api_token):
    response = mist_core.add_script(api_token=valid_api_token,
                                    name='',
                                    location_type='',
                                    exec_type='').post()
    assert response.status_code == requests.codes.bad_request
    response = mist_core.add_script(api_token=valid_api_token,
                                    location_type='',
                                    name='',
                                    exec_type='').post()
    assert response.status_code == requests.codes.bad_request
    print "Success!!!"


def test_003_add_script_with_no_location_type(pretty_print, cache, mist_core,
                                              valid_api_token):
    response = mist_core.list_scripts(api_token=valid_api_token).get()
    assert response.status_code == requests.codes.ok, response.content
    script_list = json.loads(response.content)
    cache.set('script_tests/bash_script_name',
              get_random_script_name(script_list))
    response = mist_core.add_script(api_token=valid_api_token,
                                    name=cache.get(
                                        'script_tests/bash_script_name',
                                        ''),
                                    location_type='',
                                    exec_type='').post()
    assert response.status_code == requests.codes.bad_request, response.content
    print "Success!!!"


def test_004_add_script_with_no_exec_type(pretty_print, cache, mist_core,
                                          valid_api_token):
    response = mist_core.add_script(api_token=valid_api_token,
                                    name=cache.get(
                                        'script_tests/bash_script_name',
                                        ''),
                                    location_type='inline',
                                    exec_type='').post()
    assert response.status_code == requests.codes.bad_request, response.content
    print "Success!!!"


def test_005_add_script_with_no_script(pretty_print, cache, mist_core,
                                       valid_api_token):
    response = mist_core.add_script(api_token=valid_api_token,
                                    name=cache.get(
                                        'script_tests/bash_script_name',
                                        ''),
                                    location_type='inline',
                                    exec_type='executable').post()
    assert response.status_code == requests.codes.bad_request, response.content
    print "Success!!!"


def test_006_add_bash_script_wrong_exec_type(pretty_print, cache, mist_core,
                                             valid_api_token):
    response = mist_core.add_script(api_token=valid_api_token,
                                    name=cache.get(
                                        'script_tests/bash_script_name',
                                        ''),
                                    location_type='inline',
                                    exec_type='exece',
                                    script=bash_script).post()
    assert response.status_code == requests.codes.bad_request, response.content
    print "Success!!!"


def test_007_add_bash_script_no_shebang(pretty_print, cache, mist_core,
                                        valid_api_token):
    response = mist_core.add_script(api_token=valid_api_token,
                                    name=cache.get(
                                        'script_tests/bash_script_name',
                                        ''),
                                    location_type='inline',
                                    exec_type='executable',
                                    script=bash_script_no_shebang).post()
    assert response.status_code == requests.codes.bad_request, response.content
    print "Success!!!"


def test_008_add_bash_script_with_absolute_antrypoint(pretty_print, cache,
                                                      mist_core,
                                                      valid_api_token):
    response = mist_core.add_script(api_token=valid_api_token,
                                    name=cache.get(
                                        'script_tests/bash_script_name',
                                        ''),
                                    location_type='inline',
                                    exec_type='executable',
                                    script=bash_script_no_shebang,
                                    entrypoint='/home/yada/yada').post()
    assert response.status_code == requests.codes.bad_request, response.content
    print "Success!!!"


def test_009_add_bash_script(pretty_print, cache, mist_core,
                             valid_api_token):
    response = mist_core.add_script(api_token=valid_api_token,
                                    name=cache.get(
                                        'script_tests/bash_script_name',
                                        ''),
                                    location_type='inline',
                                    exec_type='executable',
                                    script=bash_script).post()
    assert response.status_code == requests.codes.ok, response.content
    response = mist_core.list_scripts(api_token=valid_api_token).get()
    assert response.status_code == requests.codes.ok, response.content
    script = get_scripts_with_name(
        cache.get('script_tests/bash_script_name', ''),
        json.loads(response.content))
    assert len(script) > 0, \
        "Script was added but is not visible in the list of scripts"
    script = script[0]
    cache.set('script_tests/bash_script_id', script['script_id'])
    print "Success!!!"


def test_010_add_duplicate_bash_script(pretty_print, cache, mist_core,
                                       valid_api_token):
    response = mist_core.add_script(api_token=valid_api_token,
                                    name=cache.get(
                                        'script_tests/bash_script_name',
                                        ''),
                                    location_type='inline',
                                    exec_type='executable',
                                    script=bash_script).post()
    assert response.status_code == requests.codes.conflict, response.content
    print "Success!!!"


def test_011_test_show_script(pretty_print, cache, mist_core, valid_api_token):
    response = mist_core.show_script(valid_api_token,
                                     cache.get('script_tests/bash_script_id',
                                               '')).get()
    assert response.status_code == requests.codes.ok, response.content
    script = json.loads(response.content)
    assert script['script'] == bash_script, script['script']
    print "Success!!!"


def test_012_test_show_script_with_wrong_id(pretty_print, cache, mist_core,
                                            valid_api_token):
    response = mist_core.show_script(valid_api_token,
                                     cache.get('script_tests/bash_script_id',
                                               '')[:-2]).get()
    assert response.status_code == requests.codes.not_found, response.content
    print "Success!!!"


def test_013_test_add_ansible_script(pretty_print, cache, mist_core,
                                     valid_api_token):
    response = mist_core.list_scripts(api_token=valid_api_token).get()
    assert response.status_code == requests.codes.ok, response.content
    ansible_script_name = get_random_script_name(json.loads(response.content))
    response = mist_core.add_script(api_token=valid_api_token,
                                    name=ansible_script_name,
                                    location_type='inline',
                                    exec_type='ansible',
                                    script=ansible_script,
                                    entrypoint='bla').post()
    assert response.status_code == requests.codes.ok, response.content
    cache.set('script_tests/ansible_script_name', ansible_script_name)
    response = mist_core.list_scripts(api_token=valid_api_token).get()
    assert response.status_code == requests.codes.ok, response.content
    script = get_scripts_with_name(
        cache.get('script_tests/ansible_script_name', ''),
        json.loads(response.content))
    assert len(script) > 0, \
        "Script was added but is not visible in the list of scripts"
    script = script[0]
    cache.set('script_tests/ansible_script_id', script['script_id'])
    print "Success!!!"


def test_014_test_add_ansible_wrong_yaml_format(pretty_print, cache, mist_core,
                                                valid_api_token):
    response = mist_core.list_scripts(api_token=valid_api_token).get()
    assert response.status_code == requests.codes.ok, response.content
    ansible_script_name = get_random_script_name(json.loads(response.content))
    response = mist_core.add_script(api_token=valid_api_token,
                                    name=ansible_script_name,
                                    location_type='inline',
                                    exec_type='ansible',
                                    script=ansible_script_with_error,
                                    entrypoint='bla').post()
    assert response.status_code == requests.codes.server_error, response.content
    print "Success!!!"


def test_015_test_rename_script_with_wrong_script_id(pretty_print, cache,
                                                     mist_core,
                                                     valid_api_token):
    response = mist_core.edit_script(api_token=valid_api_token,
                                     script_id='bla',
                                     new_name='').put()
    assert response.status_code == requests.codes.bad_request, response.content
    print "Success!!!"


def test_016_test_rename_script_with_no_name(pretty_print, cache, mist_core,
                                             valid_api_token):
    response = mist_core.edit_script(api_token=valid_api_token,
                                     script_id=cache.get(
                                         'script_tests/bash_script_id', ''),
                                     new_name='').put()
    assert response.status_code == requests.codes.bad_request, response.content
    print "Success!!!"


def test_017_test_rename_script_with_no_name(pretty_print, cache, mist_core,
                                             valid_api_token):
    response = mist_core.edit_script(api_token=valid_api_token,
                                     script_id=cache.get(
                                         'script_tests/bash_script_id', ''),
                                     new_name='').put()
    assert response.status_code == requests.codes.bad_request, response.content
    print "Success!!!"


def test_018_rename_script(pretty_print, cache, mist_core, valid_api_token):
    response = mist_core.list_scripts(api_token=valid_api_token).get()
    assert response.status_code == requests.codes.ok, response.content
    new_script_name = get_random_script_name(json.loads(response.content))
    response = mist_core.edit_script(api_token=valid_api_token,
                                     script_id=cache.get(
                                         'script_tests/bash_script_id', ''),
                                     new_name=new_script_name).put()
    assert response.status_code == requests.codes.ok, response.content
    assert json.loads(response.content)['new_name'] == new_script_name
    response = mist_core.list_scripts(api_token=valid_api_token).get()
    assert response.status_code == requests.codes.ok, response.content
    script = get_scripts_with_name(
        cache.get('script_tests/bash_script_name', ''),
        json.loads(response.content))
    assert len(script) == 0, \
        "Script with old name is still listed in the scripts"
    script = get_scripts_with_name(
        new_script_name,
        json.loads(response.content))
    assert len(script) > 0, \
        "Script was renamed but is not visible in the list of scripts"
    cache.set('script_tests/bash_script_name', new_script_name)
    print "Success!!!"


def test_019_delete_script_with_wrong_api_token(pretty_print, cache, mist_core,
                                                valid_api_token):
    response = mist_core.delete_script(api_token='00' + valid_api_token[:-2],
                                       script_id=cache.get(
                                           'script_tests/bash_script_id',
                                           '')).delete()
    assert response.status_code == requests.codes.unauthorized, response.content
    print "Success!!!"


def test_020_delete_script_with_wrong_script_id(pretty_print, cache, mist_core,
                                                valid_api_token):
    response = mist_core.delete_script(api_token=valid_api_token,
                                       script_id='bla').delete()
    assert response.status_code == requests.codes.not_found, response.content
    print "Success!!!"


def test_021_delete_script(pretty_print, cache, mist_core, valid_api_token):
    response = mist_core.delete_script(api_token=valid_api_token,
                                       script_id=cache.get(
                                           'script_tests/bash_script_id',
                                           '')).delete()
    assert response.status_code == requests.codes.ok, response.content
    print "Success!!!"


def test_022_delete_multiple_scripts_with_wrong_api_token(pretty_print, cache,
                                                          mist_core,
                                                          valid_api_token):
    response = mist_core.delete_scripts(api_token='00' + valid_api_token[:-2],
                                        script_ids=[]).delete()
    assert response.status_code == requests.codes.unauthorized, response.content
    print "Success!!!"


def test_023_delete_multiple_scripts_with_no_script_ids(pretty_print, cache,
                                                        mist_core,
                                                        valid_api_token):
    response = mist_core.delete_scripts(api_token=valid_api_token,
                                        script_ids=[]).delete()
    assert response.status_code == requests.codes.bad_request, response.content
    print "Success!!!"


def test_024_delete_multiple_wrong_script_ids(pretty_print, cache,
                                              mist_core,
                                              valid_api_token):
    response = mist_core.delete_scripts(api_token=valid_api_token,
                                        script_ids=['bla', 'bla2']).delete()
    assert response.status_code == requests.codes.not_found, response.content
    print "Success!!!"


def test_025_delete_multiple_scripts(pretty_print, cache,
                                     mist_core,
                                     valid_api_token):
    script_ids = [cache.get('script_tests/bash_script_id', ''),
                  cache.get('script_tests/bash_script_id', '')]
    # add 3 more scripts and then delete them along with the scripts
    # created previously
    for i in range(3):
        response = mist_core.list_scripts(api_token=valid_api_token).get()
        assert response.status_code == requests.codes.ok, response.content
        new_script_name = get_random_script_name(json.loads(response.content))
        response = mist_core.add_script(api_token=valid_api_token,
                                        name=new_script_name,
                                        location_type='inline',
                                        exec_type='executable',
                                        script=bash_script).post()
        assert response.status_code == requests.codes.ok, response.content
        response = mist_core.list_scripts(api_token=valid_api_token).get()
        assert response.status_code == requests.codes.ok, response.content
        script = get_scripts_with_name(new_script_name,
                                       json.loads(response.content))
        assert len(script) > 0, \
            "Script was added but is not visible in the list of scripts"
        script_ids.append(script[0]['script_id'])

    script_ids.append('bla')
    script_ids.append('bla2')

    script_ids.append(cache.get('script_tests/ansible_script_id', ''))
    script_ids.append(cache.get('script_tests/ansible_script_id', ''))

    response = mist_core.delete_scripts(api_token=valid_api_token,
                                        script_ids=script_ids).delete()
    assert response.status_code == requests.codes.ok, response.content
    report = json.loads(response.content)
    for script_id in script_ids:
        if 'bla' not in script_id:
            assert report.get(script_id, '') == 'deleted', report
        if 'bla' in script_id:
            assert report.get(script_id, '') == 'not_found', report

    print "Success!!!"

