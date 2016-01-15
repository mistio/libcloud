#!/bin/bash

chown _graphite:_graphite /var/lib/graphite/graphite.db
graphite-build-search-index
uwsgi --ini /etc/uwsgi/uwsgi.ini
