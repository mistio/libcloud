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

RUN PYTHONPATH=/opt/graphite/lib:/opt/graphite/webapp pip install -r /requirements.txt
