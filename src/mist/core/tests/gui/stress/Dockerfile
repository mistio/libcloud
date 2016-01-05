FROM ubuntu:14.04

RUN apt-get update
RUN apt-get install -y xvfb chromium-browser python python-pip

ENV DISPLAY=:1.0
ENV USER_EMAIL=tester.mist.io@gmail.com
ENV USER_PASS_1=bla USER_PASS_2=bla2
ENV MIST_DIR=/mnt/mist.core
ENV MIST_URL=http://localhost:8000
ENV MODE="--single-run"
ENV LOCAL="--local"
ENV OUTFILE=""
ENV TAGS=clouds
WORKDIR /mnt/mist.core
ENTRYPOINT ( Xvfb :1 -screen 0 1024x768x24 & ) && python /mnt/mist.core/bin/behave --user-email=$USER_EMAIL --mist-url=$MIST_URL --user-pass1=$USER_PASS_1 --user-pass2=$USER_PASS_2 $MODE $LOCAL -k --stop --tags=$TAGS $OUTFILE /mnt/mist.core/src/mist/core/tests/gui/stress/features/
