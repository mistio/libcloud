import sys


if len(sys.argv) > 1:
    from mist.core.user.models import User
    email = sys.argv[1]
    print "Setting beta_access flag to user with email '%s'..." % email
    user = User.objects.get(email=email)
    user.beta_access = True
    user.save()
else:
    print >> sys.stderr, "Usage: %s EMAIL" % sys.argv[0]
    sys.exit(1)
