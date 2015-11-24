FROM quay.io/mistops/monitor_base
MAINTAINER mist.io <support@mist.io>

ADD start-alert.sh /start-alert.sh

WORKDIR /mist.monitor

ENTRYPOINT ["sh", "/start-alert.sh"]
