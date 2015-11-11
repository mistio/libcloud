#!/bin/bash

pip install -e /mist.core/src/libcloud && \
pip install -e /mist.core/src/mist.io && \
pip install -e /mist.core

celery worker -A mist.core.tasks -n celery_scripts@localhost -Q scripts -c 100 -P gevent -l INFO