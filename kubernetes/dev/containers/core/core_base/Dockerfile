FROM quay.io/coreos/alpine-sh
MAINTAINER mist.io <support@mist.io>

RUN apk update && apk add gcc python python-dev py-pip py-crypto pcre pcre-dev libvirt libvirt-dev build-base

RUN pip install libvirt-python==1.2.20

ADD requirements.txt /requirements.txt

RUN pip install -r /requirements.txt
