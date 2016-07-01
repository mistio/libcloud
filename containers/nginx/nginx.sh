#!/bin/sh

sed -i -e "s/REPLACE_FQDN/$FQDN/" /etc/nginx/nginx.conf

cp /mist.certs/letsencrypt/$FQDN/mist.crt /mist/ssl.crt
cp /mist.certs/letsencrypt/$FQDN/mist.key /mist/ssl.key

nginx
