FROM mist/monitor_base
MAINTAINER mist.io <support@mist.io>

RUN apt-get install -y supervisor python-virtualenv

RUN adduser --system --home /opt/graphite graphite

RUN sudo -u graphite virtualenv --system-site-packages ~graphite/env

RUN echo "django >=1.3.7,<1.4 \n \
  python-memcached \n \
  django-tagging \n \
  twisted==11.1.0 \n \
  gunicorn \n \
  whisper==0.9.12 \n \
  carbon==0.9.12 \n \
  graphite-web==0.9.12" > /tmp/graphite_reqs.txt

RUN sudo -u graphite HOME=/opt/graphite /bin/sh -c ". ~/env/bin/activate && pip install -r /tmp/graphite_reqs.txt"
