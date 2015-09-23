#!/bin/bash

pip install -e /mist.monitor

/usr/local/bin/uwsgi --paste-logger --ini-paste /production.ini
