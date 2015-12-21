FROM nginx:1.9.8

COPY nginx.conf /etc/nginx/nginx.conf

COPY uwsgi_params /etc/nginx/uwsgi_params

RUN mkdir /mist.core && mkdir /mist.io

ADD core_static /mist.core/static

ADD io_static /mist.io/static