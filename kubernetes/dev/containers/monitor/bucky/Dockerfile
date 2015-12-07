FROM quay.io/mistops/monitor_base
MAINTAINER mist.io <support@mist.io>

ADD bucky_conf.py /bucky_conf.py

ADD start_bucky.sh /start_bucky.sh

WORKDIR /mist.monitor

ENTRYPOINT ["sh", "/start_bucky.sh"]
