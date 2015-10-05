FROM ubuntu:14.04
MAINTAINER mist.io <support@mist.io>

RUN adduser --system --home /opt/graphite graphite

RUN apt-key adv --keyserver keyserver.ubuntu.com --recv-keys F7B8CEA6056E8E56 && \
    apt-get update && \
    apt-get install -y htop \
                       vim \
                       git \
                       python-pip \
                       python-dev \
                       build-essential && \
    rm -rf /var/lib/apt/lists

ADD requirements.txt /requirements.txt

ENV PYTHONPATH /opt/graphite/lib:/opt/graphite/webapp

RUN pip install -r /requirements.txt

ADD storage-schemas.conf /opt/graphite/conf/storage-schemas.conf

RUN chown -R graphite /opt/graphite
