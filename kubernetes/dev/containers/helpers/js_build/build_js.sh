#!/bin/bash

cd /mist.core && npm install .
./node_modules/bower/bin/bower install --config.interactive=false --allow-root
./node_modules/grunt-cli/bin/grunt --force && ln -fs `pwd`/dist `pwd`/src/mist.io/src/mist/io/static/dist