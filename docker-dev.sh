#!/bin/bash

PREFIX="mistio"
BASEDIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
DATADIR=$BASEDIR/data
NAME=$PREFIX-`basename $BASEDIR`
DOCKERHOST=$(
    ip addr show docker0 | \
        grep inet | \
        awk '{print $2}' | \
        cut -d/ -f1 | \
        grep -E '[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}' | \
        head -n 1
)

echo "Settings" >&2
echo "--------" >&2
echo "BASEDIR:        $BASEDIR" >&2
echo "DATADIR:        $DATADIR" >&2
echo "NAME:           $NAME" >&2
echo "DOCKERHOST:     $DOCKERHOST" >&2
echo >&2

mkdir -p $DATADIR/mongodb 2>/dev/null
touch $DATADIR/collectd.passwd 2>/dev/null

if ! docker ps --format '{{.Names}}' | grep ^$NAME$ >/dev/null 2>&1; then
    if docker ps -a --format '{{.Names}}' | grep ^$NAME$ >/dev/null 2>&1; then
        echo "Docker container $NAME exists but not running, removing." >&2
        docker rm $NAME
        echo >&2
    fi
    for other in `docker ps --format '{{.Names}}' | grep ^$PREFIX-`; do
        echo "Kill docker container $other" >&2
        docker kill $other
        echo >&2
    done
    echo "Starting docker container $NAME." >&2
    echo >&2
    docker run \
        -it \
        --rm \
        --name $NAME \
        -p 80:80 \
        -p 9000:9000 \
        -p 25826:25826/udp \
        -v $BASEDIR:/mist.core \
        -v $DATADIR:/data \
        -e "DOCKERHOST=$DOCKERHOST" \
        gcr.io/mist-ops/fullstack
else
    echo "Docker container $NAME already running, starting shell." >&2
    echo >&2
    docker exec -it $NAME bash
fi
