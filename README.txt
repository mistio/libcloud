About
=====

mist.core is the heart of the mist.io service.

Docker Fullstack Development Installation
=========================================

Start by installing gcloud, which you'll use to authenticate to the Google
Container Registry using your mist.io email.

    curl https://sdk.cloud.google.com | bash && exec -l $SHELL
    gcloud config set project mist-ops
    gcloud auth login

Next step is to install Docker. If you're running OS X that will be taken care
automatically using brew. Then continue with the init script:

    ./init.sh

On OS X this will create a Docker host VM using xhyve, with 3GB RAM & 40 GB
disk. It will also mount your current working mist.core source directory to the
Docker VM using NFS at /mist.core and thenrun a fullstack mist.io container.

On Linux it will just launch a fullstack mist.io container on your existing
Docker host and will mount the current working mist.core source directory at
/mist.core inside the container.

The process might take some time as it will have to pull the 2GB fullstack
image from gcr.io. Subsequent executions will only pull the image updates.

If a fullstack mist container is already running from the same working
mist.core checkout, then the init.sh script will simply attach you to that
container starting a new bash session.

Verify that all services are running using supervisor:

    root@bc310722a343:/# supervisorctl status
    alert                            RUNNING   pid 1057, uptime 0:00:09
    beat                             RUNNING   pid 1056, uptime 0:00:09
    bucky                            RUNNING   pid 1054, uptime 0:00:09
    carbon                           RUNNING   pid 1050, uptime 0:00:09
    celery                           RUNNING   pid 1047, uptime 0:00:09
    graphite-web                     RUNNING   pid 1051, uptime 0:00:09
    hub-shell                        RUNNING   pid 1044, uptime 0:00:09
    memcache                         RUNNING   pid 1038, uptime 0:00:09
    mockmailer                       RUNNING   pid 1053, uptime 0:00:09
    mongodb                          RUNNING   pid 1037, uptime 0:00:09
    sockjs                           RUNNING   pid 1048, uptime 0:00:09
    uwsgi-core                       RUNNING   pid 1049, uptime 0:00:09
    uwsgi-monitor                    RUNNING   pid 1052, uptime 0:00:09


Installation with buildout (deprecated)
=======================================

Mist.core is written in Python. Currently it is tested and developed using
Python 2.6 and 2.7. The only system wide requirements are Python, Python header
files and some basic build tools. Git is used for revision control. Every other
dependency is build automatically via zc.buildout. Although we use zc.buildout
it is recommended to install mist.core in a virtualenv to avoid conflicts with
eggs in the system's Python.

To install the basic requirements in a Debian based distro do:

    sudo aptitude install python-dev build-essential git erlang libpcre3 libpcre3-dev

If you wish to install it in a virtual environment you'll also need:

    sudo aptitude install python-virtualenv

In MacOSX you have to install Xcode and its command line tools.
For virtualenv you simply run:

    sudo easy_install virtualenv

In MacOSX there might be some problems with certificates resulting to mist.io
getting 404 errors from server side. To solve the issue donwlad a pem from
http://curl.haxx.se/docs/caextract.html rename it to curl-ca-bundle.crt and save
it to opt/local/share/curl/

Supposing you have all the above then clone mist.core and run buildout with:

    git clone gitosis@git.unweb.me:mist.core.git
    cd mist.core
    virtualenv --no-site-packages .
    ./bin/pip install python-social-auth ansible
    mkdir downloads
    ./bin/python bootstrap.py
    ./bin/buildout -v
    cp settings.py.dist settings.py


Deployment
==========

To start mist.core first have to do bring online the database and caching.
These are controled by supervisor. To start them run:

    ./bin/supervisord

Check that everything is running ok with:

    ./bin/supervisorctl status

This should return something like this:

    cacher                           RUNNING    pid 1044, uptime 0:25:33
    uwsgi                            RUNNING    pid 1045, uptime 0:25:33
    memcache                         RUNNING    pid 1046, uptime 0:25:33
    mongodb                          RUNNING    pid 1047, uptime 0:25:33

For more info on supervisor check out http://supervisord.org/

The first time you run mist.core, you'll need to populate it's database with
some initial values so you can enable login for a test user. To do that, run:

    ./bin/dbinit

Check out the code in src/mist/core/__init__.py for the email set. The password
is in src/mist/core/views.py, function login().

Mist.core comes with two web servers, uwsgi for production environments and
paster for development. By default, when you start supervisord it brings online
the production version. To go into development mode you have to stop uwsgi
and start paster in the foreground. To do that:

    ./bin/supervisorctl stop uwsgi
    ./bin/paster serve development.ini --reload

With the --reload flag, whenever there are changes in Python code and templates
the server will automatically restart to load the new version. Changes in css
and javascript don't need a restart to show up. For the moment this only works
for changes in mist.core and not in mist.io. For the latter case you'll need to
manually stop paster with CTRL+C and then restart it.

To visit the service, point your browser and to http://127.0.0.1:6543 were you
should see the landing page. Login with the credentials mentiond above.

To completely shutdown everything run the command:

    ./bin/supervisorctl shutdown


Kubernetes Development Installation
===================================
Make sure you have VirtualBox and Vagrant installed.

To work with the submodules:

    cd mist.core
    git submodule init
    git submodule update


To initialize the environment for dev:

    cd mist.core
    ./mistctl init

IMPORTANT: This process is still not fully automated and takes a lot of time. What is done actually is that we download
the coreos-image, we download the kubernetes docker images etc etc. We also download the mist/core_base image which gets
imported from the other images.

We have a serious conflict now, when trying to download and initialize all the mist pods for the first time. The solution
for now is to wait for the mist/core_base image to be downloaded. To see that we can ssh into the machine and see that
the image is downloaded:

    ./mistctl vagrant ssh
    docker images
    <we should see the mist/core_base image, otherwise we wait :) )

When the mist/core_base image is downloaded, we can then proceed with deploying our kubernetes pods. This can be done in 2 steps.
For the core application we do:

    ./kubectl create -f ctl/kubernetes/core/

And once again we wait. We can see the state of the pods with:

    ./kubectl get pods

To restart a service we can do (as we did with supervisor):

    ./mistctl restart uwsgi
    ./mistctl restart celery
    ...
    ...
    ..
    ./mistctl restart all

Furthermore, to see the logs of a container:

    ./kubectl get pods
    ./kubectl logs -f <pod-id>

For mist.monitor:
    ./kubectl create -f ctl/kubernetes/monitor/

(mist.monitor still needs some love however, as it is not supported by mistctl etc.) 

