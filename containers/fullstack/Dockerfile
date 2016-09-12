FROM python:2.7
MAINTAINER mist.io <support@mist.io>

ENV DEBIAN_FRONTEND noninteractive

# Install all apt dependencies
RUN sed --in-place 's/httpredir.debian.org/debian.noc.ntua.gr/' /etc/apt/sources.list && \
    curl 'https://wikitech.wikimedia.org/w/index.php?title=APT_repository/Key&action=raw'| apt-key add - && \
    echo 'deb http://apt.wikimedia.org/wikimedia jessie-wikimedia main experimental backports' >> /etc/apt/sources.list && \
    curl -sL https://deb.nodesource.com/setup_5.x | bash && \
    apt-get update && \
    apt-get upgrade -y && \
    apt-get install -y \
        python-dev \
        build-essential \
        nodejs \
        erlang \
        erlang-nox \
        libvirt-bin \
        libvirt-dev \
        libpcre3 \
        libpcre3-dev \
        libffi-dev \
        libcairo2 \
        libcairo2-dev \
        python-cairo \
        pkg-config && \
    apt-get install -y \
        nginx \
        memcached \
        rabbitmq-server \
        mongodb-server && \
    apt-get install -y \
        git \
        vim \
        ssh \
        less \
        htop \
        telnet \
        multitail \
        zsh \
        openssh-server \
        collectd && \
    apt-get install -y gconf2 \
        zip \
        chromium \
        xvfb && \
    apt-get install --upgrade -y openssl && \
    apt-get remove --purge -y libssl-dev

# Get chromedriver and unzip it
RUN wget http://chromedriver.storage.googleapis.com/2.21/chromedriver_linux64.zip &&  \
    unzip chromedriver_linux64.zip && \
    chmod +x chromedriver && \
    rm chromedriver_linux64.zip

# Install npm modules
RUN npm install -g bower grunt-cli gulp

# Install Python dev tools
RUN pip install --upgrade --no-cache-dir \
        setuptools==25.1.3 \
        ipython \
        ipdb \
        supervisor \
        uwsgi

# Install Graphite
ADD containers/fullstack/graphite-requirements.txt /graphite-requirements.txt
RUN pip install --no-cache-dir -r /graphite-requirements.txt && \
    pip install \
        --no-cache-dir \
        --install-option="--prefix=/srv/graphite" \
        --install-option="--install-lib=/srv/graphite/lib" \
        carbon && \
    pip install \
        --no-cache-dir \
        --install-option="--prefix=/srv/graphite" \
        --install-option="--install-lib=/srv/graphite/webapp" \
        graphite-web && \
    pip --no-cache-dir install whisper
ADD containers/fullstack/carbon.conf /srv/graphite/conf/carbon.conf
ADD containers/fullstack/storage-schemas.conf /srv/graphite/conf/storage-schemas.conf
ADD containers/fullstack/local_settings.py /srv/graphite/webapp/graphite/local_settings.py

RUN mkdir -p /data/whisper /data/mongodb /mist.core/var/mail

RUN DJANGO_SETTINGS_MODULE=graphite.settings \
    PYTHONPATH="/srv/graphite/lib:/srv/graphite/webapp" \
    django-admin.py syncdb --noinput

# Get the current directory and put it inside the container
ADD . /mist.core

# Build ui
RUN cd /mist.core && \
    npm install && \
    bower install --allow-root && \
    grunt

RUN apt-get install -y libssl-dev  && \
    apt-get clean && rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

# Install monitor & bucky in virtualenv
RUN virtualenv monitor.env && \
    /monitor.env/bin/pip install --no-cache-dir \
        -e /mist.core/src/mist.monitor/src/bucky && \
    /monitor.env/bin/pip install --no-cache-dir -e /mist.core/src/mist.monitor

# Initialize bucky, monitor & alert
RUN touch /mist.core/src/mist.monitor/conf/collectd.passwd

# Initialize data dir & move conf files
ADD containers/fullstack/bucky_conf.py /mist.core/conf/bucky_conf.py
ADD containers/fullstack/carbon.conf /mist.core/conf/carbon.conf
ADD containers/fullstack/graphite.wsgi /mist.core/conf/graphite.wsgi
ADD containers/fullstack/uwsgi-monitor.ini /mist.core/conf/uwsgi-monitor.ini
ADD containers/fullstack/core-requirements.txt /mist.core/requirements.txt

# Install mist.core in virtualenv
RUN virtualenv core.env && \
    /core.env/bin/pip install --no-cache-dir libvirt-python==1.2.20 && \
    /core.env/bin/pip install --no-cache-dir -e /mist.core/src/libcloud && \
    /core.env/bin/pip install --no-cache-dir -e /mist.core/src/mist.io && \
    /core.env/bin/pip install --no-cache-dir -e /mist.core/tests && \
    /core.env/bin/pip install --no-cache-dir -e /mist.core

ADD containers/fullstack/supervisord.conf /etc/supervisord.conf
ADD containers/fullstack/nginx.conf /etc/nginx/nginx.conf
ADD containers/fullstack/uwsgi-debug.sh /uwsgi-debug.sh
ADD containers/fullstack/entry.sh /entry.sh

ENV PATH=/mist.core/parts/chromedriver/:$PATH
ENV DISPLAY=:1.0

ADD containers/fullstack/packet.net.crt /usr/local/share/ca-certificates/packet.net.crt
RUN update-ca-certificates

EXPOSE 80
EXPOSE 22
EXPOSE 9000
EXPOSE 25826

CMD /entry.sh
