#!/bin/bash


uwsgi --uid graphite \
      --master \
      --master-as-root \
      --processes 4 \
      --die-on-term \
      --http-socket 0.0.0.0:80 \
      --module 'django.core.handlers.wsgi:WSGIHandler()' \
      --chdir /opt/graphite/webapp \
      --harakiri 120 \
      --max-requests 50
