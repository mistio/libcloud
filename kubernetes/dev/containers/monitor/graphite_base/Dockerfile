FROM quay.io/mistops/monitor_base
MAINTAINER mist.io <support@mist.io>

ADD requirements.txt /requirements.txt

ENV PYTHONPATH /opt/graphite/lib:/opt/graphite/webapp

RUN pip install -r /requirements.txt

ADD storage-schemas.conf /opt/graphite/conf/storage-schemas.conf
