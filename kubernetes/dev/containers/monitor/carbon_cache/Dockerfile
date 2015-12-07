FROM quay.io/mistops/graphite_base
MAINTAINER mist.io <support@mist.io>

ADD carbon.conf /opt/graphite/conf/carbon.conf

ENTRYPOINT ["/opt/graphite/bin/carbon-cache.py", "--nodaemon", "start"]
