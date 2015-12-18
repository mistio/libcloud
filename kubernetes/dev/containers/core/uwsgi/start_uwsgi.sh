#!/bin/sh

pip install -e /mist.core/src/libcloud
pip install -e /mist.core/src/mist.io
pip install -e /mist.core

uwsgi --http-socket 0.0.0.0:80 --paste-logger --ini-paste /uwsgi.ini
