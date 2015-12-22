FROM quay.io/mistops/core_base
MAINTAINER mist.io <support@mist.io>

RUN pip install -e /mist.core/src/libcloud && \
    pip install -e /mist.core/src/mist.io && \
    pip install -e /mist.core

ADD start.sh /start.sh

WORKDIR /mist.core

ENTRYPOINT ["sh", "/start.sh"]
