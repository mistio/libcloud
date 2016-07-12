FROM python:2.7
MAINTAINER mist.io <support@mist.io>

ENV DEBIAN_FRONTEND noninteractive

# Install all apt dependencies
RUN curl 'https://wikitech.wikimedia.org/w/index.php?title=APT_repository/Key&action=raw'| apt-key add - && \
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
        libssl-dev \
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
        collectd \
        openssl && \
    apt-get install -y gconf2 \
        zip \
        chromium \
        xvfb && \
    apt-get upgrade -y openssl && \
    apt-get clean && rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

# Get chromedriver and unzip it
RUN wget http://chromedriver.storage.googleapis.com/2.21/chromedriver_linux64.zip &&  \
    unzip chromedriver_linux64.zip && \
    chmod +x chromedriver && \
    rm chromedriver_linux64.zip

# Install npm modules
RUN npm install -g bower grunt-cli gulp

# Install Python dev tools
RUN pip install --upgrade --no-cache-dir \
        pip \
        ipython \
        ipdb \
        supervisor \
        uwsgi

# Install Graphite
ADD graphite-requirements.txt /graphite-requirements.txt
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
ADD carbon.conf /srv/graphite/conf/carbon.conf
ADD storage-schemas.conf /srv/graphite/conf/storage-schemas.conf
ADD local_settings.py /srv/graphite/webapp/graphite/local_settings.py
RUN mkdir -p /data/whisper
RUN DJANGO_SETTINGS_MODULE=graphite.settings \
    PYTHONPATH="/srv/graphite/lib:/srv/graphite/webapp" \
    django-admin.py syncdb --noinput

# Configure Github ssh key
RUN mkdir /root/.ssh
ADD id_rsa /root/.ssh/id_rsa
RUN chmod 700 /root/.ssh/id_rsa && \
    chown -R root:root /root/.ssh && \
    ssh-keyscan -H github.com > /root/.ssh/known_hosts

# Download the source code
RUN git clone --recursive --depth 1 \
        git@github.com:mistio/mist.core.git /mist.core && \
    cd /mist.core && \
    git submodule update --depth 1

# Build ui
RUN cd /mist.core && \
    npm install && \
    bower install --allow-root && \
    grunt

# Install monitor & bucky in virtualenv
RUN virtualenv monitor.env && \
    /monitor.env/bin/pip install --no-cache-dir \
        -e /mist.core/src/mist.monitor/src/bucky && \
    /monitor.env/bin/pip install --no-cache-dir -e /mist.core/src/mist.monitor

# Initialize bucky, monitor & alert
RUN touch /mist.core/src/mist.monitor/conf/collectd.passwd

# Initialize data dir & move conf files
RUN mkdir -p /mist.core/conf
RUN mkdir -p /mist.core/var/mail
ADD bucky_conf.py /mist.core/conf/bucky_conf.py
ADD carbon.conf /mist.core/conf/carbon.conf
ADD graphite.wsgi /mist.core/conf/graphite.wsgi
ADD uwsgi-monitor.ini /mist.core/conf/uwsgi-monitor.ini
ADD core-requirements.txt /mist.core/requirements.txt

# Install mist.core in virtualenv
RUN virtualenv core.env && \
    /core.env/bin/pip install --no-cache-dir libvirt-python==1.2.20 && \
    /core.env/bin/pip install --no-cache-dir \
        -r /mist.core/requirements.txt && \
    /core.env/bin/pip install --no-cache-dir -e /mist.core/src/libcloud && \
    /core.env/bin/pip install --no-cache-dir -e /mist.core/src/mist.io && \
    /core.env/bin/pip install --no-cache-dir -e /mist.core

ADD supervisord.conf /etc/supervisord.conf
ADD nginx.conf /etc/nginx/nginx.conf
ADD uwsgi-debug.sh /uwsgi-debug.sh
ADD entry.sh /entry.sh

ENV PATH=/mist.core/parts/chromedriver/:$PATH
ENV DISPLAY=:1.0

EXPOSE 80
EXPOSE 22
EXPOSE 9000
EXPOSE 25826

CMD /entry.sh
