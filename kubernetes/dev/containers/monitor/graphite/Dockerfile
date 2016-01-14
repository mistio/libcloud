FROM debian:wheezy
MAINTAINER mist.io <support@mist.io>

RUN apt-get update && \
    apt-get install -y python-cairo python-django python-twisted python-django-tagging python-simplejson python-memcache python-pysqlite2 python-support python-pip

RUN pip install whisper

RUN pip install --install-option="--prefix=/opt/graphite" --install-option="--install-lib=/opt/graphite/lib" carbon

RUN pip install --install-option="--prefix=/opt/graphite" --install-option="--install-lib=/opt/graphite/webapp" graphite-web

ADD local_settings.py /opt/graphite/webapp/graphite/local_settings.py

ADD storage-schemas.conf /opt/graphite/conf/storage-schemas.conf

RUN python /opt/graphite/webapp/graphite/manage.py syncdb --noinput

RUN apt-get install -y python-dev && pip install uwsgi

ADD carbon.conf /opt/graphite/conf/carbon.conf

ADD graphite-web.sh /graphite-web.sh

ADD carbon-cache.sh /carbon-cache.sh

ENV DJANGO_SETTINGS_MODULE graphite.settings
