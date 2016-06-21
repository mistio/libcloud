FROM alpine

ADD kubectl /usr/local/bin/kubectl

RUN mkdir ~/.kube

RUN chmod +x /usr/local/bin/kubectl

ENTRYPOINT ["/usr/local/bin/kubectl"]
