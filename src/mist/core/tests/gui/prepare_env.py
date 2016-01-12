#!/home/paul/mist/mist.core/bin/python

import os
import sys
import string
import random
import argparse

import sys
sys.path[0:0] = [
  '/home/paul/mist/mist.core/eggs/Babel-2.1.1-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/Beaker-1.7.0-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/Cython-0.23.2-py2.7-linux-x86_64.egg',
  '/home/paul/mist/mist.core/eggs/Jinja2-2.7.3-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/MarkupSafe-0.23-py2.7-linux-x86_64.egg',
  '/home/paul/mist/mist.core/eggs/Paste-2.0.2-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/setuptools-19.2-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/PasteDeploy-1.5.2-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/PasteScript-2.0.2-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/PyGithub-1.25.2-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/PyJWT-1.3.0-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/PyYAML-3.11-py2.7-linux-x86_64.egg',
  '/home/paul/mist/mist.core/eggs/Pygments-2.0.2-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/Sphinx-1.3.3-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/WebOb-1.4.1-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/alabaster-0.7.6-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/amqp-1.4.6-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/ansible-1.9.3-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/anyjson-0.3.3-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/argh-0.26.1-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/backports.ssl_match_hostname-3.4.0.2-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/behave-1.2.5-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/behaving-1.4.1-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/billiard-3.3.0.19-py2.7-linux-x86_64.egg',
  '/home/paul/mist/mist.core/eggs/celery-3.1.17-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/certifi-14.5.14-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/chardet-2.3.0-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/colorama-0.2.5-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/customerio-0.1.6-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/docutils-0.12-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/ecdsa-0.11-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/enum34-1.0.4-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/flower-0.7.3-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/gevent_subprocess-0.1.1-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/gevent-1.0.2-py2.7-linux-x86_64.egg',
  '/home/paul/mist/mist.core/eggs/greenlet-0.4.9-py2.7-linux-x86_64.egg',
  '/home/paul/mist/mist.core/eggs/httpagentparser-1.7.8-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/httplib2-0.9.1-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/kombu-3.0.24-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/mixpanel_py-4.0.3-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/mongoengine-0.10.5-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/names-0.3.0-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/netaddr-0.7.18-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/nose-1.3.7-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/oauth2-1.5.211-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/oauthlib-0.7.2-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/paramiko-1.15.1-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/parse_type-0.3.4-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/parse-1.6.6-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/passlib-1.6.5-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/pathtools-0.1.2-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/pika-0.10.0-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/pycrypto-2.6.1-py2.7-linux-x86_64.egg',
  '/home/paul/mist/mist.core/eggs/pymongo-2.7.1-py2.7-linux-x86_64.egg',
  '/home/paul/mist/mist.core/eggs/pyramid-1.4-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/pysphere-0.1.7-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/python_etcd-0.4.3-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/python_memcached-1.57-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/python_openid-2.2.5-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/python_social_auth-0.2.13-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/pytz-2014.10-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/pyvmomi-5.5.0.2014.1.1-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/repoze.lru-0.6-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/requests_oauthlib-0.5.0-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/requests-2.7.0-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/rpdb-0.1.5-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/selenium-2.48.0-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/six-1.9.0-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/snowballstemmer-1.2.0-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/sockjs_tornado-1.0.2-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/sphinx_bootstrap_theme-0.4.7-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/sphinx_rtd_theme-0.1.8-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/sphinxcontrib_httpdomain-1.4.0-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/splinter-0.7.3-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/stripe-1.27.0-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/tornado-4.3-py2.7-linux-x86_64.egg',
  '/home/paul/mist/mist.core/eggs/translationstring-1.3-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/venusian-1.0-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/watchdog-0.8.3-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/websocket_client-0.29.0-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/zope.deprecation-4.1.2-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/zope.interface-4.1.2-py2.7-linux-x86_64.egg',
  '/home/paul/mist/mist.core/src/libcloud',
  '/home/paul/mist/mist.core/src/mist.io/src',
  '/home/paul/mist/mist.core/src',
  '/home/paul/mist/mist.core/eggs/backports_abc-0.4-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/singledispatch-3.4.0.3-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/dnspython-1.12.0-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/urllib3-1.14-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/Mako-1.0.3-py2.7.egg',
  '/home/paul/mist/mist.core/eggs/Chameleon-2.24-py2.7.egg',
  ]

# eggs = [
#   'eggs/ipython-4.0.1-py2.7.egg',
#   'eggs/Babel-2.1.1-py2.7.egg',
#   'eggs/Beaker-1.7.0-py2.7.egg',
#   'eggs/Cython-0.23.2-py2.7-linux-x86_64.egg',
#   'eggs/Jinja2-2.7.3-py2.7.egg',
#   'eggs/MarkupSafe-0.23-py2.7-linux-x86_64.egg',
#   'eggs/Paste-2.0.2-py2.7.egg',
#   'eggs/setuptools-19.2-py2.7.egg',
#   'eggs/PasteDeploy-1.5.2-py2.7.egg',
#   'eggs/PasteScript-2.0.2-py2.7.egg',
#   'eggs/PyGithub-1.25.2-py2.7.egg',
#   'eggs/PyJWT-1.3.0-py2.7.egg',
#   'eggs/PyYAML-3.11-py2.7-linux-x86_64.egg',
#   'eggs/Pygments-2.0.2-py2.7.egg',
#   'eggs/Sphinx-1.3.3-py2.7.egg',
#   'eggs/WebOb-1.4.1-py2.7.egg',
#   'eggs/alabaster-0.7.6-py2.7.egg',
#   'eggs/amqp-1.4.6-py2.7.egg',
#   'eggs/ansible-1.9.3-py2.7.egg',
#   'eggs/anyjson-0.3.3-py2.7.egg',
#   'eggs/argh-0.26.1-py2.7.egg',
#   'eggs/backports.ssl_match_hostname-3.4.0.2-py2.7.egg',
#   'eggs/behave-1.2.5-py2.7.egg',
#   'eggs/behaving-1.4.1-py2.7.egg',
#   'eggs/billiard-3.3.0.19-py2.7-linux-x86_64.egg',
#   'eggs/celery-3.1.17-py2.7.egg',
#   'eggs/certifi-14.5.14-py2.7.egg',
#   'eggs/chardet-2.3.0-py2.7.egg',
#   'eggs/colorama-0.2.5-py2.7.egg',
#   'eggs/customerio-0.1.6-py2.7.egg',
#   'eggs/docutils-0.12-py2.7.egg',
#   'eggs/ecdsa-0.11-py2.7.egg',
#   'eggs/enum34-1.0.4-py2.7.egg',
#   'eggs/flower-0.7.3-py2.7.egg',
#   'eggs/gevent_subprocess-0.1.1-py2.7.egg',
#   'eggs/gevent-1.0.2-py2.7-linux-x86_64.egg',
#   'eggs/greenlet-0.4.9-py2.7-linux-x86_64.egg',
#   'eggs/httpagentparser-1.7.8-py2.7.egg',
#   'eggs/httplib2-0.9.1-py2.7.egg',
#   'eggs/kombu-3.0.24-py2.7.egg',
#   'eggs/mixpanel_py-4.0.3-py2.7.egg',
#   'eggs/mongoengine-0.10.5-py2.7.egg',
#   'eggs/names-0.3.0-py2.7.egg',
#   'eggs/netaddr-0.7.18-py2.7.egg',
#   'eggs/nose-1.3.7-py2.7.egg',
#   'eggs/oauth2-1.5.211-py2.7.egg',
#   'eggs/oauthlib-0.7.2-py2.7.egg',
#   'eggs/paramiko-1.15.1-py2.7.egg',
#   'eggs/parse_type-0.3.4-py2.7.egg',
#   'eggs/parse-1.6.6-py2.7.egg',
#   'eggs/passlib-1.6.5-py2.7.egg',
#   'eggs/pathtools-0.1.2-py2.7.egg',
#   'eggs/pika-0.10.0-py2.7.egg',
#   'eggs/pycrypto-2.6.1-py2.7-linux-x86_64.egg',
#   'eggs/pymongo-2.7.1-py2.7-linux-x86_64.egg',
#   'eggs/pyramid-1.4-py2.7.egg',
#   'eggs/pysphere-0.1.7-py2.7.egg',
#   'eggs/python_etcd-0.4.3-py2.7.egg',
#   'eggs/python_memcached-1.57-py2.7.egg',
#   'eggs/python_openid-2.2.5-py2.7.egg',
#   'eggs/python_social_auth-0.2.13-py2.7.egg',
#   'eggs/pytz-2014.10-py2.7.egg',
#   'eggs/pyvmomi-5.5.0.2014.1.1-py2.7.egg',
#   'eggs/repoze.lru-0.6-py2.7.egg',
#   'eggs/requests_oauthlib-0.5.0-py2.7.egg',
#   'eggs/requests-2.7.0-py2.7.egg',
#   'eggs/rpdb-0.1.5-py2.7.egg',
#   'eggs/selenium-2.47.1-py2.7.egg',
#   'eggs/six-1.9.0-py2.7.egg',
#   'eggs/snowballstemmer-1.2.0-py2.7.egg',
#   'eggs/sockjs_tornado-1.0.2-py2.7.egg',
#   'eggs/sphinx_bootstrap_theme-0.4.7-py2.7.egg',
#   'eggs/sphinx_rtd_theme-0.1.8-py2.7.egg',
#   'eggs/sphinxcontrib_httpdomain-1.4.0-py2.7.egg',
#   'eggs/splinter-0.7.3-py2.7.egg',
#   'eggs/stripe-1.27.0-py2.7.egg',
#   'eggs/tornado-4.3-py2.7-linux-x86_64.egg',
#   'eggs/translationstring-1.3-py2.7.egg',
#   'eggs/venusian-1.0-py2.7.egg',
#   'eggs/watchdog-0.8.3-py2.7.egg',
#   'eggs/websocket_client-0.29.0-py2.7.egg',
#   'eggs/zope.deprecation-4.1.2-py2.7.egg',
#   'eggs/zope.interface-4.1.2-py2.7-linux-x86_64.egg',
#   'src/libcloud',
#   'src/mist.io/src',
#   'src',
#   'eggs/backports_abc-0.4-py2.7.egg',
#   'eggs/singledispatch-3.4.0.3-py2.7.egg',
#   'eggs/dnspython-1.12.0-py2.7.egg',
#   'eggs/urllib3-1.14-py2.7.egg',
#   'eggs/Mako-1.0.3-py2.7.egg',
#   'eggs/Chameleon-2.24-py2.7.egg',
#   'eggs/pexpect-4.0.1-py2.7.egg',
#   'eggs/traitlets-4.0.0-py2.7.egg',
#   'eggs/simplegeneric-0.8.1-py2.7.egg',
#   'eggs/pickleshare-0.5-py2.7.egg',
#   'eggs/decorator-4.0.6-py2.7.egg',
#   'eggs/ptyprocess-0.5-py2.7.egg',
#   'eggs/ipython_genutils-0.1.0-py2.7.egg',
#   'eggs/path.py-8.1.2-py2.7.egg',
#   ]


def argument_cleanup_list(parser, arg_list, arg_name, *args, **kwargs):
    parser.add_argument(arg_name, *args, **kwargs)
    arg_list.append(arg_name)


def arg_index(arg_list, arg):
    for i in range(len(arg_list)):
        if arg_list[i].startswith(arg):
            return i
    raise ValueError


def arg_to_snake(s):
    return reduce(lambda y, z: y + '_' + z,
                  filter(lambda x: x != '', s.split('-')))


def update_test_settings(arguments, cleanup_list):
    from mist.io.tests import settings
    for attr_name in cleanup_list:
        argument_attr_name = arg_to_snake(attr_name)
        snake_attr_name = argument_attr_name.swapcase()
        if hasattr(settings, snake_attr_name) and hasattr(arguments, argument_attr_name):
            new_value = getattr(arguments, argument_attr_name)
            if new_value:
                old_value = getattr(settings, snake_attr_name)
                setattr(settings, snake_attr_name, new_value)
                # print("%s: %s -> %s" % (snake_attr_name, old_value, new_value))


def clean_args(arg_list, args_to_be_removed):
    if len(arg_list) == 0 or len(args_to_be_removed) == 0:
        return
    next_arg_to_clean = args_to_be_removed.pop()
    try:
        while True:
            index = arg_index(arg_list, next_arg_to_clean)
            del arg_list[index]
            while index < len(arg_list) and not arg_list[index].startswith('-'):
                del arg_list[index]
    except ValueError:
        pass
    clean_args(arg_list, args_to_be_removed)

if __name__ == '__main__':

    parser = argparse.ArgumentParser(description='Will execute behavioral '
                                                 'tests and can also override '
                                                 'some of the test user data')
    cleanup_list = []
    argument_cleanup_list(parser, cleanup_list, '--email', default=None)
    argument_cleanup_list(parser, cleanup_list, '--name', default=None)
    argument_cleanup_list(parser, cleanup_list, '--password1', default=None)
    argument_cleanup_list(parser, cleanup_list, '--password2', default=None)
    argument_cleanup_list(parser, cleanup_list, '--mist-url', default=None)
    argument_cleanup_list(parser, cleanup_list, '--js-console-log', default=None)
    argument_cleanup_list(parser, cleanup_list, '--webdriver-log', default=None)
    argument_cleanup_list(parser, cleanup_list, '--test-output-log', default=None)
    argument_cleanup_list(parser, cleanup_list, '--screenshot-path', default=None)
    argument_cleanup_list(parser, cleanup_list, '--browser-flavor', default=None)
    # maybe this could be used to add the eggs inside a container
    argument_cleanup_list(parser, cleanup_list, '--mist-dir', default=None)

    args = parser.parse_known_args()[0]

    # print "Args submitted: " + str(args)

    update_test_settings(args, cleanup_list)

    # import ipdb
    # ipdb.set_trace()

    # if args.mist_dir:
    #     mist_dir = args.mist_dir
    # else:
    #     mist_dir = os.getcwd()
    #
    # print "Mist directory is: %s" % mist_dir
    #
    # for path in eggs:
    #     egg_path = os.path.join(mist_dir, path)
    #     sys.path.append(egg_path)
    #
    # import mist.io.tests.settings as test_settings
    # if args.user_email:
    #     test_settings.EMAIL = args.user_email
    #     if args.user_pass1:
    #         test_settings.PASSWORD1 = args.user_pass1
    #     else:
    #         test_settings.PASSWORD1 = ''.join(random.choice(string.ascii_lowercase) for _ in range(5)) + random.choice(string.digits) + random.choice(string.punctuation)
    #
    #     if args.user_pass2:
    #         test_settings.PASSWORD2 = args.user_pass2
    #     else:
    #         test_settings.PASSWORD2 = ''.join(random.choice(string.ascii_lowercase) for _ in range(5)) + random.choice(string.digits) + random.choice(string.punctuation)
    #     print "Password for user %s is %s and %s" % (test_settings.EMAIL,
    #                                                  test_settings.PASSWORD1,
    #                                                  test_settings.PASSWORD2)
    #
    # if args.user_name:
    #     test_settings.NAME = args.user_name
    #     print "User's name is %s" % test_settings.NAME
    # elif args.user_email:
    #     import names
    #     test_settings.NAME = names.get_full_name()
    #     print "User's name is %s" % test_settings.NAME
    #
    # if args.local is not None:
    #     test_settings.LOCAL = args.local
    #
    # if args.single_run is not None:
    #     test_settings.SINGLE_RUN = args.single_run
    #
    # if args.mist_url:
    #     test_settings.MIST_URL = args.mist_url
    #
    # print "Tests will%srun locally at url %s" % (' ' if test_settings.LOCAL is True else ' not ',
    #                                              test_settings.MIST_URL)

    # Make sure to remove my args before handing over to the behave main
    args_to_be_cleaned = sys.argv[1:]
    clean_args(args_to_be_cleaned, cleanup_list)

    # print "Args to be passed on to behave:" + str(args_to_be_cleaned)

    import behave.__main__
    sys.exit(behave.__main__.main(args_to_be_cleaned))

