#!/bin/bash
which gcloud || ( curl https://sdk.cloud.google.com | bash && exec -l $SHELL && gcloud init )
brew install docker docker-machine-driver-xhyve
sudo chown root:wheel $(brew --prefix)/opt/docker-machine-driver-xhyve/bin/docker-machine-driver-xhyve
sudo chmod u+s $(brew --prefix)/opt/docker-machine-driver-xhyve/bin/docker-machine-driver-xhyve
docker-machine inspect default || docker-machine create -d xhyve --xhyve-cpu-count=2 --xhyve-memory-size=2048 --xhyve-disk-size=40000 --xhyve-experimental-nfs-share default
IP=`docker-machine inspect -f '{{prettyjson .Driver.IPAddress}}' default|sed s/\"//g`
SRC=`pwd`
GATEWAY=`docker-machine ssh default 'route -n|grep "UG"|grep -v "UGH"|cut -f 10 -d " "'`
SUBNET=`echo $GATEWAY|rev|sed s/1/0/|rev`
grep -v $SRC /etc/exports > exports && echo $SRC -network $SUBNET -mask 255.255.255.0 -alldirs -mapall=501:20 >> exports
sudo mv exports /etc/exports && sudo nfsd restart
docker-machine ssh default sudo /usr/local/etc/init.d/nfs-client restart
docker-machine ssh default sudo mkdir -p /mist.core /data/mongodb
docker-machine ssh default sudo mount $GATEWAY:$SRC /mist.core
eval $(docker-machine env default)
