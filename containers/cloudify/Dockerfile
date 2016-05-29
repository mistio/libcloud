FROM python:2.7
MAINTAINER mist.io <support@mist.io>

ENV DEBIAN_FRONTEND noninteractive

RUN virtualenv /venv

RUN /venv/bin/pip install cloudify \
        https://github.com/mistio/mist.client/archive/post_logs.zip
RUN git clone https://github.com/mistio/cloudify-mist-plugin && \
    cd cloudify-mist-plugin && \
    git checkout simplify && \
    /venv/bin/python setup.py develop && \
    /venv/bin/pip install -r dev-requirements.txt

RUN ln -s /venv/bin/cfy /usr/local/bin/

ADD execute_workflow.py /execute_workflow.py

ADD entry.sh /entry.sh

CMD /entry.sh
