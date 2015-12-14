FROM quay.io/mistops/prod_core_base
MAINTAINER mist.io <support@mist.io>

RUN pip install uwsgi==2.0.11.2

ADD uwsgi.ini /uwsgi.ini

ADD start_uwsgi.sh /start_uwsgi.sh

RUN pip install -e /mist.core/src/libcloud && \
    pip install -e /mist.core/src/mist.io && \
    pip install -e /mist.core

WORKDIR /mist.core

ENTRYPOINT ["sh", "/start_uwsgi.sh"]
