#!/bin/sh

DJANGO_SETTINGS_MODULE=graphite.settings PYTHONPATH="/srv/graphite/lib:/srv/graphite/webapp" django-admin.py syncdb --noinput

mkdir -p /data/mongodb /data/whisper
touch /data/collectd.passwd

service rabbitmq-server start
service nginx start

export CORE_URI="http://$DOCKER_IP"
export MONITOR_URI="http://$DOCKER_IP/monitor"
export GRAPHITE_URI="http://localhost:9000"
export AUTH_FILE_PATH="/data/collectd.passwd"
export MONGO_URI="localhost:27017"
export DOCKER_IP=$DOCKER_IP
export DOCKER_PORT=$DOCKER_PORT
export DOCKER_TLS_KEY=$DOCKER_TLS_KEY
export DOCKER_TLS_CERT=$DOCKER_TLS_CERT
export DOCKER_TLS_CA=$DOCKER_TLS_CA

cp /builds/mistio/mist.core/containers/fullstack/supervisord.conf.gitlab /etc/supervisord.conf
cd /builds/mistio/mist.core

if ! git diff --quiet --exit-code master containers/fullstack/core-requirements.txt; then
    echo "mist.core requirements.txt changed."
    echo "Running pip install"
    /core.env/bin/pip install -r ./requirements.txt
fi
if ! git diff --quiet --exit-code master package.json; then
    echo "package.json changed"
    echo "Running npm install"
    npm install
fi
if ! git diff --quiet --exit-code master bower.json; then
    echo "bower.json changed"
    echo "Running bower install"
    bower install --allow-root
fi

cd -

Xvfb :1 -screen 0 1024x768x24 > /dev/null 2>&1 &

/core.env/bin/pip install -e /builds/mistio/mist.core
/monitor.env/bin/pip install -e /builds/mistio/mist.core/src/mist.monitor

supervisord -c /etc/supervisord.conf

echo "Mist.io launched at http://$DOCKER_IP"
if [ "$INTERACTIVE" -eq 1 ]; then
    echo "$SSH_KEY" > fullstack_ssh_key
    chmod 600 fullstack_ssh_key
    SSH_PUB_KEY=`ssh-keygen -f fullstack_ssh_key -y`
    echo $SSH_PUB_KEY > /root/.ssh/authorized_keys
    /etc/init.d/ssh start
    /core.env/bin/dbinit
    /bin/bash
fi
