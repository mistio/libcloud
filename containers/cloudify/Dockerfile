FROM python:2.7
MAINTAINER mist.io <support@mist.io>

ENV DEBIAN_FRONTEND noninteractive

RUN pip install cloudify \
        https://github.com/mistio/mist.client/archive/cloudify_integration.zip
RUN git clone https://github.com/mistio/cloudify-mist-plugin && \
    cd cloudify-mist-plugin && \
    python setup.py develop && \
    pip install -r dev-requirements.txt
RUN git clone https://github.com/mistio/run_script && \
    cd run_script && \
    git checkout cloudify_integration && \
    cd ..

CMD /usr/local/bin/python run_script/execute_workflow.py $PARAMS

