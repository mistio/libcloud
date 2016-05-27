FROM python:2.7
MAINTAINER mist.io <support@mist.io>

ENV DEBIAN_FRONTEND noninteractive

RUN virtualenv /venv

RUN /venv/bin/pip install cloudify \
        https://github.com/mistio/mist.client/archive/cloudify_integration.zip
RUN git clone https://github.com/mistio/cloudify-mist-plugin && \
    cd cloudify-mist-plugin && \
    /venv/bin/python setup.py develop && \
    /venv/bin/pip install -r dev-requirements.txt
RUN git clone https://github.com/mistio/run_script && \
    cd run_script && \
    git checkout cloudify_integration && git pull &&\
    cd ..
RUN ln -s /venv/bin/cfy /usr/local/bin/
CMD /venv/bin/python run_script/execute_workflow.py $PARAMS
