FROM mist/core_base
MAINTAINER mist.io <support@mist.io>

ADD uwsgi.ini /uwsgi.ini

ADD start_uwsgi.sh /start_uwsgi.sh

RUN pip install uwsgi

WORKDIR /mist.core

ENTRYPOINT ["bash", "/start_uwsgi.sh"]
