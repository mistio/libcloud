FROM docker:git

RUN mkdir /root/.ssh

ADD id_rsa /root/.ssh/id_rsa

RUN chmod 700 /root/.ssh/id_rsa

RUN chown -R root:root /root/.ssh

RUN ssh-keyscan -H github.com > /root/.ssh/known_hosts

RUN wget https://storage.googleapis.com/kubernetes-release/release/v1.2.4/bin/linux/amd64/kubectl && \
    chmod +x kubectl && \
    mv kubectl /usr/local/bin/

ADD kubeconfig.sh /kubeconfig.sh

RUN chmod +x /kubeconfig.sh

# ENTRYPOINT ["/kubeconfig.sh"]
