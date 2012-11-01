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

from libcloud.compute.types import Provider

DEFAULT_POLL_INTERVAL = 10000

PROVIDER_TITLES = {'1' : 'ec2-us-east',
                   '10': 'ec2-us-west',
                   '2' : 'ec2-eu-west',
                   '3' : 'Rackspace',
                   '23': 'Rackspace-UK',
                   '41': 'OpenStack',
}

KEYPAIRS = {
    'default': ( """ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABAQDMw/hOQt2Ds7nm9B8dMHtrlZuODBzrplPkLGNFcktxcCqGzYWwExwP3cGj5kbhFb7BH8QcR8lxUQdn59C1m4yn2dV2rvCxX3F2dLbopBm3ml8sMw0xGn8z0zGyeoQ7O3955InMhTk/bgHfs2YweK+g6HRVhVsrj1a80jxGJjaLE2RTfswYcHU447F0uZWBneKUYOLmcbQzj9YZQ8tPLAGzjJDuzy06d27cry14N92R/k2r96oMBjMOT0pkIayhkHisIJv/OZix6vKzXWaAtivkE7pHUv3tIUATtzf3qRabNcA4YqTR1oELjE/IofDfp+74YGcWmPueXN63R0E/vnHF user@user""",
                 """-----BEGIN RSA PRIVATE KEY-----
                    MIIEowIBAAKCAQEAzMP4TkLdg7O55vQfHTB7a5Wbjgwc66ZT5CxjRXJLcXAqhs2F
                    sBMcD93Bo+ZG4RW+wR/EHEfJcVEHZ+fQtZuMp9nVdq7wsV9xdnS26KQZt5pfLDMN
                    MRp/M9MxsnqEOzt/eeSJzIU5P24B37NmMHivoOh0VYVbK49WvNI8RiY2ixNkU37M
                    GHB1OOOxdLmVgZ3ilGDi5nG0M4/WGUPLTywBs4yQ7s8tOndu3K8teDfdkf5Nq/eq
                    DAYzDk9KZCGsoZB4rCCb/zmYserys11mgLYr5BO6R1L97SFAE7c396kWmzXAOGKk
                    0daBC4xPyKHw36fu+GBnFpj7nlzet0dBP75xxQIDAQABAoIBABdkf/Z43xOPsbo3
                    w2IzSrZEtiupKJinPMhBZenmH8ZK2SDjU9WEqV0KqXeO9CP8tvkbJu1QKiw+5Iiz
                    S/2jUpNOaHuRir/Ito6g0NCNBr8Z7KuA/Y3RiBykkPXh1z9pEawcNr3drmeXqrEi
                    rpb1AqNwSvIGNR8p1e/mWKpu7SZAEU/4yX76CwRlwoBfNQvT004se2biIQ6uh8AN
                    tTZ+QS6W8W4stmo5Y0l5wP5GHWx/B3pGdFJBCF+eyr+Xe7mWaJH8w7TWMCmisqY7
                    HPVHGgn1KRJETINF+QuYejD7J6VWq8YZHZDxDzMmtFopsDj8ltXjuTMcQwvOUgBO
                    3zbW8oECgYEA/QvSarNo4fS0Isu+IybCuNJBIQrgX6ux8T+RvYuCg/ufeST5o253
                    MPA19TtgoSgbaAbhzWRDyGgpvFd4fHZPle1vz4tHNGMJNvPuL1ezGt5CqPTcH9u9
                    x5OwVgetb0xQtl5V8FiD6mp91/tAIoDCsKEf9xyVsVmn6NCgSpflHmECgYEAzyfe
                    73BUM3pR/h+bNuSN2V8cC3Y8oxyeYi40N0RqWTTCUTpbapTJYSWS4d2/WH/BDBnj
                    v9dGaatWm9DiYa1rjX08Cpgx0bJAD5/qvzL+gg+5yBEk0BBHHTh6ZHgXiISZtVXm
                    Ja8Ejljp1JsD1OmfDVxTyZEg3IIAbiKHHMGOZeUCgYBtp+HXO0gIIvKs4X3T3cgk
                    L3jpyLzSuKSz1shhS0OTzkadSNilaglcu7umOcT2EVtPCSxwxTJadkkfxQgBZ4O1
                    hN8fIUwJ96DWn35oJakHy6k3bmS1qZPkGKwhm9IcmQWhAeBb9v+zZdKC9e4lBYdY
                    43nmrAxyfle1HDNaH9i6AQKBgBEl2sV1RfMQ8BKaKS4NE1ToE5k7S1+xMccszfO5
                    PRhvTpqMux6CfH0HMDZ0Na+su501022A83oxzbSOQP8W7O1EbaDu4kjaeYURlswG
                    +5xmktll2edDQa/Aihkg+8m4OEUTfD6oUzc5UvnfbxzDzf+8Ic9wrQiz1jdHsmmF
                    +DSlAoGBANi8x8nr4OB83Y+z9lJVOskjIDRQNVKeYuaqc9KvS1NoTU/Y/dW5A4gE
                    sOylA/cr5x3cZLyCuJm80NcjQ/Sfd0JQh/mSEUDfE+bJaaPzaBBYWFOrSJOBFXrN
                    TuUf3IeygwxJerNnoeqX2IBf5Jr7IWDeDkGGnr43XhLRAExaSDkz
                    -----END RSA PRIVATE KEY-----"""
    )
}

BACKENDS = [

    {'provider': Provider.EC2,
     'title': 'EC2',
     'id': 'AKIAJEEPFVHHJR7GKCRA',
     'secret': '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',
     'poll_interval': 10000,
     },

    {'provider': Provider.RACKSPACE,
     'title': 'RackSpace',
     'id': 'unwebme',
     'secret': '853e73d90b5da2a19b75fbd084e043b4',
     'poll_interval': 10000,
     },

#    {'provider' : Provider.OPENSTACK,
#     'title' : 'Trystack',
#     'id' : 'facebook624567501',
#     'secret' : 'j2dq5nhr',
#     'auth_url': 'https://nova-api.trystack.org:5443/v2.0',
#     'auth_version' : '2.0_password',
#     'poll_interval' : 10000,
#     },

    {'provider': Provider.LINODE,
     'title': 'Linode',
     'id': 'unwebme',
     'secret': 'gXPO27KkUkYtiJqRgXCzBXwGuM2zpB8PQZZCaiPy0bKbVuQN18Ct1oNjXXqqVqW2',
     'poll_interval': 10000,
     },
]

MONITOR_URI = 'http://monitor.mist.io:6543'
