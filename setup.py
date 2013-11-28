import os

from setuptools import setup, find_packages

here = os.path.abspath(os.path.dirname(__file__))
README = open(os.path.join(here, 'README.txt')).read()
CHANGES = open(os.path.join(here, 'CHANGES.txt')).read()

requires = ['mist.io', 'beaker', 'python-memcached', 'gevent',
            'pymongo', 'cython', 'pyramid_mailer', 'requests',
            'behaving', 'customerio','pyjwt', 'nose']

setup(name='mist.core',
      version='0.9.12',
      description='cloud management web app',
      long_description=README + '\n\n' +  CHANGES,
      classifiers=[
        "Programming Language :: Python",
        "Framework :: Pylons",
        "Topic :: Internet :: WWW/HTTP",
        "Topic :: Internet :: WWW/HTTP :: WSGI :: Application",
        ],
      author='unweb.me',
      author_email='info@unweb.me',
      url='https://mist.io',
      keywords='web cloud mobile amazon rackspace openstack libcloud',
      packages=find_packages('src'),
      package_dir = {'':'src'},
      namespace_packages=['mist'],
      include_package_data=True,
      zip_safe=False,
      install_requires=requires,
      tests_require=requires,
      test_suite="mist.core",
      entry_points={
         'console_scripts': [
            'cacher = mist.core.cache:run',
            'dbinit = mist.core:dbinit',
            'dbchange = mist.core:dbchange',
            'update_metrics = mist.core:update_metrics',
            'update_customer_data = mist.core:update_customer_data'
         ],
        'paste.app_factory': [
            'main = mist.core:main',
         ],
      }
      )
