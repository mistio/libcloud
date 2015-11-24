#!/bin/sh

pip install -e .

uwsgi --plugin /usr/lib/uwsgi/python_plugin.so --http-socket 0.0.0.0:80 --paste-logger --ini-paste /uwsgi.ini
