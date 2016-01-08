FROM quay.io/mistops/monitor_base
MAINTAINER mist.io <support@mist.io>

RUN pip install Twisted==11.1.0

ADD requirements.txt /requirements.txt

ENV DJANGO_SETTINGS_MODULE graphite.settings

ENV PYTHONPATH /opt/graphite/lib:/opt/graphite/webapp

RUN pip install -r /requirements.txt

ADD local_settings.py /opt/graphite/webapp/graphite/local_settings.py

ADD storage-schemas.conf /opt/graphite/conf/storage-schemas.conf

RUN python /opt/graphite/webapp/graphite/manage.py syncdb --noinput

RUN pip install whisper && \
    pip install carbon --install-option="--prefix=/opt/graphite" --install-option="--install-lib=/opt/graphite/lib"

ADD carbon.conf /opt/graphite/conf/carbon.conf

ADD graphite-web.sh /graphite-web.sh

ADD carbon-cache.sh /carbon-cache.sh
