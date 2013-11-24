"""  File : promos.py

   When:
       I fill in a random password                                 |login_fillin_random_password()

   Then:
       I should receive an email containing "{text}"               |login_receive_email_containing_text() 


"""
from time import sleep
from random import randrange, random
from behave import given, when, then

from general import time_fast, rand_str

@given(u'a new random mail')
def given_new_random_mail(context):
    i = int(random()*10000000)
    context.email = "test%d@mist.io" % i 

@when(u'I click the "{plan_text}" get it button')
def click_get_it_button_by_plan_text(context, plan_text):
    index = -1
    if plan_text == 'Lite': index = 0
    if plan_text == 'Basic': index = 1
    if plan_text == 'Startup': index = 2
    context.browser.find_by_css('.price-grid a')[index].click()
