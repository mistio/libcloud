#!/bin/sh
if [ `uname` == 'Darwin' ]; then
  ./init-docker-osx.sh
else
  ./docker-dev.sh
fi
