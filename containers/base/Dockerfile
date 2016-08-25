FROM janeczku/alpine-kubernetes:3.3

RUN apk update && apk upgrade && \
    apk add python-dev py-pip git openssl-dev py-openssl && \
    apk add erlang erlang-dev libvirt libvirt-dev && \
    apk add pcre pcre-dev libffi-dev openssh build-base && \
    apk add uwsgi uwsgi-python perl nodejs libevent libevent-dev && \
    apk add python ca-certificates nginx

ENV BRANCH master

RUN mkdir /root/.ssh

ADD id_rsa /root/.ssh/id_rsa

RUN chmod 700 /root/.ssh/id_rsa && \
    chown -R root:root /root/.ssh && \
    ssh-keyscan -H github.com > /root/.ssh/known_hosts

RUN pip install --upgrade pip

RUN git clone git@github.com:mistio/mist.core.git --recursive /mist.core && \
    cd /mist.core && \
    git checkout $BRANCH && \
    git pull && \
    git submodule update

RUN pip install libvirt-python==1.2.20 && \
    pip install -r /mist.core/requirements.txt

ADD uwsgi.ini /uwsgi.ini

ADD settings.prod /mist.core/settings.py

# Nginx conf
RUN mkdir /mist
ADD mist.ssl.crt /mist/ssl.crt
ADD mist.ssl.key /mist/ssl.key

COPY nginx.conf /etc/nginx/nginx.conf
COPY uwsgi_params /etc/nginx/uwsgi_params

WORKDIR /mist.core

RUN npm install .

RUN node ./node_modules/bower/bin/bower install --config.interactive=false --allow-root

RUN node ./node_modules/grunt-cli/bin/grunt --force && ln -fs `pwd`/dist `pwd`/src/mist.io/src/mist/io/static/dist

RUN pip install -e /mist.core/src/libcloud && \
    pip install -e /mist.core/src/mist.io && \
    pip install -e /mist.core/

ADD containers/fullstack/packet.net.crt /usr/local/share/ca-certificates/packet.net.crt

RUN mkdir -p /etc/ssl/certs/ && update-ca-certificates --fresh && \
    rm -rf /var/cache/apk/*
