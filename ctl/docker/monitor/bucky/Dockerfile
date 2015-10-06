FROM mist/monitor_base
MAINTAINER mist.io <support@mist.io>

ADD bucky_conf.py /bucky_conf.py

ADD start_bucky.sh /start_bucky.sh

WORKDIR /mist.monitor/src/bucky

ENTRYPOINT ["bash", "/start_bucky.sh"]
