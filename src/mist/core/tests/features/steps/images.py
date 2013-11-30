from behave import *
from time import sleep, time
from general import time_fast, time_mid, time_slow, rand_str

@when(u'the images are loaded')
def images_loaded(context):
    begin = end = time()
    while end - begin <= 30:
        image_counter = int(context.browser.find_by_css("#home-menu li")[1].find_by_css(".ui-li-count").text)
        if image_counter != 0:
            return
        end = time()
        sleep(time_mid)
    assert False, u'Unable to load Images within 30 seconds'
        
        
@then(u'I should see a list of images')
def list_images (context):
    images_count = len(context.browser.find_by_css("#images li"))
    assert images_count > 0, u'Images not loaded'


@when(u'I type "{text}" into the filter field')
def search_image(context, text):
    context.browser.find_by_css('.ui-input-search input').fill(text)
    
@then(u'the no.{index} image should be "{image}"')
def see_image(context, index, image):
    image_count = len(context.browser.find_by_css('#images-list li'))
    counter = 0
    name = ""
    for i in range(image_count):
        if not context.browser.find_by_css('#images-list li')[i].has_class('ui-screen-hidden'):
            if counter == int(index):
                name = context.browser.find_by_css('.name')[i].text
            counter += 1
    if image.lower() in name.lower():
        return
    assert False, u'Could not find "%s" image' % image

@when(u'I star the no.{index} "{image}" image')
def star_first_image(context, index, image):
    image_count = len(context.browser.find_by_css('#images-list li'))
    counter = 0
    name = ""
    for i in range(image_count):
        if not context.browser.find_by_css('#images-list li')[i].has_class('ui-screen-hidden'):
            name = context.browser.find_by_css('.name')[i].text
            if image.lower() in name.lower():
                if counter == int(index):
                    context.browser.find_by_css('.list-item span.ui-btn-inner')[i].click()
                    return
                counter +=1
    assert False, u'Could Not Star Image'
    
@when(u'I click on the no.{index} Image button')
def click_first_image(context, index):
    context.browser.find_by_css('#images-list li')[int(index)].find_by_css('div.ui-btn-text .name').click()
