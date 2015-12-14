FROM python:2.7
MAINTAINER mist.io <support@mist.io>

ENV DEBIAN_FRONTEND noninteractive

ENV BRANCH master

RUN apt-get update -y && \
    apt-get install -y python-dev build-essential git erlang erlang-nox libvirt-bin libvirt-dev libpcre3 libpcre3-dev

RUN mkdir /root/.ssh

ADD id_rsa /root/.ssh/id_rsa

RUN chmod 700 /root/.ssh/id_rsa && \
    chown -R root:root /root/.ssh && \
    ssh-keyscan -H github.com > /root/.ssh/known_hosts

RUN git clone git@github.com:mistio/mist.core.git --recursive /mist.core && \
    cd /mist.core && \
    git checkout $BRANCH && \
    git pull && \
    git submodule update

RUN pip install libvirt-python==1.2.20 && \
    pip install -r /mist.core/requirements.txt

RUN apt-get clean && rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

ADD settings.py /mist.core/settings.py