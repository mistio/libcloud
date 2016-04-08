import random
from time import time

names_is_imported = True

try:
    import names
except ImportError:
    print "Could not import 'names' module"
    names_is_imported = False
    pass

from mist.core.user.models import User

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
    if names_is_imported:
        user.first_name = names.get_first_name()
        user.last_name = names.get_last_name()
    else:
        user.first_name = 'Phil'
        user.last_name = 'Latio'
    host = "%s%d" % (user.first_name.lower(), random.randint(0, 10000))
    domain = EMAIL_PROVIDERS[random.randrange(0, len(EMAIL_PROVIDERS))]
    user.email = "%s@%s" % (host, domain)
    user.status = "confirmed"
    user.registration_date = time() - random.randint(0, 60 * 60 * 24 * 365)
    # this is the hash of the "bla" password
    user.password = '$pbkdf2-sha512$20000$0DoH4Nx7L0WIkRKCsJbSWg$x5n9fHewtrqYt5/TF5Rq7IM/EfLIsAG434Ri1tXeq5Amfd15MX1ikpk//o8e1RL9OBjpmc/fAYzi/Hxg4x1pSg'
    user.create()
    user = User.get_from_field(user, 'email', "%s@%s" % (host, domain))
    if user is not None:
        print "Added user with email %s and password %s" % (user.email, user.password)
    else:
        print "User could not be inserted to the database"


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
