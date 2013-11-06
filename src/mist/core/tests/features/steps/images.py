from behave import *
import time
from general_steps import time_fast, rand_str, time_mid, time_slow

@when(u'the images are loaded')
def images_loaded(context):
    image_counter = context.browser.evaluate_script('$("#home-menu li").eq(1).find(".ui-li-count").text()')
    abort_after = 30
    start = time.time()
    
    while image_counter == 0:
        delta = time.time() - start
        image_counter = context.browser.evaluate_script('$("#home-menu li").eq(1).find(".ui-li-count").text()')        
        if delta >= abort_after:
            break
    
    if image_counter != 0:
        return True
    else:
        assert False, u'Unable to load Images within 30 seconds'
        
@then(u'I should see a list of images')
def list_images (context):
    images_count = context.browser.evaluate_script('$("#images li").size()')
    if images_count > 0:
        return True
    else:
        assert False, u'Images not loaded'

@when(u'I search for {image} image')
def search_image(context, image):
    context.browser.execute_script("$('.ui-input-search input').val('%s')" % image)
    context.browser.execute_script("$('.ui-input-search input').keyup()")    
    return
    
@then(u'the first image should be {image}')
def see_image(context, image):
    length = context.browser.evaluate_script("$('#images-list li').length")
    name = ""
    for len in range(0,length):
        if not context.browser.evaluate_script("$('#images-list li').eq(%d).hasClass('ui-screen-hidden')" %len):
            name = context.browser.evaluate_script("$('.name').eq(%d).text()"%len)
    if image.lower() in name.lower():
        return
    assert False, u'The searched image is not found in searched images Or the starred image is not on top of the list'

@then(u'the second image should be {image}')
def see_image(context, image):
    length = context.browser.evaluate_script("$('#images-list li').length")
    name = ""
    for len in range(0,length):
        if not context.browser.evaluate_script("$('#images-list li').eq(%d).hasClass('ui-screen-hidden')" %len+1):
            name = context.browser.evaluate_script("$('.name').eq(%d).text()"%len+1)
    if image.lower() in name.lower():
        return
    assert False, u'The searched image is not found in searched images Or the starred image is not on top of the list'
    
@then(u'the first result should be {image}')
def see_result(context, image):
    name = context.browser.evaluate_script("$('.name').eq(0).text()")
    if image.lower() in name.lower():
        return
    assert False, u'No results found for %s' %image
    
@when(u'I star the first {image} image')
def star_first_image(context, image):
    length = context.browser.evaluate_script("$('#images-list li').length")
    name = ""
    for len in range(0,length):
        if not context.browser.evaluate_script("$('#images-list li').eq(%d).hasClass('ui-screen-hidden')" %len):
            name = context.browser.evaluate_script("$('.name').eq(%d).text()"%len)
            if image.lower() in name.lower():
                context.browser.execute_script("$('.list-item span.ui-btn-inner').eq(%d).click()" %len)
                return
    assert False, u'Could Not Star Image'
    
@when(u'I click on the first Image button')
def click_first_image(context):
    context.browser.execute_script("$('#images-list li').eq(0).find('div.ui-btn-text .name').click()")
    return