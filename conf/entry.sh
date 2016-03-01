#!/bin/bash
DJANGO_SETTINGS_MODULE=graphite.settings PYTHONPATH="/srv/graphite/lib:/srv/graphite/webapp" django-admin.py syncdb --noinput
service rabbitmq-server start
service nginx start
export CORE_URI="http://$DOCKERHOST"
export MONITOR_URI="http://$DOCKERHOST/monitor"
export GRAPHITE_URI="http://localhost:9000"
export AUTH_FILE_PATH="/data/collectd.passwd"
export MONGO_URI="localhost:27017"
supervisord -c /etc/supervisord.conf
/bin/bash
