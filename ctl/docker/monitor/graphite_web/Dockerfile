FROM mist/graphite_base
MAINTAINER mist.io <support@mist.io>

RUN apt-key adv --keyserver keyserver.ubuntu.com --recv-keys F7B8CEA6056E8E56 && \
    apt-get update && apt-get install -y python-cairo && \
    rm -rf /var/lib/apt/lists

ADD requirements.txt /requirements.txt

ENV DJANGO_SETTINGS_MODULE graphite.settings

RUN pip install -r /requirements.txt

ADD local_settings.py /opt/graphite/webapp/graphite/local_settings.py

RUN python /opt/graphite/webapp/graphite/manage.py syncdb --noinput

ADD start.sh /start.sh

RUN chown -R graphite /opt/graphite

ENTRYPOINT ["bash", "/start.sh"]
