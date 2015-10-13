FROM mist/graphite_base
MAINTAINER mist.io <support@mist.io>

ADD carbon.conf /opt/graphite/conf/carbon.conf

RUN chown -R graphite /opt/graphite

ENTRYPOINT ["/opt/graphite/bin/carbon-cache.py", "--nodaemon", "start"]
