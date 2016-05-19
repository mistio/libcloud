#!/bin/bash
DJANGO_SETTINGS_MODULE=graphite.settings PYTHONPATH="/srv/graphite/lib:/srv/graphite/webapp" django-admin.py syncdb --noinput
mkdir -p /data/mongodb /data/whisper
touch /data/collectd.passwd
service rabbitmq-server start
service nginx start
export CORE_URI="http://$DOCKERHOST"
export MONITOR_URI="http://$DOCKERHOST/monitor"
export GRAPHITE_URI="http://localhost:9000"
export AUTH_FILE_PATH="/data/collectd.passwd"
export MONGO_URI="localhost:27017"
cd /mist.core
if ! git diff --quiet --exit-code master conf/supervisord.conf; then
    echo "supervisord.conf changed"
    cp conf/supervisord.conf /etc/supervisord.conf
fi
if ! git diff --quiet --exit-code master conf/core-requirements.txt; then
    echo "mist.core requirements.txt changed."
    echo "Running pip install"
    /core.env/bin/pip install -r requirements.txt
fi
cd src/mist.monitor
if ! git diff --quiet --exit-code master setup.py; then
    echo "mist.monitor setup.py changed"
    echo "Running pip install"
    /monitor.env/bin/pip install -e .
fi
cd -
if ! git diff --quiet --exit-code master package.json; then
    echo "package.json changed"
    echo "Running npm install"
    npm install
fi
export BOWER_CHANGED=$(git diff master bower.json)
if ! git diff --quiet --exit-code master bower.json; then
    echo "bower.json changed"
    echo "Running bower install"
    bower install --allow-root
fi
supervisord -c /etc/supervisord.conf
echo "Mist.io launched at http://$DOCKERHOST"
/bin/bash
