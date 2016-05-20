FROM gcr.io/mist-ops/base:latest

ENV BRANCH flying_circus

WORKDIR /mist.core

RUN git fetch -p && git checkout $BRANCH && \
    git pull && git submodule update

RUN pip install -r requirements.txt
