import os
import requests
import json
import socket
from netaddr import IPAddress, IPNetwork
import subprocess

from mongoengine import Q
from mongoengine import ValidationError, NotUniqueError, DoesNotExist

from mist.core.vpn.models import Tunnel

from mist.core.exceptions import PolicyUnauthorizedError
from mist.io.exceptions import BadRequestError, ConflictError
from mist.core.exceptions import VPNTunnelError

from mist.io.helpers import sanitize_host, extract_port
from mist.io.helpers import extract_params, extract_prefix

from mist.core import config
from mist.io.config import VPN_SERVER_API_ADDRESS
from mist.io.config import EXCLUDED_PRIVATE_ADDRESSES, ALLOW_PUBLIC_VPN

from libcloud.utils.networking import is_private_subnet

import logging


logging.basicConfig(level=config.PY_LOG_LEVEL, format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)
log = logging.getLogger(__name__)


def add_vpn_tunnel(owner, name, cidrs, excluded_cidrs=[], description=''):
    log.info('Requesting new VPN tunnel for destination CIDR(s): %s', cidrs)
    tun = requests.post(VPN_SERVER_API_ADDRESS + '/', data={'cidrs': cidrs,
                                                            'excluded': excluded_cidrs})
    if tun.ok:
        tun_data = tun.json()
    else:
        log.error('%d: VPN tunnel request failed: %s', tun.status_code, tun.content)
        raise VPNTunnelError()

    tunnel = Tunnel()
    tunnel.tunnel_id = tun_data['id']
    tunnel.name = name
    tunnel.description = description
    for cidr in cidrs:
        tunnel.cidrs.append(str(cidr))
    tunnel.server = tun_data['server']
    tunnel.client = tun_data['client']
    tunnel.owner = owner

    activate_tunnel = requests.post(VPN_SERVER_API_ADDRESS + '/%s/' % tun_data['id'])
    if activate_tunnel.ok:
        tunnel.active = True
    else:
        log.error('%d: VPN tunnel activation failed: %s',
                  activate_tunnel.status_code, activate_tunnel.content)
        requests.delete(VPN_SERVER_API_ADDRESS + '/%s/' % tun_data['id'])
        raise VPNTunnelError()

    client_script = requests.get(VPN_SERVER_API_ADDRESS + '/%s/client_script/'
                                 % tun_data['id'])
    if client_script.ok:
        tunnel.script = client_script.content
    else:
        log.error('%d: Could not retrieve client configuration script : %s',
                  client_script.status_code, client_script.content)
        requests.delete(VPN_SERVER_API_ADDRESS + '/%s/' % tun_data['id'])
        raise VPNTunnelError()

    try:
        tunnel.save()
        log.info('Tunnel %s to %s established successfully', name, cidrs)
        return tunnel
    except ValidationError as e:
        requests.delete(VPN_SERVER_API_ADDRESS + '/%s/' % tun_data['id'])
        raise BadRequestError({"msg": e.message, "errors": e.to_dict()})
    except NotUniqueError:
        requests.delete(VPN_SERVER_API_ADDRESS + '/%s/' % tun_data['id'])
        raise ConflictError('Tunnel name already in use')


def del_vpn_tunnel(owner, tunnel_id, skip_exc=False):
    log.info('Removing VPN Tunnel %s', tunnel_id)
    tunnel = Tunnel.objects.get(owner=owner, id=tunnel_id)
    delete_tunnel = requests.delete(VPN_SERVER_API_ADDRESS + '/%s/' % tunnel.tunnel_id)
    if delete_tunnel.ok:  # TODO not found ?
        tunnel.delete()
        log.info('Tunnel %s removed', tunnel_id)
        return
    else:
        log.error('%d: OpenVPN server responded with a bad status code: %s',
                  delete_tunnel.status_code, delete_tunnel.content)
        if skip_exc:
            return delete_tunnel.status_code
        raise VPNTunnelError()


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


def cidr_conflict(owner, cidrs, exclude_id=None):
    tunnels = Tunnel.objects(owner=owner, id__ne=exclude_id).only('name', 'cidrs')
    for tunnel in tunnels:
        for ex_cidr in tunnel.cidrs:
            for cidr in cidrs:
                if IPNetwork(str(cidr)) in IPNetwork(str(ex_cidr)):
                    raise BadRequestError('Network %s is a subnet of %s, '
                                          'which is already reachable via %s'
                                          % (cidr, ex_cidr, tunnel.name))
                if IPNetwork(str(ex_cidr)) in IPNetwork(str(cidr)):
                    raise BadRequestError('Part of the address space of %s '
                                          'overlaps with %s, which is already '
                                          'accessible via %s' % (cidr, ex_cidr,
                                                                 tunnel.name))


def super_ping(owner, tunnel_id='', host='', pkts=10, system_util=False):
    if not to_tunnel(owner=owner, host=host):
        if system_util:
            try:
                ping = os.system('ping -c 1 -w 5 ' + host + ' > /dev/null 2>&1')
            except:
                ping = 256
            return ping
        log.info('Starting ping for host %s', host)
        ping = subprocess.Popen(['ping', '-c', str(pkts), '-i', '0.4', '-W',
                                 '1', '-q', host], stdout=subprocess.PIPE)
        return ping

    log.info('Pinging host %s over VPN', host)
    if tunnel_id:
        tun = Tunnel.objects.get(owner=owner, id=tunnel_id)
    elif host:
        tunnels = Tunnel.objects(owner=owner)
        for tunnel in tunnels:
            for cidr in tunnel.cidrs:
                if IPAddress(str(host)) in IPNetwork(str(cidr)):
                    tun = tunnel
                    break
            else:
                continue
            break
    try:
        ping = requests.get(VPN_SERVER_API_ADDRESS + '/%s/ping/%s/'
                            % (tun.tunnel_id, host))
    except UnboundLocalError:
        raise BadRequestError('Host-Tunnel association does not exist')
    if system_util:
        ping = 0 if (ping.ok and int(json.loads(ping.content)['packets_rx']) > 0) else 256
    return ping


def destination_nat(owner, dst_addr, dst_port='', tunnel_id=''):
    if extract_port(dst_addr, no_return=True) and dst_port:
        log.error('Bad destination tuple: (%s, %s). Got port number twice!',
                  dst_addr, dst_port)
        raise BadRequestError()
    host = to_tunnel(owner=owner, host=dst_addr)
    if not host:
        return (dst_addr, dst_port) if dst_port else dst_addr

    url = VPN_SERVER_API_ADDRESS + '/%d/forwardings/%s/%d/'
    tunnels = Tunnel.objects(owner=owner).only('cidrs', 'tunnel_id')
    for tunnel in tunnels:
        for cidr in tunnel.cidrs:
            if IPAddress(str(host)) in IPNetwork(str(cidr)):
                tunnel_id = tunnel.tunnel_id
                break
        else:
            continue
        break
    if tunnel_id:
        _port = dst_port if dst_port else extract_port(dst_addr)
        port = requests.get(url % (tunnel_id, host, _port)).text
        if dst_port:
            return sanitize_host(VPN_SERVER_API_ADDRESS), int(port)
        _params = extract_params(dst_addr)
        port += '/' + _params if _params else ''
        return '%s%s:%s' % (extract_prefix(dst_addr),
                            sanitize_host(VPN_SERVER_API_ADDRESS), port)
    else:
        raise VPNTunnelError('No VPN tunnel associated with the target CIDR')


def to_tunnel(owner, host):
    host = socket.gethostbyname(sanitize_host(host))
    # this is mainly for dev purposes. Include the docker-dev IP address
    # (172.17.0.1) in settings.py in order for the docker cloud to be
    # directly reachable by mist.io instead of via a VPN tunnel
    if EXCLUDED_PRIVATE_ADDRESSES:
        if host in EXCLUDED_PRIVATE_ADDRESSES:
            return False
    if is_private_subnet(host):
        return host
    elif ALLOW_PUBLIC_VPN:
        tunnels = Tunnel.objects(owner=owner).only('cidrs')
        for tunnel in tunnels:
            for cidr in tunnel.cidrs:
                if IPAddress(str(host)) in IPNetwork(str(cidr)):
                    log.warning('Routing public IP %s over VPN %s', host, tunnel)
                    return host
        return False

