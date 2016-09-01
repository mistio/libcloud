from mist.core.cloud.models import Cloud
from mist.core.cloud.models import Machine
from mist.core.cloud.models import CloudImage
from mist.core.keypair.models import Keypair
from mist.core.script.models import Script
from mist.core.vpn.models import Tunnel
from mist.core.orchestration.models import Stack, Template

from mist.core.tag.methods import get_tags_for_resource
from mist.core.tag.methods import resolve_id_and_get_tags
from mist.core.tag.methods import add_tags_to_resource
from mist.core.tag.methods import remove_tags_from_resource

from mist.core.tag.models import Tag

from mist.core.exceptions import RequiredParameterMissingError


def test_cloud_tags(owner):
    cloud = Cloud()
    cloud.title = 'AWS'
    cloud.owner = owner
    cloud.save()
    try:
        assert get_tags_for_resource(owner, cloud) == [], 'Tag list should be empty'
        assert resolve_id_and_get_tags(owner, 'cloud', cloud.id) == [], \
            'Tag list should be empty'
        add_tags_to_resource(owner, cloud, 'cloud', cloud.id,
                             [{'key': 'bla', 'value': 'bla'},
                              {'key': 'bla', 'value': 'blabla'},
                              {'key': 'ra', 'value': 'tata'}])
        expected_tag_list = [{'key': 'bla', 'value': 'blabla'},
                             {'key': 'ra', 'value': 'tata'}]
        assert get_tags_for_resource(owner, cloud) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        assert resolve_id_and_get_tags(owner, 'cloud', cloud.id) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        remove_tags_from_resource(owner, cloud, 'cloud', cloud.id,
                                  [{'key': 'ra'}, {'key': 'ara'}])
        expected_tag_list = [{'key': 'bla', 'value': 'blabla'}]
        assert get_tags_for_resource(owner, cloud) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        assert resolve_id_and_get_tags(owner, 'cloud', cloud.id) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
    except Exception as e:
        cloud.delete()
        raise e


def test_machine_tags(owner):
    cloud = Cloud()
    cloud.title = 'AWS'
    cloud.owner = owner
    cloud.save()
    machine = Machine()
    machine_id = 'i-ambored'
    machine.machine_id = machine_id
    machine.cloud = cloud
    machine.save()
    try:
        assert get_tags_for_resource(owner, machine) == [], 'Tag list should be empty'
        try:
            # this should throw an exception because the cloud id must also be
            # provided
            resolve_id_and_get_tags(owner, 'machine', machine.machine_id)
        except RequiredParameterMissingError:
            pass
        assert resolve_id_and_get_tags(owner, 'machine', machine.machine_id,
                                       cloud_id=cloud.id) == [], \
            'Tag list should be empty'
        add_tags_to_resource(owner, machine, 'machine', machine.machine_id,
                             [{'key': 'bla', 'value': 'bla'},
                              {'key': 'bla', 'value': 'blabla'},
                              {'key': 'ra', 'value': 'tata'}])
        expected_tag_list = [{'key': 'bla', 'value': 'blabla'},
                             {'key': 'ra', 'value': 'tata'}]
        assert get_tags_for_resource(owner, machine) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        assert resolve_id_and_get_tags(owner, 'machine', machine.machine_id,
                                       cloud_id=cloud.id) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        remove_tags_from_resource(owner, machine, 'machine', machine.machine_id,
                                  [{'key': 'ra'}, {'key': 'ara'}])
        expected_tag_list = [{'key': 'bla', 'value': 'blabla'}]
        assert get_tags_for_resource(owner, machine) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        assert resolve_id_and_get_tags(owner, 'machine', machine.machine_id,
                                       cloud_id=cloud.id) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
    except Exception as e:
        cloud.delete()
        machine.delete()
        raise e


def test_key_tags(owner):
    key = Keypair()
    key.owner = owner
    key.name = 'key1'
    key.public = 'bla'
    key.private = 'blabla'
    key.save()
    try:
        assert get_tags_for_resource(owner, key) == [], 'Tag list should be empty'
        assert resolve_id_and_get_tags(owner, 'key', key.id) == [], \
            'Tag list should be empty'
        add_tags_to_resource(owner, key, 'key', key.id,
                             [{'key': 'bla', 'value': 'bla'},
                              {'key': 'bla', 'value': 'blabla'},
                              {'key': 'ra', 'value': 'tata'}])
        expected_tag_list = [{'key': 'bla', 'value': 'blabla'},
                             {'key': 'ra', 'value': 'tata'}]
        assert get_tags_for_resource(owner, key) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        assert resolve_id_and_get_tags(owner, 'key', key.id) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        remove_tags_from_resource(owner, key, 'key', key.id,
                                  [{'key': 'ra'}, {'key': 'ara'}])
        expected_tag_list = [{'key': 'bla', 'value': 'blabla'}]
        assert get_tags_for_resource(owner, key) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        assert resolve_id_and_get_tags(owner, 'key', key.id) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
    except Exception as e:
        key.delete()
        raise e


def test_script_tags(owner):
    script = Script()
    script.owner = owner
    script.name = 'script1'
    script.exec_type = 'executable'
    script.location_type = 'inline'
    script.script = '#!/bin/bash\necho "bla"'
    script.save()
    try:
        assert get_tags_for_resource(owner, script) == [], 'Tag list should be empty'
        assert resolve_id_and_get_tags(owner, 'script', script.id) == [], \
            'Tag list should be empty'
        add_tags_to_resource(owner, script, 'script', script.id,
                             [{'key': 'bla', 'value': 'bla'},
                              {'key': 'bla', 'value': 'blabla'},
                              {'key': 'ra', 'value': 'tata'}])
        expected_tag_list = [{'key': 'bla', 'value': 'blabla'},
                             {'key': 'ra', 'value': 'tata'}]
        assert get_tags_for_resource(owner, script) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        assert resolve_id_and_get_tags(owner, 'script', script.id) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        remove_tags_from_resource(owner, script, 'script', script.id,
                                  [{'key': 'ra'}, {'key': 'ara'}])
        expected_tag_list = [{'key': 'bla', 'value': 'blabla'}]
        assert get_tags_for_resource(owner, script) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        assert resolve_id_and_get_tags(owner, 'script', script.id) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
    except Exception as e:
        script.delete()
        raise e


def test_tunnel_tags(owner):
    tunnel = Tunnel()
    tunnel.owner = owner
    tunnel.name = 'tunnel1'
    tunnel.cidrs = ['127.0.0.1']
    tunnel.server = '192.168.0.0'
    tunnel.client = '192.168.0.1'
    tunnel.port = 8080
    tunnel.save()
    try:
        assert get_tags_for_resource(owner, tunnel) == [], 'Tag list should be empty'
        assert resolve_id_and_get_tags(owner, 'tunnel', tunnel.id) == [], \
            'Tag list should be empty'
        add_tags_to_resource(owner, tunnel, 'tunnel', tunnel.id,
                             [{'key': 'bla', 'value': 'bla'},
                              {'key': 'bla', 'value': 'blabla'},
                              {'key': 'ra', 'value': 'tata'}])
        expected_tag_list = [{'key': 'bla', 'value': 'blabla'},
                             {'key': 'ra', 'value': 'tata'}]
        assert get_tags_for_resource(owner, tunnel) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        assert resolve_id_and_get_tags(owner, 'tunnel',
                                       tunnel.id) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        remove_tags_from_resource(owner, tunnel, 'tunnel', tunnel.id,
                                  [{'key': 'ra'}, {'key': 'ara'}])
        expected_tag_list = [{'key': 'bla', 'value': 'blabla'}]
        assert get_tags_for_resource(owner, tunnel) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        assert resolve_id_and_get_tags(owner, 'tunnel',
                                       tunnel.id) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
    except Exception as e:
        tunnel.delete()
        raise e


def test_stack_tags(owner):
    stack = Stack()
    stack.owner = owner
    stack.name = 'stack1'
    stack.save()
    try:
        assert get_tags_for_resource(owner, stack) == [], 'Tag list should be empty'
        assert resolve_id_and_get_tags(owner, 'stack', stack.id) == [], \
            'Tag list should be empty'
        add_tags_to_resource(owner, stack, 'stack', stack.id,
                             [{'key': 'bla', 'value': 'bla'},
                              {'key': 'bla', 'value': 'blabla'},
                              {'key': 'ra', 'value': 'tata'}])
        expected_tag_list = [{'key': 'bla', 'value': 'blabla'},
                             {'key': 'ra', 'value': 'tata'}]
        assert get_tags_for_resource(owner, stack) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        assert resolve_id_and_get_tags(owner, 'stack',
                                       stack.id) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        remove_tags_from_resource(owner, stack, 'stack', stack.id,
                                  [{'key': 'ra'}, {'key': 'ara'}])
        expected_tag_list = [{'key': 'bla', 'value': 'blabla'}]
        assert get_tags_for_resource(owner, stack) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        assert resolve_id_and_get_tags(owner, 'stack',
                                       stack.id) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
    except Exception as e:
        stack.delete()
        raise e


def test_template_tags(owner):
    template = Template()
    template.owner = owner
    template.save()
    try:
        assert get_tags_for_resource(owner,
                                     template) == [], 'Tag list should be empty'
        assert resolve_id_and_get_tags(owner, 'template', template.id) == [], \
            'Tag list should be empty'
        add_tags_to_resource(owner, template, 'template', template.id,
                             [{'key': 'bla', 'value': 'bla'},
                              {'key': 'bla', 'value': 'blabla'},
                              {'key': 'ra', 'value': 'tata'}])
        expected_tag_list = [{'key': 'bla', 'value': 'blabla'},
                             {'key': 'ra', 'value': 'tata'}]
        assert get_tags_for_resource(owner, template) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        assert resolve_id_and_get_tags(owner, 'template',
                                       template.id) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        remove_tags_from_resource(owner, template, 'template', template.id,
                                  [{'key': 'ra'}, {'key': 'ara'}])
        expected_tag_list = [{'key': 'bla', 'value': 'blabla'}]
        assert get_tags_for_resource(owner, template) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
        assert resolve_id_and_get_tags(owner, 'template',
                                       template.id) == expected_tag_list, \
            'Tag list should be %s' % repr(expected_tag_list)
    except Exception as e:
        template.delete()
        raise e
