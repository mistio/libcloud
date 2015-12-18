FROM quay.io/mistops/prod_core_base
MAINTAINER mist.io <support@mist.io>

WORKDIR /mist.core

ENV C_FORCE_ROOT True

ADD start_celery.sh /start_celery.sh

RUN pip install -e /mist.core/src/libcloud && \
    pip install -e /mist.core/src/mist.io && \
    pip install -e /mist.core

ENTRYPOINT ["sh", "/start_celery.sh"]