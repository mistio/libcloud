FROM quay.io/mistops/prod_core_base
MAINTAINER mist.io <support@mist.io>

ADD start.sh /start.sh

RUN pip install -e /mist.core/src/libcloud && \
    pip install -e /mist.core/src/mist.io && \
    pip install -e /mist.core

WORKDIR /mist.core

ENTRYPOINT ["sh", "/start.sh"]
