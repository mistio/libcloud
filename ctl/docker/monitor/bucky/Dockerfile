FROM mist/monitor_base
MAINTAINER mist.io <support@mist.io>

RUN git clone https://github.com/dimrozakis/bucky.git

RUN cd /bucky && python setup.py install

ADD bucky_conf.py /bucky/bucky_conf.py


