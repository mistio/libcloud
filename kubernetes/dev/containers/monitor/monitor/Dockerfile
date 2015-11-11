FROM mist/monitor_base
MAINTAINER mist.io <support@mist.io>

ADD uwsgi.ini /uwsgi.ini

ADD start_monitor.sh /start_monitor.sh

RUN pip install uwsgi

WORKDIR /mist.monitor

ENTRYPOINT ["bash", "/start_monitor.sh"]
