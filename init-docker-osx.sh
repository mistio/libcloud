#!/bin/bash
brew install docker docker-machine docker-machine-driver-xhyve
sudo chown root:wheel $(brew --prefix)/opt/docker-machine-driver-xhyve/bin/docker-machine-driver-xhyve
sudo chmod u+s $(brew --prefix)/opt/docker-machine-driver-xhyve/bin/docker-machine-driver-xhyve
docker-machine inspect default > /dev/null || docker-machine create -d xhyve --xhyve-cpu-count=2 --xhyve-memory-size=3072 --xhyve-disk-size=40000 --xhyve-experimental-nfs-share default
docker-machine ssh default uptime || docker-machine start default
IP=`docker-machine inspect -f '{{prettyjson .Driver.IPAddress}}' default|sed s/\"//g`
SRC=`pwd`
GATEWAY=`docker-machine ssh default 'route -n|grep "UG"|grep -v "UGH"|cut -f 10 -d " "'`
SUBNET=`echo $GATEWAY|rev|sed s/1/0/|rev`
grep -v $SRC /etc/exports > exports
echo $SRC -network $SUBNET -mask 255.255.255.0 -alldirs -mapall=501:20 >> exports
sudo mv exports /etc/exports && sudo nfsd restart
docker-machine ssh default sudo /usr/local/etc/init.d/nfs-client restart
docker-machine ssh default sudo mkdir -p /mist.core /mnt/sda1/data/mongodb /mnt/sda1/data/whisper
docker-machine ssh default sudo mount $GATEWAY:$SRC /mist.core
docker-machine ssh default sudo ntpclient -s -h pool.ntp.org
eval $(docker-machine env default)
gcloud docker -a
docker pull gcr.io/mist-ops/fullstack
echo docker run -it -p 80:80 -p 9000:9000 -p 25826:25826/udp -v /mist.core:/mist.core -v /mnt/sda1/data:/data -e "DOCKERHOST=$IP" gcr.io/mist-ops/fullstack
docker run -it -p 80:80 -p 9000:9000 -p 25826:25826/udp -v /mist.core:/mist.core -v /mnt/sda1/data:/data -e "DOCKERHOST=$IP" gcr.io/mist-ops/fullstack
