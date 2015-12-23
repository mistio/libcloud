FROM python:2.7
MAINTAINER mist.io <support@mist.io>

ENV DEBIAN_FRONTEND noninteractive

RUN apt-get update -y && \
    apt-get install -y python-dev build-essential git python-pip libffi-dev libssl-dev

RUN pip install uwsgi

ADD requirements.txt /requirements.txt

RUN pip install -r /requirements.txt

RUN apt-get clean && rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*
