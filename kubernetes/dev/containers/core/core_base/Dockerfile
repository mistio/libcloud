FROM quay.io/mistops/os_base
MAINTAINER mist.io <support@mist.io>

ENV BRANCH staging

RUN mkdir /root/.ssh

ADD id_rsa /root/.ssh/id_rsa

ADD uwsgi.ini /uwsgi.ini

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

RUN pip install uwsgi==2.0.11.2

RUN pip install -e /mist.core/src/libcloud && \
    pip install -e /mist.core/src/mist.io && \
    pip install -e /mist.core

WORKDIR /mist.core
