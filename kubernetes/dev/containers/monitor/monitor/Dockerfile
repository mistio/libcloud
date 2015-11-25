FROM quay.io/mistops/monitor_base
MAINTAINER mist.io <support@mist.io>

ADD uwsgi.ini /uwsgi.ini

ADD start_monitor.sh /start_monitor.sh

WORKDIR /mist.monitor

ENTRYPOINT ["sh", "/start_monitor.sh"]
