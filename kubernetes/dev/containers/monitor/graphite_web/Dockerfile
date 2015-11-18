FROM quay.io/mistops/graphite_base
MAINTAINER mist.io <support@mist.io>

RUN apk add py-cairo git tzdata

ADD requirements.txt /requirements.txt

ENV DJANGO_SETTINGS_MODULE graphite.settings

RUN pip install -r /requirements.txt

ADD local_settings.py /opt/graphite/webapp/graphite/local_settings.py

RUN python /opt/graphite/webapp/graphite/manage.py syncdb --noinput

ADD start.sh /start.sh

ENTRYPOINT ["sh", "/start.sh"]
