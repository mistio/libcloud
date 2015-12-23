#!/bin/sh

celery worker -A mist.core.tasks -n celery_scripts@localhost -Q scripts -c 100 -P gevent -l INFO
