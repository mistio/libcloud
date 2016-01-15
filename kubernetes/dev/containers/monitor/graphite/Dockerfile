FROM debian:jessie
MAINTAINER mist.io <support@mist.io>

ENV DEBIAN_FRONTEND noninteractive

RUN apt-get update && \
    apt-get install -y \
        uwsgi \
        uwsgi-plugin-python \
        graphite-web \
        graphite-carbon && \
    rm -rf /etc/uwsgi/* && \
    rm -rf /var/lib/apt/lists/*

ADD local_settings.py /etc/graphite/local_settings.py

RUN graphite-manage syncdb --noinput

ADD carbon.conf /etc/carbon/carbon.conf

ADD storage-schemas.conf /etc/carbon/storage-schemas.conf

ADD uwsgi.ini /etc/uwsgi/uwsgi.ini

ADD graphite-web.sh /graphite-web.sh

ADD carbon-cache.sh /carbon-cache.sh
