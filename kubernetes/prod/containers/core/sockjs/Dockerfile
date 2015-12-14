FROM quay.io/mistops/prod_core_base
MAINTAINER mist.io <support@mist.io>

WORKDIR /mist.core

ADD sockjs.sh /sockjs.sh

RUN pip install -e /mist.core/src/libcloud && \
    pip install -e /mist.core/src/mist.io && \
    pip install -e /mist.core

ENTRYPOINT ["sh", "/sockjs.sh"]
