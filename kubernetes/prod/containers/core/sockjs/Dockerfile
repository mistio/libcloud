FROM quay.io/mistops/prod_core_base
MAINTAINER mist.io <support@mist.io>

WORKDIR /mist.core

ADD sockjs.sh /sockjs.sh

ENTRYPOINT ["sh", "/sockjs.sh"]
