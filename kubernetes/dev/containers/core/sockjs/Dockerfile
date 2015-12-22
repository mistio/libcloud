FROM quay.io/mistops/core_base
MAINTAINER mist.io <support@mist.io>

RUN pip install -e /mist.core/src/libcloud && \
    pip install -e /mist.core/src/mist.io && \
    pip install -e /mist.core

WORKDIR /mist.core

ADD sockjs.sh /sockjs.sh

ENTRYPOINT ["sh", "/sockjs.sh"]
