import os
import subprocess
from general import OKGREEN, WARNING, ATTENTION, END
from general import yes_no_input


def vagrant(env, actions, interactive=False):
    base_dir = os.getcwd()
    vagrant_dir = os.path.join(base_dir, 'kubernetes/dev/environments/%s' % env)
    override = True

    if 'up' in actions:
        result = subprocess.call("cd %s && vagrant %s | grep running && cd -" % (vagrant_dir, 'status'), shell=True)
        if not result:
            if interactive:
                override = yes_no_input("==> Vagrant already up, launch another one (%sNOT ADVISED%s)"
                                        % (ATTENTION, END))
            else:
                print "==> Vagrant already up", OKGREEN
                override = False
        else:
            override = True

    if override:
        result = subprocess.call("cd %s && vagrant %s && cd -" % (vagrant_dir, actions), shell=True)
        if not result:
            pass
        else:
            print "==>", WARNING
    else:
        return
