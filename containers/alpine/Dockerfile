FROM janeczku/alpine-kubernetes:3.3

RUN apk update && apk upgrade && \
    apk add python-dev py-pip git openssl-dev py-openssl && \
    apk add erlang erlang-dev libvirt libvirt-dev && \
    apk add pcre pcre-dev libffi-dev openssh build-base && \
    apk add uwsgi uwsgi-python perl nodejs libevent libevent-dev && \
    apk add python ca-certificates nginx

RUN pip install --upgrade pip

RUN pip install libvirt-python==1.2.20

RUN rm -rf /var/cache/apk/*
