import os
import json

from behave import *
from time import time, sleep

providers_to_check = ["Azure",
                      "DigitalOcean",
                      "Linode",
                      "NephoScale",
                      "SoftLayer",
                      "EC2",
                      "GCE",
                      "Rackspace",
                      "VMware vCloud",
                      "Indonesian Cloud",
                      "KVM (via libvirt)]"]


@when(u"I decide which provider and image I'm going to test")
def make_a_decision_on_provider_and_image(context):
    if not os.path.isfile(context.mist_config['MP_DB_DIR']):
        json_object = {}
    else:
        fp = open(context.mist_config['MP_DB_DIR'])
        json_object = json.load(fp)
        fp.close()

    images = context.browser.find_elements_by_class_name('staron')
    images = sorted(images, key=lambda image: image.find_element_by_tag_name('h3').text)
    images = sorted(images, key=lambda image: image.find_element_by_class_name('tag').text)

    for provider in providers_to_check:
        if not json_object.get(provider):
            json_object[provider] = {'images_left': True,
                                     'images_already_checked': []}
        provider_json = json_object.get(provider)
        if json_object[provider]['images_left']:
            images_already_checked = json_object[provider][
                'images_already_checked']
            images_available = filter(
                lambda image: image.find_element_by_class_name(
                    'tag').text.lower() == provider.lower(), images)
            images_available = map(
                lambda image: image.find_element_by_tag_name('h3').text.lower(),
                images_available)
            images_left_to_check = [image for image in images_available if
                                    image not in images_already_checked]
            for image in images_left_to_check:
                if 'coreos' in image.lower():
                    json_object[provider]['images_already_checked'].append(image)
                else:
                    next_provider_to_check = provider
                    next_image_to_check = images_left_to_check[0]
                    json_object['next_provider_to_check'] = next_provider_to_check
                    json_object['next_image_to_check'] = next_image_to_check
                    context.mist_config['MP_MACHINE_TO_TEST'] = json_object['next_image_to_check']
                    context.mist_config['MP_PROVIDER_TO_TEST'] = json_object['next_provider_to_check']
                    break
            json_object[provider]['images_left'] = False

    json_object[provider]['images_already_checked'].append(next_image_to_check)
    fp = open(context.mist_config['MP_DB_DIR'], 'w')
    json.dump(json_object, fp)
    fp.close()


@then(u'I add the machine to the db as successfuly tested')
def mark_test_as_success(context):
    fp = open(context.mist_config['MP_DB_DIR'])
    json_object = json.load(fp)
    fp.close()

    image_name = context.mist_config['MP_MACHINE_TO_TEST']
    provider = context.mist_config['MP_PROVIDER_TO_TEST']
    json_object[provider]['images_already_checked'].append(image_name)
    json_object['next_provider_to_check'] = ""
    json_object['next_image_to_check'] = ""

    fp = open(context.mist_config['MP_DB_DIR'], 'w')
    json.dump(json_object, fp)
    fp.close()
