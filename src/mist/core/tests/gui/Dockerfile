FROM ubuntu:14.04

RUN apt-get install -y wget
RUN wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
RUN echo "deb http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list
RUN apt-get update
RUN apt-get install -y python
RUN apt-get install -y xvfb
RUN apt-get install -y google-chrome-stable

ENV DISPLAY=:1.0
ENV TEST_SETTINGS_OVERRIDE=""
ENV MIST_DIR=/mnt/mist.core
ENV OUTFILE=""
ENV STOP="--stop"
ENV TAGS="--tags=clouds"
ENV TAGS="--tags=clouds"
ENV TEST_DIR="stress"
WORKDIR /mnt/mist.core
#ENTRYPOINT ( Xvfb :1 -screen 0 1024x768x24 & ) && ./bin/cloudpy src/mist/core/tests/gui/prepare_env.py -- -k $STOP $OUTFILE $TAGS /mnt/mist.core/src/mist/core/tests/gui/$TEST_DIR/features