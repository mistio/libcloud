import requests
import socket
from netaddr import IPAddress, IPNetwork, IPSet
import subprocess

from mongoengine import ValidationError, NotUniqueError

from mist.core.vpn.models import Tunnel

from mist.io.exceptions import BadRequestError, ConflictError
from mist.core.exceptions import VPNTunnelError

from mist.io.helpers import sanitize_host, extract_port
from mist.io.helpers import extract_params, extract_prefix
from mist.io.helpers import parse_ping
from mist.io.helpers import trigger_session_update

from mist.core import config
from mist.io.config import VPN_SERVER_API_ADDRESS
from mist.io.config import EXCLUDED_PRIVATE_ADDRESSES, ALLOW_PUBLIC_VPN

from libcloud.utils.networking import is_private_subnet

import logging


logging.basicConfig(level=config.PY_LOG_LEVEL, format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)
log = logging.getLogger(__name__)


def add_vpn_tunnel(owner, name, cidrs, excluded_cidrs=[], protocol='udp',
                   description=''):
    """
    Requests the establishment of a new VPN Tunnel by communicating with the
    OpenVPN server
    :param owner: the user that generated the request
    :param name: the name of the new VPN Tunnel (this is just for UX purposes)
    :param cidrs: a list of IP networks in CIDR notation routable over the
    particular VPN Tunnel
    :param excluded_cidrs: an optional list of CIDRs to be excluded from VPN
    endpoints' address allocation process. This helps minimize routing conflicts
    :param description: an optional description to be added to the VPN Tunnel
    :return: the newly established Tunnel
    """
    log.info('Requesting new VPN tunnel for destination CIDR(s): %s', cidrs)
    tun = requests.post(VPN_SERVER_API_ADDRESS + '/', data={'cidrs': cidrs,
                                                            'excluded': excluded_cidrs,
                                                            'proto': protocol})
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
    tunnel.protocol = protocol
    tunnel.owner = owner

    # activate_tunnel = requests.post(VPN_SERVER_API_ADDRESS + '/%s/' % tun_data['id'])
    # if activate_tunnel.ok:
    #     tunnel.active = True
    # else:
    #     log.error('%d: VPN tunnel activation failed: %s',
    #               activate_tunnel.status_code, activate_tunnel.content)
    #     requests.delete(VPN_SERVER_API_ADDRESS + '/%s/' % tun_data['id'])
    #     raise VPNTunnelError()

    # client_script = requests.get(VPN_SERVER_API_ADDRESS + '/%s/client_script/'
    #                              % tun_data['id'])
    # if client_script.ok:
    #     tunnel.script = client_script.content
    # else:
    #     log.error('%d: Could not retrieve client configuration script : %s',
    #               client_script.status_code, client_script.content)
    #     requests.delete(VPN_SERVER_API_ADDRESS + '/%s/' % tun_data['id'])
    #     raise VPNTunnelError()

    try:
        tunnel.save()
        log.info('Tunnel %s to %s established successfully', name, cidrs)
        trigger_session_update(owner, ['tunnels'])
        return tunnel
    except ValidationError as e:
        requests.delete(VPN_SERVER_API_ADDRESS + '/%s/' % tun_data['id'])
        raise BadRequestError({"msg": e.message, "errors": e.to_dict()})
    except NotUniqueError:
        requests.delete(VPN_SERVER_API_ADDRESS + '/%s/' % tun_data['id'])
        raise ConflictError('Tunnel name already in use')


def del_vpn_tunnel(owner, tunnel_id, skip_exc=False):
    """
    Requests the removal of an established VPN Tunnel
    :param owner: the user that generated the request
    :param tunnel_id: the locally stored object ID
    :param skip_exc: if True, do not raise a VPNTunnelError, but rather
    return the request's status_code
    :return: the request's status_code if skip_exc=True, otherwise None
    """
    log.info('Removing VPN Tunnel %s', tunnel_id)
    tunnel = Tunnel.objects.get(owner=owner, id=tunnel_id)
    delete_tunnel = requests.delete(VPN_SERVER_API_ADDRESS + '/%s/' % tunnel.tunnel_id)
    if delete_tunnel.ok:
        tunnel.delete()
        log.info('Tunnel %s removed', tunnel_id)
        trigger_session_update(owner, ['tunnels'])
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
    """
    Checks for CIDR conflicts. At the moment, CIDR conflicts cannot be
    resolved, meaning that data cannot be routed to distinct private networks
    of the same CIDR (e.g. two 192.168.2.0/24 networks ). Users are only
    allowed to establish a VPN Tunnel given that the CIDRs specified are not
    already routable over an already established connection
    :param owner: the user that generated the request
    :param cidrs: a list of IP networks in CIDR notation routable over the
    requested VPN Tunnel
    :param exclude_id: the ID of a VPN Tunnel, whose routable CIDRs are to be
    excluded from the comparison
    :return: raise a BadRequestError in case of a conflict, otherwise None
    """
    tunnels = Tunnel.objects(owner=owner, id__ne=exclude_id).only('name', 'cidrs')
    for tunnel in tunnels:
        for ex_cidr in tunnel.cidrs:
            for cidr in cidrs:
                if IPSet(IPNetwork(str(cidr))) & IPSet(IPNetwork(str(ex_cidr))):
                    raise BadRequestError('Network %s and existing network %s '
                                          'intersect. The common IP addresses '
                                          'are already reachable via %s'
                                          % (cidr, ex_cidr, tunnel.name))


def super_ping(owner, tunnel_id='', host='', pkts=10):
    """
    Groups together different ping implementation. In case of normal (public
    host) ping, only the host parameter needs to be supplied. In case of a
    private host, the tunnel_id will be auto-discovered. If no host-tunnel
    association exists, a VPNTunnelError will be thrown. If no host is
    supplied, but a tunnel_id instead, then the VPN client will be probed
    :param owner: the user that generated the request
    :param tunnel_id: the ID of the VPN Tunnel via which the specified host
    is reachable in case of VPN routing
    :param host: the hostname/IP to be ping
    :param pkts: the number of ICMP packets to send
    :return: a parsed ping output
    """
    if host:
        tunnel_assoc = to_tunnel(owner=owner, host=host)
        if not tunnel_assoc:
            log.info('Starting ping for host %s', host)
            ping = subprocess.Popen(['ping', '-c', str(pkts), '-i', '0.4', '-W',
                                     '1', '-q', host], stdout=subprocess.PIPE)
            ping_out = ping.stdout.read()
            ping.wait()
            log.info('Ping output: %s' % ping_out)
            ping_out = parse_ping(ping_out)
            return ping_out
        else:
            log.info('Starting ping for host %s over VPN', host)
            host, tunnel = tunnel_assoc[0], tunnel_assoc[1]
            ping = requests.get(VPN_SERVER_API_ADDRESS + '/%s/ping/%s/'
                                % (tunnel.tunnel_id, host))
    elif tunnel_id:
        tunnel = Tunnel.objects.get(owner=owner, id=tunnel_id)
        ping = requests.get(VPN_SERVER_API_ADDRESS + '/%s/ping//' % tunnel.tunnel_id)

    ping_out = ping.json()
    log.info('Ping output over VPN:\n'
             '%s packets transmitted, %s received, %s packet loss\n'
             'rtt min/avg/max = %s/%s/%s' % (ping_out['packets_tx'],
                                             ping_out['packets_rx'],
                                             ping_out['packets_loss'],
                                             ping_out['rtt_min'],
                                             ping_out['rtt_avg'],
                                             ping_out['rtt_max']))
    return ping_out


def destination_nat(owner, dst_addr, dst_port=''):
    """
    A mechanism for NATing connections. If the target host can be reached
    over the public Internet, then this method will exist immediately
    returning its input as is. On the other hand, in case of VPN routing,
    a new port mapping will be requested from the OpenVPN server and the
    supplied destination address will be transformed by replacing the target
    IP with the IP of the OpenVPN server alongside an allocated port. In that
    case, all data will be port-forwarded by the OpenVPN server
    :param owner: the user that generated the request
    :param dst_addr: the destination address, either supplied as a hostname/IP
    (e.g. 192.168.50.10), or as a URL (e.g. http://google.com/some/params)
    :param dst_port: if not a complete url has been supplied in the dst_addr
    param, dst_port completes the (host, port) tuple
    :return: the resulting (host, port) tuple or URL in the same exact format
    """
    tunnel_assoc = to_tunnel(owner=owner, host=dst_addr)
    if not tunnel_assoc:
        return (dst_addr, dst_port) if dst_port else dst_addr

    host, tunnel = tunnel_assoc[0], tunnel_assoc[1]
    _port = dst_port if dst_port else extract_port(dst_addr)

    url = VPN_SERVER_API_ADDRESS + '/%d/forwardings/%s/%d/'
    port = requests.get(url % (tunnel.tunnel_id, host, _port)).text
    if dst_port:
        return sanitize_host(VPN_SERVER_API_ADDRESS), int(port)
    _params = extract_params(dst_addr)
    port += '/' + _params if _params else ''
    return '%s%s:%s' % (extract_prefix(dst_addr),
                        sanitize_host(VPN_SERVER_API_ADDRESS), port)


def to_tunnel(owner, host):
    """
    Checks whether the specified host is routable over VPN. If the supplied
    host is a private address, then this method will seek the corresponding
    VPN Tunnel. If no host-tunnel association exists, a VPNTunnelError will
    be raised. In case of a public IP, if a VPN Tunnel exists for the
    corresponding CIDR, then data will be routed over VPN, otherwise legacy
    IP routing will take place
    :param owner: the user that generated the request
    :param host: the host address to be cross-referenced with all the
    established VPN Tunnels (in the context of the current user) in order to
    decide whether a host-tunnel association exists
    :return: (host, tunnel) in case an association exists, otherwise False
    """
    host = socket.gethostbyname(sanitize_host(host))
    # this is mainly for dev purposes. Include the docker-dev IP address
    # (172.17.0.1) in settings.py in order for the docker cloud to be
    # directly reachable by mist.io instead of via a VPN tunnel
    if EXCLUDED_PRIVATE_ADDRESSES:
        if host in EXCLUDED_PRIVATE_ADDRESSES:
            return False
    if is_private_subnet(host):
        tunnel = get_tunnel(owner, host)
        if tunnel:
            return host, tunnel
        else:
            raise VPNTunnelError('No VPN tunnel associated with the target host')
    elif ALLOW_PUBLIC_VPN:
        tunnel = get_tunnel(owner, host)
        if tunnel:
            log.warning('Routing public IP %s over %s', host, tunnel)
            return host, tunnel
        return False


def get_tunnel(owner, host):
    """
    Searches for an established VPN Tunnel corresponding to the specified host
    :param owner: the user that generated the request
    :param host: the host address to be cross-referenced with all the
    established VPN Tunnels (in the context of the current user) in order to
    decide whether a host-tunnel association exists
    :return: the VPN Tunnel over which the specified host can be reached
    """
    tunnels = Tunnel.objects(owner=owner).only('cidrs', 'tunnel_id')
    for tunnel in tunnels:
        for cidr in tunnel.cidrs:
            if IPAddress(str(host)) in IPNetwork(str(cidr)):
                return tunnel
