FROM quay.io/mistops/graphite_base
MAINTAINER mist.io <support@mist.io>

ADD requirements.txt /requirements.txt

ENV DJANGO_SETTINGS_MODULE graphite.settings

RUN pip install -r /requirements.txt

ADD local_settings.py /opt/graphite/webapp/graphite/local_settings.py

RUN python /opt/graphite/webapp/graphite/manage.py syncdb --noinput

ADD carbon.conf /opt/graphite/conf/carbon.conf

ADD graphite-web.sh /graphite-web.sh

ADD carbon-cache.sh /carbon-cache.sh
