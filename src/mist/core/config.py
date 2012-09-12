EMAIL_FROM = "mist.io <bot@mist.io>"
CONFIRMATION_EMAIL_SUBJECT = "[mist.io] Confirm your registration"
CONFIRMATION_EMAIL_BODY = \
"""Hi %s,

I received a registration request to mist.io from this email address.

Public beta will open soon. To activate your account and get notified as soon as
it launches, please click on the following link:

https://mist.io/confirm?key=%s

In the meantime, stay up-to-date by following us on https://twitter.com/mist_io

This request originated from the IP address %s. If it wasn't you, simply ignore
this message.

Best regards,
The mist.io bot

--
https://mist.io
Down to earth cloud computing
"""

MAILER_SETTINGS = {
                   'mail.host'      : 'unweb.me',
                   'mail.username'  : 'bot@mist.io',
                   'mail.password'  : 'mistMY4ss',
                   'mail.tls'       : True,
                    }

BANNED_EMAIL_PROVIDERS = ['mailinator.com', 'bob.info', 'veryreallemail.com',
                          'spamherelots.com', 'putthisinyourspamdatabase.com',
                          'thisisnotmyrealemail.com', 'binkmail.com',
                          'spamhereplease.com', 'sendspamhere.com',
                          'chogmail.com', 'spamthisplease.com', 'frapmail.com',
                          'obobbo.com', 'devnullmail.com', 'dispostable.com',
                          'yopmail.com', 'soodonims.com', 'spambog.com',
                          'spambog.de', 'discardmail.com', 'discardmail.de',
                          'spambog.ru', 'cust.in', '0815.ru', 's0ny.net',
                          'hochsitze.com', 'hulapla.de', 'misterpinball.de',
                          'nomail2me.com', 'dbunker.com', 'bund.us',
                          'teewars.org', 'superstachel.de',
                          'brennendesreich.de', 'ano-mail.net',
                          '10minutemail.com', 'rppkn.com', 'trashmail.net',
                          'dacoolest.com', 'junk1e.com',
                          'throwawayemailaddress.com', 'imgv.de',
                          'spambastion.com', 'dreameheap.com', 'trollbot.org',
                          'getairmail.com', 'anonymizer.com', 'dudmail.com',
                          'scatmail.com', 'trayna.com', 'spamgourmet.com',
                          'incognitomail.org', 'mailexpire.com',
                          'mailforspam.com', 'sharklasers.com',
                          'guerillamail.com']

MEMCACHED_HOST = ['127.0.0.1:11211']

LISTEN_HOST = ('', 6543)

SESSION_OPTS = {
    'session.type': 'ext:memcached',
    'session.url': '127.0.0.1:11211',
    'session.cookie_expires': True,
}

JOBQUEUE_LIMIT = 20

SECRET = "saltypepper"

PUBLIC_KEYS = {}
#set your public keys here. Example:
PUBLIC_KEYS['user'] = "ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABAQDM4ptvXl9/+15Tq4grtiJnHEs3mQW2e76ikIcMTMjxKtZdOB5i/TSyElEtKvBJpv7Nk1OIYgmKvUTDcwwxkY2GjtagoKAaPR1r1wCvVlWYac2doL4P2D5/fsOf2uMj6+lhPYT7Ubvod2AsgJx1Tyh0OFdaPMCoZy7FR2P+fOjjC6KTMPaHyWOvEfH/rxnBpNyzezwO3keBIOG48shW6ERagg+Hy9bfqqxNziw7iCaBqUabyv5AZYNrtGqZAx/kVO4Kqob3umAPtFJu2NDFA9+ugV8edF7U8GtZUZXSwO5nO0IWvxAUrsG0IezJLR42DPm7fBdRsmfZ/Dp9R2nNZ0nr user@user"

PRIVATE_KEY = """-----BEGIN RSA PRIVATE KEY-----
MIIEowIBAAKCAQEA7qHnqOLy9hWcP5W+iADJmkIK9n5veATDf1hU2TEHyr5/gRP2
Ykto7Am7iHJdtf0ym+Y5q5fzzOdQS9AJ8mTPouHM8dXWhIkZxfrK4Ylawr/P3jBX
A6Aq2EbxYmFFTPQ5PAAEwWb9ihCt+nt1EuVbEAYgSy27KYaXJPd+mv4gmcmw24CG
0RIRPjl4t90ccf2i3FRP2Qn0SKwr3RafV7yH7xNjrT0Z49G32SBuQqhBHPUsFvxG
eoHn4LeuXs0RsPY04isQ6OxbCZw8oQp3vU7hUvJxLaIUIbL4L1jVDZ0l4Dm8ba1B
OF+VXI9ZVSEpEWVwx1TXyt0hqnknCz2nZjwVeQIBIwKCAQEAuBZ/gkiszHcSImwz
5UJvouJ9fFLoRqSWz/OvKzRzuajmBH0dJ0F801f3EXzL8sqjYlKEQospyfRFQcxf
cdi9bwX13yFNtrLn/yCN4S9x5rE59Iuw1ulFn4cvPUO5Hht8nAADqyOQYzFwROLl
SRdU4HnBJA1V3jSge5paWk8DNM1M0+aHVgcbf1vexLXQerg6bFsJVfNGRrN1iz1z
T1dmiqtj5xHNSoah8e95eva3YU97zdvakT4iBoRx4RBW/P0xc6yYgoMemwLXoOHz
75hZMr8MMUE8zaj7S/eL2DsVcrbcHELgunBde5ktaAifoxYVm1DXMFGBtDClhWNv
RRrXjwKBgQD8wSS/WQvGtTjrGS1yAr+peTXqVNmj3/rp13m3QQMMb8Ki8HCMf0iD
C04PRFu1Gd3Ur+lbGJXvXW8xsT7XHL3hbMHXoDXziPLfw8mlqcQm98U7InOtmcuy
6h8/lcsKigzDYzFYhJF7VGQEfbkYA0qtdT85EpvEm/qJsbPqPtygawKBgQDxslbf
JPOYqwS4sqeJOHUV8xoqAc8IRe6NNKwQPhjHKl+eDIYRfzAED3YD46Ru48NFI1S9
F2wFS21kUOrTTEVyK1CZgxXqftUV8EHYO8U9P1IAUBK45ZpxSwunTI7/iJVEAksk
M+ccHBjqkuscMTcGIHPwEVL3StdCC3EjbvpKqwKBgQCJNaY7/SOmYmC6I5xT1Zs+
viSVJr9KVQSNkjrCkQGnqmJYc+VTlY3DeypgDyp4QT3ofMCB6MZr/4WBYDgOYA9O
fN5B2qDx60IEcZlZ7nHMAtjIVIfwhrBocHddCCxkzpk23hN5MgXVPHDPPO9zb4BP
iMqMslSPTVwe3M9h55xXFQKBgHVlQCM91WdpAksU8kn22cjVKfclcy/nc94vhsYP
iGC8z1tlKy0R5B86taoeHKrjp/0CiD6WWQnizruyRiwdu1S18/LKpD6yogNXcHBX
i7AI0A7HzpRSQ7Ne9wgd3w5m6Wos/+0DRF4cRp3SVPBvrQL50emiA7nxJrmtyT0Y
pXS5AoGBAMB+5K4IadmBIyRuzAyScwUBk9Sy800BLabCvMfVIX9cRb+/o0k0fedi
0pROU5zeZkNATRwXyD0F3NnxW8TJcvW0xtaaqiHpSWiItqqIDY6ySb2aC4k43Dyy
0HfyGamX7rJIdcyxEzXChiG7nypZAgr6qFpsilcuChMj3kIov6c0
-----END RSA PRIVATE KEY-----"""

from libcloud.compute.types import Provider

DEFAULT_POLL_INTERVAL = 10000

PROVIDER_TITLES = {'1' : 'ec2-us-east',
                   '10': 'ec2-us-west',
                   '2' : 'ec2-eu-west',
                   '3' : 'Rackspace',
                   '23': 'Rackspace-UK',
                   '41': 'OpenStack',
}

BACKENDS = [
    {'provider' : Provider.EC2,
     'title' : 'EC2',
     'id' : 'AKIAIHIF64EDA6VJDISQ',
     'secret' : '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',
     'poll_interval' : 10000,
     'public_key': PUBLIC_KEYS['user'],
     'private_key': PRIVATE_KEY,
     'enabled': True,
     },

    {'provider' : Provider.RACKSPACE,
     'title' : 'RackSpace',
     'id' : 'unwebme',
     'secret' : 'fb68dcedaa4e7f36b5bad4dc7bc28bed',
     'poll_interval' : 10000,
     'public_key': PUBLIC_KEYS['user'],
     'private_key': PRIVATE_KEY,
     'enabled': True,
     },

#    {'provider' : Provider.OPENSTACK,
#     'title' : 'Trystack',
#     'id' : 'facebook624567501',
#     'secret' : 'j2dq5nhr',
#     'auth_url': 'https://nova-api.trystack.org:5443/v2.0',
#     'auth_version' : '2.0_password',
#     'poll_interval' : 10000,
#     'public_key': PUBLIC_KEYS['user'],
#     'private_key': PRIVATE_KEY,
#     'enabled': True,
#     },

    {'provider': Provider.LINODE,
     'title': 'Linode',
     'id': 'unwebme',
     'secret': 'RLps91fmdjkOj8x7bFjJO2lycZggNPhcS2hzmoU3H97YhjED6Crk8056F3FEoaNB',
     'poll_interval': 10000,
     'public_key': PUBLIC_KEYS['user'],
     'private_key': PRIVATE_KEY,
     'enabled': True,
     },
    ]
