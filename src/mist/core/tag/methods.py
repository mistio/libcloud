from mongoengine import Q

from mist.core.tag.models import Tag

from mist.core.methods import trigger_session_update


def get_tags_for_resource(owner, resource_obj, *args, **kwargs):
    return [{'key': tag.key, 'value': tag.value} for tag in
            Tag.objects.get(owner=owner, resource=resource_obj)]


def resolve_id_and_get_tags(owner, rtype, rid):
    pass


def add_tags_to_resource(owner, resource_obj, rtype, rid, tags, *args, **kwargs):
    """
    This function get a list of tags in the form
    [{'key': 'joe', 'value': 'schmoe'}] and will scan the list and update all
    the tags whose keys are present but whose values are different and add all
    the missing ones
    :param owner: the resource owner
    :param resource_obj: the resource object where the tags will be added
    :param rtype: resource type
    :param rid: resource id (currently not used)
    :param tags: list of tags to be added
    """
    # merge all the tags in the list into one dict. this will also make sure
    # that if there are duplicates they will be cleaned up
    tag_dict = {}
    for tag in tags:
        tag_dict[tag['key']] = tag['value']

    for tag_obj in Tag.objects(owner=owner, resource=resource_obj):
        # if any of the tag keys is already present check if it's value should
        # be changed and remove it from the tag_dict
        if tag_obj.key in tag_dict:
            if tag_obj.value != tag_dict[tag_obj.key]:
                tag_obj.value = tag_dict[tag_obj.key]
                tag_obj.save()
            del tag_dict[tag_obj.key]

    # remaining tags in tag_dict have not been found in the db so add them now
    for key, value in tag_dict.iteritems():
        Tag(owner=owner, resource=resource_obj, key=key, value=value).save()

    trigger_session_update(owner, [rtype + 's'])


def remove_tags_from_resource(owner, resource_obj, rtype, rid, tags,
                              *args, **kwargs):
    """
    This function get a list of tags in the form [{'key': 'joe'}] or
    [{'key': 'joe', 'value': 'schmoe'}] and will delete them from the resource
    :param owner: the resource owner
    :param resource_obj: the resource object where the tags will be added
    :param rtype: resource type
    :param rid: resource id (currently not used)
    :param tags: list of tags to be deleted
    """
    # extract all the keys into a list and ensure there are no duplicates
    # because mongoengine will raise exception for duplicates in query
    key_list = list(set(map(lambda tag: tag['key'], tags)))

    # create a query that will return all the tags with
    query = reduce(lambda q1, q2: q1.__or__(q2),
                   map(lambda key: Q(key=key), key_list))

    Tag.objects(Q(owner=owner) & Q(resource=resource_obj) & (query)).delete()

    trigger_session_update(owner, [rtype + 's'])
