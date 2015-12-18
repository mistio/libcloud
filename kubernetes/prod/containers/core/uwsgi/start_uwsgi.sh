#!/bin/sh

uwsgi --http-socket 0.0.0.0:80 --paste-logger --ini-paste /uwsgi.ini
