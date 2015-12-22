FROM quay.io/mistops/core_base
MAINTAINER mist.io <support@mist.io>

RUN pip install uwsgi==2.0.11.2

RUN pip install -e /mist.core/src/libcloud && \
    pip install -e /mist.core/src/mist.io && \
    pip install -e /mist.core

ADD uwsgi.ini /uwsgi.ini

ADD start_uwsgi.sh /start_uwsgi.sh

WORKDIR /mist.core

ENTRYPOINT ["sh", "/start_uwsgi.sh"]
