FROM quay.io/mistops/core_base
MAINTAINER mist.io <support@mist.io>

WORKDIR /mist.core

ADD sockjs.sh /sockjs.sh

#This 4444 is for the Rpdb
EXPOSE 4444

ENTRYPOINT ["sh", "/sockjs.sh"]
