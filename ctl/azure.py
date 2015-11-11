import os
import sys
import subprocess

from general import OKGREEN, WARNING


def azure_check(env):
    base_dir = os.getcwd()
    azure_dir = os.path.join(base_dir, 'kubernetes/dev/environments/%s' % env)

    npm_exists = os.popen("which npm").read()
    if npm_exists:
        print "==> npm found", OKGREEN
    else:
        print "==> You have to install nodejs and npm", WARNING
        sys.exit(666)

    azure_cli_exists = os.popen('which azure').read()
    if azure_cli_exists:
        print "==> Azure cli found", OKGREEN
    else:
        print "==> Installing azure..."
        subprocess.call("npm install azure")
        print "==> Installed azure", OKGREEN
