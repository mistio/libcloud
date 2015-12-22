FROM quay.io/mistops/core_base
MAINTAINER mist.io <support@mist.io>

RUN pip install -e /mist.core/src/libcloud && \
    pip install -e /mist.core/src/mist.io && \
    pip install -e /mist.core

WORKDIR /mist.core

ENV C_FORCE_ROOT True

ADD start_celery.sh /start_celery.sh

ENTRYPOINT ["sh", "/start_celery.sh"]
