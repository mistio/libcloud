FROM janeczku/alpine-kubernetes:3.3

RUN apk update && apk upgrade && \
    apk add python-dev py-pip git openssl-dev py-openssl && \
    apk add erlang erlang-dev libvirt libvirt-dev && \
    apk add pcre pcre-dev libffi-dev openssh build-base && \
    apk add uwsgi uwsgi-python perl nodejs libevent libevent-dev && \
    apk add python ca-certificates nginx

RUN pip install --upgrade pip

RUN pip install libvirt-python==1.2.20

RUN mkdir /root/.ssh

ADD id_rsa /root/.ssh/id_rsa

ADD pdles /root/.ssh/pdles

RUN chmod 700 /root/.ssh/id_rsa && \
    chmod 700 /root/.ssh/pdles && \
    chown -R root:root /root/.ssh && \
    ssh-keyscan -H github.com > /root/.ssh/known_hosts && \
    ssh-keyscan -H gitlab.ops.mist.io >> /root/.ssh/known_hosts

RUN GIT_SSH_COMMAND='ssh -i /root/.ssh/pdles' git clone git@gitlab.ops.mist.io:mistio/mist.core.git

WORKDIR /mist.core

RUN git submodule init && \
    git submodule update

RUN rm -rf /var/cache/apk/*
