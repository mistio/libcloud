FROM python:2.7
MAINTAINER mist.io <support@mist.io>

ENV DEBIAN_FRONTEND noninteractive

RUN virtualenv /venv

RUN /venv/bin/pip install cloudify==3.3 ipdb && \
    git clone https://github.com/mistio/mist.client && \
    cd mist.client && git pull && git checkout stack_outputs && git pull && cd - && \
    git clone https://github.com/mistio/cloudify-mist-plugin && \
    cd cloudify-mist-plugin && git pull && git checkout reform_inputs && git pull && cd - && \
    /venv/bin/pip install -e /mist.client /cloudify-mist-plugin

RUN apt-get update && apt-get install -y vim

RUN ln -s /venv/bin/cfy /usr/local/bin/

ADD execute_workflow.py /execute_workflow.py

ADD entry.sh /entry.sh

ENV PYTHONPATH $PYTHONPATH:/venv/lib/python/site-packages/plugin/

CMD /entry.sh
