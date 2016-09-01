from mist.core.cloud.models import Cloud
from mist.core.cloud.models import Machine
from mist.core.cloud.models import CloudImage
from mist.core.keypair.models import Keypair
from mist.core.script.models import Script
from mist.core.orchestration.models import Stack, Template

from mist.core.tag.methods import get_tags_for_resource
from mist.core.tag.methods import resolve_id_and_get_tags
from mist.core.tag.methods import add_tags_to_resource
from mist.core.tag.methods import remove_tags_from_resource

from mist.core.tag.models import Tag


def test_cloud_tags(owner):
    import ipdb
    ipdb.set_trace()
    cloud = Cloud()
    cloud.title = 'AWS'
    cloud.owner = owner
    cloud.save()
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


def test_machine_tags(owner):
    pass


def test_key_tags(owner):
    pass


def test_script_tags(owner):
    pass


def test_image_tags(owner):
    pass


def test_tunnel_tags(owner):
    pass


def test_stack_tags(owner):
    pass


def test_template_tags(owner):
    pass
