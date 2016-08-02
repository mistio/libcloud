FROM gcr.io/mist-ops/mist:REPLACE_ME

ENV FQDN lifeofbrian.ops.mist.io

RUN GIT_SSH_COMMAND='ssh -i /root/.ssh/pdles' git clone git@gitlab.ops.mist.io:mistio/mist.certs.git /mist.certs

RUN mkdir /mist

RUN mkdir -p /etc/ssl/certs

COPY nginx.conf /etc/nginx/nginx.conf
COPY uwsgi_params /etc/nginx/uwsgi_params

ADD dhparam.pem /etc/ssl/certs/dhparam.pem
ADD nginx.sh /nginx.sh

RUN chown -R nobody:nobody /var/lib/nginx
