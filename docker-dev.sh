#!/bin/bash

set -e

PREFIX="mistio"
BASEDIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
DATADIR=$BASEDIR/data
NAME=$PREFIX-`basename $BASEDIR | tr ._ -`

debug() {
    echo "$@" >&2
}

command_exists() {
    command -v $@ > /dev/null 2>&1
}

fetch() {
    if command_exists curl; then
        local cmd="curl -sSL"
    elif command_exists wget; then
        local cmd="wget -q0-"
    else
        debug "Couldn't find neither curl nor wget."
        return 1
    fi
    debug "Running $cmd $@"
    $cmd $@
}

find_dockerhost() {
    ip addr show docker0 | \
        grep inet | \
        awk '{print $2}' | \
        cut -d/ -f1 | \
        grep -E '[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}' | \
        head -n 1
}

prepare_docker() {
    if ! command_exists docker; then
        debug "Didn't find docker command, will try to install."
        fetch https://get.docker.com/ | sudo sh
    fi
    if ! docker info > /dev/null 2>&1 ; then
        debug "Cannot connect to docker daemon"
        docker info
        return 1
    fi
}

prepare_gcloud() {
    if command_exists gcloud; then
        return
    fi
    debug "GCloud SDK not found, will try to install."
    debug "You should press enter selecting the default choice several times."
    debug "Press enter to continue"
    read
    fetch https://sdk.cloud.google.com | bash
    for prefix in path completion; do
        for shell in bash zsh; do
            path="~/google-cloud-sdk/$prefix.$shell.inc"
            if [ -f "$path" ]; then
                debug "Sourcing file $path"
                source $path
            fi
        done
    done
    gcloud config set project mist-ops
    gcloud auth login
}

show_settings() {
    debug "Settings"
    debug "--------"
    debug "BASEDIR:        $BASEDIR"
    debug "DATADIR:        $DATADIR"
    debug "NAME:           $NAME"
    debug "DOCKERHOST:     `find_dockerhost`"
    debug
}

show_settings
prepare_docker

if ! docker ps --format '{{.Names}}' | grep ^$NAME$ >/dev/null 2>&1; then

    if docker ps -a --format '{{.Names}}' | grep ^$NAME$ >/dev/null 2>&1; then
        debug "Docker container $NAME exists but not running, removing."
        docker rm $NAME
        debug
    fi

    for other in `docker ps --format '{{.Names}}' | grep ^$PREFIX-`; do
        debug "Kill docker container $other"
        docker kill $other
        debug
    done

    prepare_gcloud
    debug "Authenticating to google docker registry..."
    gcloud docker -a
    debug
    debug "Pulling latest docker image..."
    docker pull gcr.io/mist-ops/fullstack
    debug

    debug "Starting docker container $NAME."
    debug
    docker run \
        -it \
        --rm \
        --name $NAME \
        --hostname $NAME \
        -p 80:80 \
        -p 9000:9000 \
        -p 25826:25826/udp \
        -v $BASEDIR:/mist.core \
        -v $DATADIR:/data \
        -e "DOCKERHOST=`find_dockerhost`" \
        gcr.io/mist-ops/fullstack

else

    debug "Docker container $NAME already running, starting shell."
    debug
    docker exec -it $NAME bash

fi
