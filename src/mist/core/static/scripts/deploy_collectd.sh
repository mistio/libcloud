#!/bin/sh -e

ARCH=$(uname -m | sed 's/x86_//;s/i[3-6]86/32/')
PKG_NAME=collectd
DEB_PKG_NAME=$PKG_NAME
YUM_PKG_NAME=$PKG_NAME
ARCH_PKG_NAME=$PKG_NAME
SUSE_PKG_NAME=$PKG_NAME

deploy_suse()
{
        zypper in $SUSE_PKG_NAME
}

deploy_arch()
{
        pacman -S ARCH_PKG_NAME
}

deploy_debian()
{
        apt-get update
        apt-get install -y $DEB_PKG_NAME
}

deploy_rh()
{
        yum install -y $RH_PKG_NAME
}

build_from_source()
{

        cd /tmp
        if [ -d collectd ]
        then
                rm -rf /tmp/collectd
        fi
        wget https://github.com/unweb/collectd/zipball/master 
        unzip master 
        mv unweb-collectd-* collectd 
        rm master
        cd collectd/
        ./build.sh
        ./configure
        make  
        rm -rf /tmp/collectd

}

report_error()
{
        echo "Error trying to install $PKG_NAME"
}


#if [ -f /etc/lsb-release ]; then
#       . /etc/lsb-release
#       OS=$DISTRIB_ID
#       VER=$DISTRIB_RELEASE

if [ -f /etc/debian_version ]
then
        OS=Debian
        VER=$(cat /etc/debian_version)
        deploy_debian
elif [ -f /etc/*SuSE*-release ]
then
        OS=SuSE
        VER=$(cat /etc/*SuSE*-release)
        deploy_suse
elif [ -f /etc/redhat-release ]; then
        OS=Redhat
        VER=$(cat /etc/redhat-release)
        deploy_rh
elif [ -f /etc/arch-release ]; then
        OS=Arch
        VER=$(cat /etc/arch-release)
        deploy_archl
else
        OS=$(uname -s)
        VER=$(uname -r)
        echo "Cannot identify your Linux distribution"
        echo "will try to build it from source"
        build_from_source
        report_error
        exit 1
fi

retval=$?
if [ $retval != 0 ]; then
        report_error
fi

echo "Configuring collectd to send data to MIST.IO's servers..."
sed -i s/^\#LoadPlugin\ network/LoadPlugin\ network/ /etc/collectd/collectd.conf

cat >> /etc/collectd/collectd.conf << EOF
<Plugin network>
        TimeToLive 128
        <Server "88.198.158.13" "25826">
                SecurityLevel Encrypt
                Username "user"
                Password "secret"
                Interface "eth0"
        </Server>

        MaxPacketSize 1024

        # proxy setup (client and server as above):
        Forward true

        # statistics about the network plugin itself
        ReportStats true

        # "garbage collection"
        CacheFlush 1800
</Plugin>
EOF

/etc/init.d/collectd stop
/etc/init.d/collectd start
#FIXME


exit $retval  
