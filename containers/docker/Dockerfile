FROM docker:git

RUN apk add --update --no-cache python

RUN mkdir /root/.ssh

ADD id_rsa /root/.ssh/id_rsa

RUN chmod 700 /root/.ssh/id_rsa

RUN chown -R root:root /root/.ssh

RUN ssh-keyscan -H github.com > /root/.ssh/known_hosts
