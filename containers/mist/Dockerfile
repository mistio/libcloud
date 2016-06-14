FROM gcr.io/mist-ops/alpine:3.3

ARG branch=staging

ENV BRANCH=$branch

WORKDIR /mist.core

RUN GIT_SSH_COMMAND='ssh -i /root/.ssh/pdles' git fetch -p && \
    GIT_SSH_COMMAND='ssh -i /root/.ssh/pdles' git checkout $BRANCH && \
    GIT_SSH_COMMAND='ssh -i /root/.ssh/pdles' git pull

RUN git submodule init && \
    git submodule update
