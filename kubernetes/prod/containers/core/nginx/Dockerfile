FROM nginx
COPY nginx.conf /etc/nginx/nginx.conf
COPY uwsgi_params /etc/nginx/uwsgi_params

RUN mkdir /mist.core

ADD static /mist.core/static