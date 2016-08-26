FROM gcr.io/mist-ops/alpine:3.3

ARG branch=staging

ENV BRANCH=$branch

WORKDIR /mist.core

RUN apk update && apk add iputils

RUN GIT_SSH_COMMAND='ssh -i /root/.ssh/pdles' git fetch -p && \
    GIT_SSH_COMMAND='ssh -i /root/.ssh/pdles' git checkout $BRANCH && \
    GIT_SSH_COMMAND='ssh -i /root/.ssh/pdles' git pull

RUN git submodule init && \
    git submodule update

ADD uwsgi.ini /uwsgi.ini

ADD settings.prod /mist.core/settings.py

WORKDIR /mist.core

RUN npm install

RUN node ./node_modules/bower/bin/bower install --config.interactive=false --allow-root

RUN node ./node_modules/grunt-cli/bin/grunt all && ln -fs `pwd`/dist `pwd`/src/mist.io/src/mist/io/static/dist

RUN pip install -e /mist.core/src/libcloud && \
    pip install -e /mist.core/src/mist.io && \
    pip install -e /mist.core

ADD packet.net.crt /usr/local/share/ca-certificates/packet.net.crt

RUN mkdir -p /etc/ssl/certs/ && update-ca-certificates --fresh && \
    rm -rf /var/cache/apk/*
