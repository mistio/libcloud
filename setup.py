import os

from setuptools import setup, find_packages

here = os.path.abspath(os.path.dirname(__file__))
README = open(os.path.join(here, 'README.txt')).read()
CHANGES = open(os.path.join(here, 'CHANGES.txt')).read()

requires = [
    'mist.io',
    'beaker',
    'python-memcached',
    'gevent',
    'pymongo',
    'cython',
    'requests',
    'behaving',
    'customerio',
    'pyjwt',
    'nose',
    'passlib',
    'pygithub',
    'watchdog',
    'mixpanel-py',
    'httpagentparser',
    'stripe',
    'websocket-client',
    'python-openid',
    'python-social-auth',
    'oauth2'
]

setup(name='mist.core',
      version='0.9.13',
      description='cloud management web app',
      long_description=README + '\n\n' +  CHANGES,
      classifiers=[
        "Programming Language :: Python",
        "Framework :: Pylons",
        "Topic :: Internet :: WWW/HTTP",
        "Topic :: Internet :: WWW/HTTP :: WSGI :: Application",
        ],
      author='mist.io',
      author_email='info@mist.io',
      url='https://mist.io',
      keywords='web cloud mobile amazon rackspace openstack libcloud',
      packages=find_packages('src'),
      package_dir={'':'src'},
      namespace_packages=['mist'],
      include_package_data=True,
      zip_safe=False,
      install_requires=requires,
      tests_require=requires,
      test_suite="mist.core",
      entry_points={
         'console_scripts': [
            'cacher = mist.core.cache:run',
            'dbinit = mist.core.scripts.helpers:dbinit',
            'dbchange = mist.core.scripts.helpers:dbchange',
            'update_metrics = mist.core.scripts.helpers:update_metrics',
            'update_customer_data = mist.core.scripts.customer_io:update_customer_data',
            'manage_users = mist.core.scripts.manage_users.script:main',
            'gh_exc = mist.core.scripts.gh_exc:main',
            'mixpanel_job = mist.core.scripts.mixpanel_job:main',
            'stream_logs = mist.core.scripts.stream_logs:main',
         ],
        'paste.app_factory': [
            'main = mist.core:main',
         ],
      }
      )
