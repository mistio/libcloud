FROM quay.io/mistops/core_base
MAINTAINER mist.io <support@mist.io>

RUN apk add libevent libevent-dev uwsgi uwsgi-python

ADD uwsgi.ini /uwsgi.ini

ADD start_uwsgi.sh /start_uwsgi.sh

WORKDIR /mist.core

#This 4444 is for the Rpdb
EXPOSE 4444

ENTRYPOINT ["sh", "/start_uwsgi.sh"]
