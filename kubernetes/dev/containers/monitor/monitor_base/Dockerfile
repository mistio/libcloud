FROM ubuntu:14.04
MAINTAINER mist.io <support@mist.io>

RUN apt-key adv --keyserver keyserver.ubuntu.com --recv-keys F7B8CEA6056E8E56 && \
    apt-get update && \
    apt-get install -y htop \
                       vim \
                       git \
                       python-dev \
                       build-essential \
                       python-virtualenv \
                       flex \
                       automake \
                       bison \
                       autoconf \
                       libtool \
                       pkg-config \
                       libgcrypt11-dev \
                       libperl-dev \
                       librrd-dev && \
    apt-get remove -y python-pip \
                      python-requests \
                      python-six && \
    rm -rf /var/lib/apt/lists && \
    easy_install pip

RUN pip install setuptools==3.3

ADD requirements.txt /requirements.txt

RUN pip install -r /requirements.txt
