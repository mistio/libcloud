FROM python:2.7
MAINTAINER mist.io <support@mist.io>

ENV DEBIAN_FRONTEND noninteractive

ENV BRANCH staging

RUN apt-get update -y && \
    apt-get install -y python-dev build-essential git erlang erlang-nox libvirt-bin libvirt-dev libpcre3 libpcre3-dev && \
    apt-get install libffi-dev libssl-dev

RUN apt-get install telnet

RUN apt-get clean && rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*
