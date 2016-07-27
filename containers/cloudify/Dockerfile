FROM python:2.7
MAINTAINER mist.io <support@mist.io>

ENV DEBIAN_FRONTEND noninteractive

RUN virtualenv /venv

RUN /venv/bin/pip install cloudify==3.3 ipdb && \
    git clone https://github.com/mistio/mist.client && \
    git clone https://github.com/mistio/cloudify-mist-plugin && \
    /venv/bin/pip install -e /mist.client /cloudify-mist-plugin

RUN apt-get update && \
    apt-get install -y vim && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

RUN ln -s /venv/bin/cfy /usr/local/bin/

ADD execute_workflow.py /execute_workflow.py

ADD entry.sh /entry.sh

CMD /entry.sh
