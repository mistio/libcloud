FROM python:2.7
MAINTAINER mist.io <support@mist.io>

ENV DEBIAN_FRONTEND noninteractive

RUN virtualenv /venv

RUN /venv/bin/pip install cloudify==3.3 ipdb && \
    git clone https://github.com/mistio/mist.client && \
    git clone https://github.com/mistio/cloudify-mist-plugin && \
    cd cloudify-mist-plugin && git checkout reform_kube && cd - && \
    /venv/bin/pip install -e ./mist.client ./cloudify-mist-plugin

RUN ln -s /venv/bin/cfy /usr/local/bin/

ADD execute_workflow.py /execute_workflow.py

ADD entry.sh /entry.sh

CMD /entry.sh
