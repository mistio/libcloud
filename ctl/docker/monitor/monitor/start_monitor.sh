#!/bin/bash

pip install -e .

/usr/local/bin/uwsgi --http-socket 0.0.0.0:80 --paste-logger --ini-paste /uwsgi.ini
