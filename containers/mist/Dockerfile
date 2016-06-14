FROM gcr.io/mist-ops/alpine:3.3

ARG branch=staging

ENV BRANCH=$branch

RUN GIT_SSH_COMMAND='ssh -i /root/.ssh/pdles' git clone git@gitlab.ops.mist.io:mistio/mist.core.git

WORKDIR /mist.core

RUN GIT_SSH_COMMAND='ssh -i /root/.ssh/pdles' git checkout $BRANCH && \
    GIT_SSH_COMMAND='ssh -i /root/.ssh/pdles' git pull

RUN git submodule init && \
    git submodule update
