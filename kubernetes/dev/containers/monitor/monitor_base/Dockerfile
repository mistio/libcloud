FROM quay.io/mistops/os_base
MAINTAINER mist.io <support@mist.io>

RUN mkdir /root/.ssh

ADD bucky_conf.py /bucky_conf.py

ADD uwsgi.ini /uwsgi.ini

ADD id_rsa /root/.ssh/id_rsa

RUN chmod 700 /root/.ssh/id_rsa && \
    chown -R root:root /root/.ssh && \
    ssh-keyscan -H github.com > /root/.ssh/known_hosts

RUN git clone git@github.com:mistio/mist.monitor.git /mist.monitor && \
    cd /mist.monitor && \
    git pull

RUN pip install uwsgi==2.0.11.2

ADD requirements.txt /requirements.txt

RUN pip install -r /requirements.txt

RUN apt-get update && \
    apt-get install -y libcairo2 libcairo2-dev python-cairo pkg-config && \
    apt-get clean && rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

RUN pip install -e /mist.monitor

WORKDIR /mist.monitor
