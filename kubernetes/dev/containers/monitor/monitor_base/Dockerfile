FROM quay.io/coreos/alpine-sh
MAINTAINER mist.io <support@mist.io>

RUN apk update && apk add gcc python python-dev py-pip py-crypto pcre pcre-dev build-base flex automake bison \
    pkgconfig cryptsetup-libs rrdtool perl-dev ca-certificates

RUN apk add uwsgi uwsgi-python

ADD requirements.txt /requirements.txt

RUN pip install -r /requirements.txt
