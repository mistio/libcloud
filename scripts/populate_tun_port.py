import requests

from pymongo import MongoClient

from mist.core.vpn.models import Tunnel

from mist.io.config import VPN_SERVER_API_ADDRESS
from mist.core.config import MONGO_URI

import logging

logging.getLogger('requests').setLevel(logging.ERROR)


def migrate_tunnels():
    print
    print 'Removing SCRIPT field from Tunnel entries',
    mongo_conn = MongoClient(MONGO_URI)
    tun_collection = mongo_conn['mist2'].tunnel
    tun_collection.update({}, {'$unset': {'script': 1}}, multi=True)
    print '... OK'

    print
    print 'Appending PORT number to Tunnel entries ...'
    print
    for tunnel in Tunnel.objects.all():
        tunnel_id = tunnel.tunnel_id
        print '%s' % tunnel,

        uri = '%s/%d/' % (VPN_SERVER_API_ADDRESS, tunnel_id)
        tun_data = requests.get(uri)
        if tun_data.ok:
            vpn_port = tun_data.json()['port']
            tunnel.port = vpn_port
            tunnel.save()
            print '==> Port: %d ... OK' % vpn_port
        else:
            print '%d: Bad Response from VPN Proxy: %s' % (tun_data.status_code,
                                                           tun_data.content)
            print
            prompt = raw_input('Press any button to continue [Enter]: ')
            print
    print


if __name__ == "__main__":
    migrate_tunnels()
