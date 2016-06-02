import requests
import json
from netaddr import IPAddress, IPNetwork

from mist.core.vpn.models import Tunnel

from mist.core.exceptions import PolicyUnauthorizedError
from mist.io.exceptions import BadRequestError
from mist.core.exceptions import VPNTunnelError

from mist.core import config
from mist.io.config import VPN_SERVER_API_ADDRESS

import logging


logging.basicConfig(level=config.PY_LOG_LEVEL, format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)
log = logging.getLogger(__name__)


def add_vpn_tunnel(owner, client_addr, cidrs, name):
    for cidr in cidrs:
        if not IPNetwork(str(cidr)).is_private():
            raise BadRequestError('Destination CIDR must be a private network')
        if IPNetwork(str(cidr)).version != 4:
            raise BadRequestError('CIDR must belong to the IPv4 address family')
    if not IPAddress(str(client_addr)).is_private():
        raise BadRequestError('Client IP must be a private address')

    log.info('Requesting new VPN tunnel for destination CIDR(s): %s', cidrs)
    tun = requests.post(VPN_SERVER_API_ADDRESS + '/', data={'client': client_addr})
    if tun.status_code == requests.codes.ok:
        tun_data = json.loads(tun.content)
    else:
        log.error('%d: VPN tunnel request failed: %s' % (tun.status_code,
                                                         tun.content))
        raise VPNTunnelError()

    tunnel = Tunnel()
    tunnel.tunnel_id = tun_data['id']
    tunnel.name = name
    for cidr in cidrs:
        tunnel.cidrs.append(cidr)
    tunnel.server = tun_data['server']
    tunnel.client = tun_data['client']
    tunnel.owner = owner

    activate_tunnel = requests.post(VPN_SERVER_API_ADDRESS + '/%s/' % tun_data['id'])
    if activate_tunnel.status_code == requests.codes.ok:
        # TODO: the OpenVPN server sends the tunnel dict with `active=True`
        tunnel.active = True
    else:
        log.error('%d: VPN tunnel activation failed: %s'
                  % (activate_tunnel.status_code, activate_tunnel.content))
        # TODO delete tunnel?
        raise VPNTunnelError()

    client_script = requests.get(VPN_SERVER_API_ADDRESS +
                                 '/%s/client_script/', tun_data['id'])
    if client_script.status_code == requests.codes.ok:
        tunnel.script = client_script.content
    else:
        log.error('%d: Could not retrieve client configuration script : %s'
                  % (client_script.status_code, client_script.content))
        # TODO delete tunnel?
        raise VPNTunnelError()

    try:
        # TODO: tunnel activation from within save()?
        tunnel.save()
        log.info('Tunnel %s to %s established successfully' % (name, cidrs))
        return tunnel
    except Tunnel.ValidationError as e:
        # TODO delete tunnel?
        raise BadRequestError({"msg": e.message, "errors": e.to_dict()})


def del_vpn_tunnel(owner, tunnel_id):
    log.info('Removing VPN Tunnel %s', tunnel_id)
    tunnel = Tunnel.objects.get(owner=owner, id=tunnel_id)
    tunnel.delete()  # TODO delete tunnel at the OpenVPN server
    log.info('Tunnel %s removed', tunnel_id)


# def filter_list_vpn_tunnels(auth_context, tunnels=None, perm='read'):
#     if not tunnels:
#         tunnels = Tunnel.objects(owner=auth_context.owner)
#     allowed_tunnels = []
#     for tunnel in tunnels:
#         try:
#             auth_context.check_perm('tunnel', perm, tunnel.id)
#         except PolicyUnauthorizedError:
#             continue
#         allowed_tunnels.append(tunnel)
#     return allowed_tunnels


def cidr_conflict(owner, cidrs):
    tunnels = Tunnel.objects(owner=owner).only('name', 'cidrs')
    for tunnel in tunnels:
        for ex_cidr in tunnel.cidrs:
            for cidr in cidrs:
                if IPNetwork(str(cidr)) in IPNetwork(str(ex_cidr)):
                    raise BadRequestError('Network %s is a subnet of %s, '
                                          'which is already reachable via %s'
                                          % (cidr, ex_cidr, tunnel.name))
    return


# def ping_vpn_host(owner, tunnel_id, host=''):
#     tunnel = Tunnel.objects.get(owner=owner, id=tunnel_id)
#     ping = requests.get(VPN_SERVER_API_ADDRESS + '/%s/ping/%s/'
#                         % (tunnel.tunnel_id, host))

def destination_nat(owner, dst_addr, dst_port, tunnel_id=''):
    url = VPN_SERVER_API_ADDRESS + '/%d/forwardings/%s/%d/'
    tunnels = Tunnel.objects(owner=owner).only('cidrs', 'tunnel_id')
    for tunnel in tunnels:
        for cidr in tunnel.cidrs:
            if IPAddress(str(dst_addr)) in IPNetwork(str(cidr)):
                tunnel_id = tunnel.tunnel_id
                break
    if tunnel_id:
        port = requests.get(url % (tunnel_id, dst_addr, dst_port))
        return VPN_SERVER_API_ADDRESS, port
    else:
        raise VPNTunnelError('No VPN tunnel associated with the target CIDR')
