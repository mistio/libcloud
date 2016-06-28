FROM gcr.io/mist-ops/mist:REPLACE_ME

ENV FQDN lifeofbrians.ops.mist.io

RUN GIT_SSH_COMMAND='ssh -i /root/.ssh/pdles' git clone git@gitlab.ops.mist.io:mistio/mist.certs.git /mist.certs

RUN mkdir /mist

COPY nginx.conf /etc/nginx/nginx.conf
COPY uwsgi_params /etc/nginx/uwsgi_params

RUN openssl dhparam -out /etc/ssl/certs/dhparam.pem 4096

ADD nginx.sh /nginx.sh
