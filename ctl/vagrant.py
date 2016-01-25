import os
import subprocess
from general import OKGREEN, WARNING, ATTENTION, END
from general import yes_no_input


def check_vagrant():
    vag_exists = os.popen("which vagrant").read()
    if vag_exists:
        print "==> Vagrant found", OKGREEN
    else:
        print "==> You have to install vagrant first", WARNING
        sys.exit(666)

    installed_plugins = os.popen("vagrant plugin list").read()

    # Check vagrant-triggers
    if "vagrant-triggers" in installed_plugins:
        print "==> vagrant-triggers plugin found", OKGREEN
    else:
        subprocess.call("vagrant plugin install vagrant-triggers", shell=True)

    return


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
