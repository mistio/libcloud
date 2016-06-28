#!/bin/sh

sed -i -e "s/REPLACE_FQDN/$FQDN/" /etc/nginx/nginx.conf

cp /mist.certs/letsencrypt/$FQDN/mist.crt /mist/mist.crt
cp /mist.certs/letsencrypt/$FQDN/mist.key /mist/mist.key

nginx -g daemon off;
