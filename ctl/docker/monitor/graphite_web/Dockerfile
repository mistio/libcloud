FROM mist/graphite_base
MAINTAINER mist.io <support@mist.io>

RUN apt-key adv --keyserver keyserver.ubuntu.com --recv-keys F7B8CEA6056E8E56 && \
    apt-get update && apt-get install -y python-cairo && \
    rm -rf /var/lib/apt/lists

ADD requirements.txt /requirements.txt

RUN PYTHONPATH=/opt/graphite/lib:/opt/graphite/webapp pip install -r /requirements.txt

# carbon conf
# storage schemas
# init script
# syncdb
#local settings
