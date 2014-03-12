import random
from time import time
import sys

try:
    import names
except ImportError:
    print "Could not import 'names' module"
    sys.exit()

from mist.core.model import User


EMAIL_PROVIDERS = [
    'gmail.com',
    'yahoo.com',
    'hotmail.com',
    'live.com',
    'aol.com',
    'mist.io',
    'mail.ntua.gr',
    'riseup.net',
    'espiv.net',
    'otenet.gr',
    'hol.gr',
    'cyta.gr',
]


def add_user():
    user = User()
    user.first_name = names.get_first_name()
    user.last_name = names.get_last_name()
    host = "%s%d" % (user.first_name.lower(), random.randint(0, 10000))
    domain = EMAIL_PROVIDERS[random.randrange(0, len(EMAIL_PROVIDERS))]
    user.email = "%s@%s" % (host, domain)
    user.status = "confirmed"
    user.registration_date = time() - random.randint(0, 60 * 60 * 24 * 365)
    user.create()


if __name__ == "__main__":
    while True:
        resp = raw_input("How many users would you like to create? ")
        try:
            num = int(resp)
        except ValueError:
            print "%s is not an integer, try again." % resp
        else:
            break
    for i in range(num):
        add_user()
