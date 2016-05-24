#!/bin/bash

function main() {
    set -e

    if [ `uname` == 'Darwin' ]; then
        prepare_docker_osx
        uri_parser $DOCKER_HOST  || { echo "Malformed DOCKER_HOST URI!"; exit 1; }
        DOCKER_IP=`docker-machine ip default`
        DOCKER_PORT=$uri_port
        BASEDIR="/mist.core"
        DATADIR="/mnt/sda1/data"
    else
        prepare_docker_linux
        DOCKER_IP=`find_dockerhost`
        DOCKER_PORT=2375
        BASEDIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
        DATADIR=$BASEDIR/data
    fi

    if [ -n "$DOCKER_CERT_PATH" ]; then
       DOCKER_TLS_KEY="`cat $DOCKER_CERT_PATH/key.pem`"
       DOCKER_TLS_CERT="`cat $DOCKER_CERT_PATH/cert.pem`"
       DOCKER_TLS_CA="`cat $DOCKER_CERT_PATH/ca.pem`"
    fi

    PREFIX="mistio"

    NAME=$PREFIX-`basename $BASEDIR | tr ._ -`
    SSH_KEY="`get_ssh_key`"
    show_settings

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
            -p 2222:22 \
            -v $BASEDIR:/mist.core \
            -v $DATADIR:/data \
            -e "DOCKER_IP=$DOCKER_IP" \
            -e "DOCKER_PORT=$DOCKER_PORT" \
            -e "DOCKER_TLS_KEY=$DOCKER_TLS_KEY" \
            -e "DOCKER_TLS_CERT=$DOCKER_TLS_CERT" \
            -e "DOCKER_TLS_CA=$DOCKER_TLS_CA" \
            -e "SSH_KEY=$SSH_KEY" \
            gcr.io/mist-ops/fullstack

    else

        debug "Docker container $NAME already running, starting shell."
        debug
        docker exec -it $NAME bash

    fi
}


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


prepare_docker_linux() {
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


prepare_docker_osx() {
    eval $(docker-machine env default)
    docker exec -it mistio_fullstack bash 2> /dev/null  && exit
    brew install docker docker-machine docker-machine-driver-xhyve
    sudo chown root:wheel $(brew --prefix)/opt/docker-machine-driver-xhyve/bin/docker-machine-driver-xhyve
    sudo chmod u+s $(brew --prefix)/opt/docker-machine-driver-xhyve/bin/docker-machine-driver-xhyve
    docker-machine inspect default > /dev/null || docker-machine create -d xhyve --xhyve-cpu-count=2 --xhyve-memory-size=3072 --xhyve-disk-size=40000 --xhyve-experimental-nfs-share default
    docker-machine ssh default uptime || docker-machine start default
    SRC=`pwd`
    GATEWAY=`docker-machine ssh default 'route -n|grep "UG"|grep -v "UGH"|cut -f 10 -d " "'`
    SUBNET=`echo $GATEWAY|rev|sed s/1/0/|rev`
    grep -v $SRC /etc/exports > exports
    echo $SRC -network $SUBNET -mask 255.255.255.0 -alldirs -mapall=501:20 >> exports
    sudo mv exports /etc/exports && sudo nfsd restart
    docker-machine ssh default sudo /usr/local/etc/init.d/nfs-client restart
    docker-machine ssh default sudo mkdir -p /mist.core /mnt/sda1/data/mongodb /mnt/sda1/data/whisper
    docker-machine ssh default sudo mount $GATEWAY:$SRC /mist.core
    docker-machine ssh default sudo ntpclient -s -h pool.ntp.org
    eval $(docker-machine env default)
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
    debug "DOCKERHOST:     $DOCKER_IP"
    debug "DOCKERPORT:     $DOCKER_PORT"
    debug
}


function get_ssh_key() {
    if [ ! -f fullstack_ssh_key ]; then
        ssh-keygen -t rsa -b 4096 -f fullstack_ssh_key -P '' > /dev/null
    fi
    cat fullstack_ssh_key
}


#
# URI parsing function
#
# The function creates global variables with the parsed results.
# It returns 0 if parsing was successful or non-zero otherwise.
#
# [schema://][user[:password]@]host[:port][/path][?[arg1=val1]...][#fragment]
#
function uri_parser() {
    # uri capture
    uri="$@"

    # safe escaping
    uri="${uri//\`/%60}"
    uri="${uri//\"/%22}"

    # top level parsing
    pattern='^(([a-z]{3,5})://)?((([^:\/]+)(:([^@\/]*))?@)?([^:\/?]+)(:([0-9]+))?)(\/[^?]*)?(\?[^#]*)?(#.*)?$'
    [[ "$uri" =~ $pattern ]] || return 1;

    # component extraction
    uri=${BASH_REMATCH[0]}
    uri_schema=${BASH_REMATCH[2]}
    uri_address=${BASH_REMATCH[3]}
    uri_user=${BASH_REMATCH[5]}
    uri_password=${BASH_REMATCH[7]}
    uri_host=${BASH_REMATCH[8]}
    uri_port=${BASH_REMATCH[10]}
    uri_path=${BASH_REMATCH[11]}
    uri_query=${BASH_REMATCH[12]}
    uri_fragment=${BASH_REMATCH[13]}

    # path parsing
    count=0
    path="$uri_path"
    pattern='^/+([^/]+)'
    while [[ $path =~ $pattern ]]; do
        eval "uri_parts[$count]=\"${BASH_REMATCH[1]}\""
        path="${path:${#BASH_REMATCH[0]}}"
        let count++
    done

    # query parsing
    count=0
    query="$uri_query"
    pattern='^[?&]+([^= ]+)(=([^&]*))?'
    while [[ $query =~ $pattern ]]; do
        eval "uri_args[$count]=\"${BASH_REMATCH[1]}\""
        eval "uri_arg_${BASH_REMATCH[1]}=\"${BASH_REMATCH[3]}\""
        query="${query:${#BASH_REMATCH[0]}}"
        let count++
    done

    # return success
    return 0
}

main
