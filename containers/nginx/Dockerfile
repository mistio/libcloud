FROM gcr.io/mist-ops/mist:REPLACE_ME

RUN mkdir /mist
ADD mist.ssl.crt /mist/ssl.crt
ADD mist.ssl.key /mist/ssl.key

COPY nginx.conf /etc/nginx/nginx.conf
COPY uwsgi_params /etc/nginx/uwsgi_params

RUN openssl dhparam -out /etc/ssl/certs/dhparam.pem 4096
