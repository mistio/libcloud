FROM ubuntu:14.04
MAINTAINER mist.io <support@mist.io>

# Install general packages
RUN apt-key adv --keyserver keyserver.ubuntu.com --recv-keys F7B8CEA6056E8E56 && \
    apt-get update && \
    apt-get install -y htop vim git

# Install packages necessary for monitor services
RUN apt-get install -y python-dev build-essential python-pip

RUN apt-get install -y libffi-dev libssl-dev

RUN pip install ipython python-etcd
