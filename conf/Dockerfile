FROM python:2.7
MAINTAINER mist.io <support@mist.io>

ENV DEBIAN_FRONTEND noninteractive

# Add nodejs repos
RUN curl -sL https://deb.nodesource.com/setup_5.x | bash

# Install apt dependencies & clean them up
RUN apt-get update -y && \
    apt-get install -y python-dev build-essential git erlang erlang-nox libvirt-bin libvirt-dev libpcre3 libpcre3-dev && \
    apt-get install -y libffi-dev libssl-dev telnet libcairo2 libcairo2-dev python-cairo pkg-config && \
    apt-get install -y memcached rabbitmq-server mongodb-server nginx && \
    apt-get install -y htop vim less nodejs && \
    npm install -g bower grunt-cli && \
    rm -rf /etc/uwsgi/* && \
    rm -rf /var/lib/apt/lists/* && \
    apt-get clean && rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

# Install Python dev tools
RUN pip install -U pip ipython ipdb supervisor uwsgi libvirt-python==1.2.20

# Configure Github ssh key
RUN mkdir /root/.ssh
ADD id_rsa /root/.ssh/id_rsa
RUN chmod 700 /root/.ssh/id_rsa && \
    chown -R root:root /root/.ssh && \
    ssh-keyscan -H github.com > /root/.ssh/known_hosts

# Get the source, get js deps, minify js & css
RUN git clone git@github.com:mistio/mist.core.git --recursive /mist.core

RUN cd /mist.core && git submodule update && npm install && bower install --allow-root && grunt

# Install Graphite in virtualenv
ADD graphite-requirements.txt /graphite-requirements.txt
RUN pip install -r /graphite-requirements.txt && \
    pip install carbon --install-option="--prefix=/srv/graphite" --install-option="--install-lib=/srv/graphite/lib" && \
    pip install graphite-web --install-option="--prefix=/srv/graphite" --install-option="--install-lib=/srv/graphite/webapp" && \
    pip install whisper
RUN mkdir -p /data/whisper /data/mongodb

# Initialize Graphite
ADD carbon.conf /srv/graphite/conf/carbon.conf
ADD storage-schemas.conf /srv/graphite/conf/storage-schemas.conf
ADD local_settings.py /srv/graphite/webapp/graphite/local_settings.py
RUN DJANGO_SETTINGS_MODULE=graphite.settings PYTHONPATH="/srv/graphite/lib:/srv/graphite/webapp" django-admin.py syncdb --noinput

# Install monitor & bucky in virtualenv
RUN virtualenv monitor.env && \
    /monitor.env/bin/pip install -e /mist.core/src/mist.monitor/src/bucky && \
    /monitor.env/bin/pip install -e /mist.core/src/mist.monitor

# Initialize bucky, monitor & alert
RUN touch /mist.core/src/mist.monitor/conf/collectd.passwd

# Initialize data dir & move conf files
RUN mkdir -p /mist.core/conf
ADD bucky_conf.py /mist.core/conf/bucky_conf.py
ADD carbon.conf /mist.core/conf/carbon.conf
ADD graphite.wsgi /mist.core/conf/graphite.wsgi
ADD uwsgi-monitor.ini /mist.core/conf/uwsgi-monitor.ini
ADD settings.py /mist.core/settings.py
ADD core-requirements.txt /mist.core/requirements.txt

# Install mist.core in virtualenv
RUN virtualenv core.env && \
    /core.env/bin/pip install -r /mist.core/requirements.txt && \
    /core.env/bin/pip install -e /mist.core/src/libcloud && \
    /core.env/bin/pip install -e /mist.core/src/mist.io && \
    /core.env/bin/pip install -e /mist.core ipdb

ADD supervisord.conf /etc/supervisord.conf
ADD nginx.conf /etc/nginx/nginx.conf

EXPOSE 80
EXPOSE 9000
EXPOSE 25826

CMD DJANGO_SETTINGS_MODULE=graphite.settings PYTHONPATH="/srv/graphite/lib:/srv/graphite/webapp" django-admin.py syncdb --noinput && service rabbitmq-server start && service nginx start && supervisord -c /etc/supervisord.conf && /bin/bash
