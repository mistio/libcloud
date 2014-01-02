#!/bin/bash -x

PREFIX=/opt/mistio-collectd
ARCH=$(uname -m | sed 's/x86_//;s/i[3-6]86/32/')
PKG_NAME=collectd
DEB_PKG_NAME=$PKG_NAME
YUM_PKG_NAME=$PKG_NAME
ARCH_PKG_NAME=$PKG_NAME
SUSE_PKG_NAME=$PKG_NAME
RH_PKG_NAME=$PKG_NAME
CONFIG_FILE=$PREFIX/collectd.conf

HOSTNAME="$1"
MACHINE_UUID="$2"
COLLECTD_PASSWORD="$3"

SUDO_PREFIX=$(command -v sudo)

write_config()
{
	$SUDO_PREFIX mkdir -p $PREFIX
#echo "Configuring collectd to send data to MIST.IO's servers..."
echo -n ${MACHINE_UUID} > $PREFIX/uuid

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

<Plugin uuid>
	UUIDFile "$PREFIX/uuid"
</Plugin>

<Plugin network>
        TimeToLive 128
        <Server "${HOSTNAME}" "25826">
                SecurityLevel Encrypt
                Username "${MACHINE_UUID}"
                Password "${COLLECTD_PASSWORD}"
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

}

deploy_suse()
{
	zypper addrepo -f http://download.opensuse.org/repositories/YaST:Web/SLE_11_SP3/YaST:Web.repo
	zypper --no-gpg-checks refresh
	zypper in -y collectd
	CONFIG_FILE=$PREFIX/collectd.conf
	write_config

	if [ ! -x /etc/init.d/collectd ]
	then
		$SUDO_PREFIX chmod +x /etc/init.d/collectd
	fi

	$SUDO_PREFIX /etc/init.d/collectd start
}

deploy_opensuse()
{
	zypper in -y collectd
	CONFIG_FILE=$PREFIX/collectd.config
	if [ ! -x /etc/init.d/collectd ]
	then
		$SUDO_PREFIX chmod +x /etc/init.d/collectd
	fi

	$SUDO_PREFIX /etc/init.d/collectd start
}

deploy_arch()
{
	echo "Server = http://archlinux.supsec.org/\$repo/os/\$arch">>/etc/pacman.d/mirrorlist
	pacman -Syy
	pacman -S --noconfirm rrdtool collectd
	write_config
	$SUDO_PREFIX systemctl enable collectd.service
	$SUDO_PREFIX systemctl start collectd.service
}

deploy_debian()
{
        apt-get update
        apt-get install -y collectd
	write_config
	if [ ! -x /etc/init.d/collectd ]
	then
		$SUDO_PREFIX chmod +x /etc/init.d/collectd
	fi

	$SUDO_PREFIX /etc/init.d/collectd stop
	$SUDO_PREFIX /etc/init.d/collectd start
	pgrep collectd
}

deploy_fedora()
{
	yum install -y collectd
	CONFIG_FILE=$PREFIX/collectd.conf
	write_config
	systemctl enable collectd.service
	systemctl start	collectd.service
}

deploy_rh()
{
        CONFIG_FILE=$PREFIX/collectd.conf
        $SUDO_PREFIX mkdir -p $PREFIX/tmp
        if [ $ARCH -eq 64 ]
        then
		cd $PREFIX/tmp
                wget http://ftp.cc.uoc.gr/pub/epel/6/i386/epel-release-6-8.noarch.rpm
                wget http://dl.fedoraproject.org/pub/epel/6/x86_64/collectd-4.10.9-1.el6.x86_64.rpm
                rpm -ivh epel-release*.rpm
                yum install -y yajl
                rpm -ivh collectd-*.rpm
                write_config
                /etc/init.d/collectd restart
        else
		cd $PREFIX/tmp
                wget http://ftp.cc.uoc.gr/pub/epel/6/i386/epel-release-6-8.noarch.rpm
                wget http://dl.fedoraproject.org/pub/epel/6/i386/collectd-4.10.9-1.el6.i686.rpm
                rpm -ivh epel-release*.rpm
                yum install -y yajl
                rpm -ivh collectd-*.rpm
                write_config
                /etc/init.d/collectd restart
        fi
}

deploy_ami()
{
	yum install -y collectd
	CONFIG_FILE=$PREFIX/collectd.conf
	write_config
	if [ ! -x /etc/init.d/collectd ]
	then
		$SUDO_PREFIX chmod +x /etc/init.d/collectd
	fi
	$SUDO_PREFIX /etc/init.d/collectd stop
	$SUDO_PREFIX /etc/init.d/collectd start
	pgrep collectd
}

if [ -f /etc/debian_version ]
then
        OS=Debian
        VER=$(cat /etc/debian_version)
        deploy_debian
elif [ -f /etc/*SuSE*-release ]
then
        uname -a | grep -i opensuse
        if [ $? -eq 0 ]
        then
                deploy_opensuse
		OS=OpenSUSE
		VER=$(cat /etc/*SuSE*-release)
        else
                deploy_suse
		OS=SUSE
		VER=$(cat /etc/*SuSE*-release)
        fi
elif [ -f /etc/fedora-release ]
then
	OS=Fedora
	VER=$(cat /etc/fedora-release)
	deploy_fedora
elif [ -f /etc/redhat-release ] 
then
        OS=Redhat
        VER=$(cat /etc/redhat-release)
        deploy_rh
elif [ -f /etc/system-release ]
then
        OS=Amazon
        VER=$(cat /etc/system-release)
        deploy_ami
fi

