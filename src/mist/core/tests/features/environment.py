import os
from random import random

from behaving import environment as benv


def before_all(context):
    import behaving
    #context.sms_path = os.path.join(os.path.dirname(behaving.__file__), '../../var/sms/')
    context.mail_path = os.getcwd() +  '/var/mail/'
    benv.before_all(context)
    context.email = "test%d@mist.io" % int(random()*100000) 


def after_all(context):
    benv.after_all(context)


def before_feature(context, feature):
    benv.before_feature(context, feature)


def after_feature(context, feature):
    benv.after_feature(context, feature)


def before_scenario(context, scenario):
    benv.before_scenario(context, scenario)


def after_scenario(context, scenario):
    benv.after_scenario(context, scenario)