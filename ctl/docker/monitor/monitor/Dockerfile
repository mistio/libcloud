FROM mist/monitor_base
MAINTAINER mist.io <support@mist.io>

RUN pip install uWSGI==2.0.10

ADD start-monitor.sh /start-monitor.sh

ADD production.ini /production.ini

EXPOSE 6545

WORKDIR /mist.monitor

ENTRYPOINT ["bash", "/start-monitor.sh"]
