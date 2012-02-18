Deployment
==========

To start mist.core first have to do bring online the database and caching. These are controled by supervisor. To start supervisor run::

    ./bin/supervisord

The first time you run mist.core, you'll need to populate it's database with some initial values. To do that, run::

    ./bin/dbinit

Mist.core comes with two web servers, gunicorn for production environments and waitress for development. To bring mist.core up with gunicorn do::

    ./bin/....

To bring it up with waitress do::

    ./bin/pserve development.ini --reload

This way, whenever there are changes in python code and templates the server   will automatically reload to show the new version. Changes in css and javascript don't need a restart to show up. For the moment this only works for changes in mist.core and not in mist.io. For the latter case you'll need to manually restart the server, with CTRL+C and then the last command, for changes to take effect.  

To shutdown supervisor do::

    ./bin/supervisorctl shutdown

To visit the service, launch your browser and go to http://127.0.0.1:6543 were you should see the landing page. Login as we@email.com.
