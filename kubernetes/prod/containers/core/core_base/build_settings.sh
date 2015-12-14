#!/bin/bash

CORE_URI=${CORE_URI-https://mist.io}
echo "CORE_URI = '$CORE_URI'" > /mist.core/settings.py

if [ "$SSO_TEST_EMAIL" ]; then
    echo "SSO_TEST_EMAIL = '$SSO_TEST_EMAIL'" >> /mist.core/settings.py
fi

if [ "$MIXPANEL_TOKEN" ]; then
    echo "MIXPANEL_TOKEN = '$MIXPANEL_TOKEN'" >> /mist.core/settings.py
fi

if [ "$DOCKERHOST_URL" ]; then
    echo "DOCKERHOST_URL = '$DOCKERHOST_URL'" >> /mist.core/settings.py
fi

if [ "$DOCKERHOST_AUTH_TOKEN" ]; then
    echo "DOCKERHOST_AUTH_TOKEN = '$DOCKERHOST_AUTH_TOKEN'" >> /mist.core/settings.py
fi

SSL_VERIFY=${SSL_VERIFY-True}
echo "SSL_VERIFY = $SSL_VERIFY" >> /mist.core/settings.py

CSS_BUILD=${CSS_BUILD-True}
echo "CSS_BUILD = $CSS_BUILD" >> /mist.core/settings.py

JS_BUILD=${JS_BUILD-True}
echo "JS_BUILD = $JS_BUILD" >> /mist.core/settings.py

MONITOR_URI=${MONITOR_URI-http://monitor.default.svc.cluster.local}
echo "MONITOR_URI = '$MONITOR_URI'" >> /mist.core/settings.py

MONGO_URI=${MONGO_URI-mongodb.default.svc.cluster.local:27017}
echo "MONGO_URI = '$MONGO_URI'" >> /mist.core/settings.py

MEMCACHED_HOST=${MEMCACHED_HOST-memcached.default.svc.cluster.local:11211}
echo "MEMCACHED_HOST = ['$MEMCACHED_HOST']" >> /mist.core/settings.py

AMQP_URI=${AMQP_URI-rabbitmq.default.svc.cluster.local:5672}
echo "AMQP_URI = '$AMQP_URI'" >> /mist.core/settings.py

BROKER_URL=${BROKER_URL-amqp://guest:guest@rabbitmq.default.svc.cluster.local/}
echo "BROKER_URL = '$BROKER_URL'" >> /mist.core/settings.py

MAILER_SETTINGS="{
   'mail.host': 'smtp.gmail.com',
   'mail.tls': True,
   'mail.port': '25',
   'mail.username': 'alert@mist.io',
   'mail.password': 'a527cbd16fd1600',
}
"
echo "MAILER_SETTINGS = $MAILER_SETTINGS" >> /mist.core/settings.py

PY_LOG_FORMAT='%(asctime)s %(levelname)s %(threadName)s %(module)s - %(funcName)s: %(message)s'

echo "PY_LOG_FORMAT = '$PY_LOG_FORMAT'" >> /mist.core/settings.py

CELERY_SETTINGS="{
    'BROKER_URL': '$BROKER_URL',
    'CELERY_TASK_SERIALIZER': 'json',
    'CELERYD_LOG_FORMAT': PY_LOG_FORMAT,
    'CELERYD_TASK_LOG_FORMAT': PY_LOG_FORMAT,
    'CELERYD_CONCURRENCY': 32,
    'CELERYD_MAX_TASKS_PER_CHILD': 32,
}"

echo "CELERY_SETTINGS = $CELERY_SETTINGS" >> /mist.core/settings.py

if [ "$EMAIL_FROM" ]; then
    echo "EMAIL_FROM = '$EMAIL_FROM'" >> /mist.core/settings.py
fi

if [ "$EMAIL_ALERTS_BCC" ]; then
    echo "EMAIL_ALERTS_BCC = '$EMAIL_ALERTS_BCC'" >> /mist.core/settings.py
fi

if [ "$SIGN_KEY" ]; then
    echo "SIGN_KEY = '$SIGN_KEY'" >> /mist.core/settings.py
fi

if [ "$CUSTOMERIO_SITEID" ]; then
    echo "CUSTOMERIO_SITEID = '$CUSTOMERIO_SITEID'" >> /mist.core/settings.py
fi

if [ "$CUSTOMERIO_APIKEY" ]; then
    echo "CUSTOMERIO_APIKEY = '$CUSTOMERIO_APIKEY'" >> /mist.core/settings.py
fi

if [ "$STRIPE_SECRET_APIKEY" ]; then
    echo "STRIPE_SECRET_APIKEY = '$STRIPE_SECRET_APIKEY'" >> /mist.core/settings.py
fi

if [ "$STRIPE_PUBLIC_APIKEY" ]; then
    echo "STRIPE_PUBLIC_APIKEY = '$STRIPE_PUBLIC_APIKEY'" >> /mist.core/settings.py
fi

if [ "$GOOGLE_ANALYTICS_ID" ]; then
    echo "GOOGLE_ANALYTICS_ID = '$GOOGLE_ANALYTICS_ID'" >> /mist.core/settings.py
fi

if [ "$GITHUB_BOT_TOKEN" ]; then
    echo "GITHUB_BOT_TOKEN = '$GITHUB_BOT_TOKEN'" >> /mist.core/settings.py
fi

ALLOW_CONNECT_LOCALHOST=${ALLOW_CONNECT_LOCALHOST-False}
echo "ALLOW_CONNECT_LOCALHOST = $ALLOW_CONNECT_LOCALHOST" >> /mist.core/settings.py

ALLOW_CONNECT_PRIVATE=${ALLOW_CONNECT_PRIVATE-False}
echo "ALLOW_CONNECT_PRIVATE = $ALLOW_CONNECT_PRIVATE" >> /mist.core/settings.py

if [ "$SOCIAL_AUTH_GOOGLE_OAUTH2_KEY" ]; then
    echo "SOCIAL_AUTH_GOOGLE_OAUTH2_KEY = '$SOCIAL_AUTH_GOOGLE_OAUTH2_KEY'" >> /mist.core/settings.py
fi

if [ "$SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET" ]; then
    echo "SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET = '$SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET'" >> /mist.core/settings.py
fi

if [ "$SOCIAL_AUTH_GITHUB_KEY" ]; then
    echo "SOCIAL_AUTH_GITHUB_KEY = '$SOCIAL_AUTH_GITHUB_KEY'" >> /mist.core/settings.py
fi

if [ "$SOCIAL_AUTH_GITHUB_SECRET" ]; then
    echo "SOCIAL_AUTH_GITHUB_SECRET = '$SOCIAL_AUTH_GITHUB_SECRET'" >> /mist.core/settings.py
fi

if [ "$IBM_CONSUMER_KEY" ]; then
    echo "IBM_CONSUMER_KEY = '$IBM_CONSUMER_KEY'" >> /mist.core/settings.py
fi

if [ "$IBM_CONSUMER_SECRET" ]; then
    echo "IBM_CONSUMER_SECRET = '$IBM_CONSUMER_SECRET'" >> /mist.core/settings.py
fi

if [ "$SECRET" ]; then
    echo "SECRET = '$SECRET'" >> /mist.core/settings.py
fi
