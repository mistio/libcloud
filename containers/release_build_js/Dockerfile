FROM gcr.io/mist-ops/base:latest

ENV BRANCH flying_circus

WORKDIR /mist.core

RUN git fetch -p && git checkout $BRANCH && \
    git pull && git submodule update

RUN pip install -r requirements.txt

RUN npm install .

RUN node ./node_modules/bower/bin/bower install --config.interactive=false --allow-root

RUN node ./node_modules/grunt-cli/bin/grunt --force && ln -fs `pwd`/dist `pwd`/src/mist.io/src/mist/io/static/dist

RUN pip install -e /mist.core/src/libcloud && \
    pip install -e /mist.core/src/mist.io && \
    pip install -e /mist.core/
