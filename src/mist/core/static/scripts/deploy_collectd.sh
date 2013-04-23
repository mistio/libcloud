#!/bin/sh -e

ARCH=$(uname -m | sed 's/x86_//;s/i[3-6]86/32/')
PKG_NAME=collectd
DEB_PKG_NAME=$PKG_NAME
YUM_PKG_NAME=$PKG_NAME
ARCH_PKG_NAME=$PKG_NAME
SUSE_PKG_NAME=$PKG_NAME
RH_PKG_NAME=$PKG_NAME
CONFIG_FILE=/etc/collectd/collectd.conf

HOSTNAME="$1"
MACHINE_UUID="$2"
COLLECTD_PASSWORD="$3"

#untested
deploy_slackware()
{
	upgradepkg --install-new collectd-5.1.0-x86_64-7cf.txz
}

#untested
deploy_gentoo()
{
	emerge app-admin/collectd
	rc-update add collectd default
}

deploy_suse()
{
        zypper -n in -l --force-resolution $SUSE_PKG_NAME
	CONFIG_FILE=/etc/collectd.conf
}

#untested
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
	CONFIG_FILE=/etc/collectd.conf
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
elif [ -f /etc/slackware-release ]
then
        OS=Slackware
        VER=$(cat /etc/slackware-release)
        deploy_slackware
elif [ -f /etc/gentoo-release ]
then
        OS=Gentoo
        VER=$(cat /etc/gentoo-release)
        deploy_gentoo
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
elif [ -f /etc/system-release ]; then
        OS=Amazon
        VER=$(cat /etc/system-release)
        deploy_rh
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
echo -n ${MACHINE_UUID} > /etc/uuid

cat > $CONFIG_FILE << EOF
FQDNLookup false
Interval 5

LoadPlugin syslog

<Plugin syslog>
	LogLevel info
</Plugin>

LoadPlugin battery
LoadPlugin cpu
LoadPlugin df
LoadPlugin disk
LoadPlugin entropy
LoadPlugin interface
#LoadPlugin irq
LoadPlugin load
LoadPlugin memory
LoadPlugin network
LoadPlugin processes
#LoadPlugin rrdtool
LoadPlugin swap
LoadPlugin users
LoadPlugin uuid

#<Plugin rrdtool>
#	DataDir "/var/lib/collectd/rrd"
#</Plugin>

<Plugin uuid>
	UUIDFile "/etc/uuid"
</Plugin>

<Plugin network>
        TimeToLive 128
        <Server "${HOSTNAME}" "25826">
                SecurityLevel Encrypt
                Username "${MACHINE_UUID}"
                Password "${COLLECTD_PASSWORD}"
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

if [ ! -x "/etc/init.d/collectd" ]
then
	chmod +x /etc/init.d/collectd
fi

/etc/init.d/collectd stop
/etc/init.d/collectd start

#FIXME
pgrep collectd
start=$?
if [ $start != 0 ]; then
        `which collectd` -C $CONFIG_FILE 
fi



exit $retval  
