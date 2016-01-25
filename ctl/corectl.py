import os
import subprocess

from general import OKGREEN, WARNING, ATTENTION, END, HOME
from general import yes_no_input, which


def check_corectl():
    corectl_exists = which('corectl')
    if corectl_exists:
        print "==> corectl found", OKGREEN
    else:
        print "==> You have to install corectl first", WARNING
        sys.exit(666)
    return


def corectl(env, action, interactive=False):
    if action == 'up':
        if not os.path.exists('var_lib_docker.img'):
            print ATTENTION, "==> var_lib_docker.img not found. Creating new 16G ext4 filesystem"
            subprocess.call(['dd', 'if=/dev/zero', 'of=var_lib_docker.img',  'bs=1g', 'count=16'])
            subprocess.call(['/usr/local/Cellar/e2fsprogs/1.42.13/sbin/mke2fs',  '-t', 'ext4', '-m0', '-F', 'var_lib_docker.img'])
            subprocess.call(['/usr/local/Cellar/e2fsprogs/1.42.13/sbin/e2label', 'var_lib_docker.img', 'rkthdd'])
            print OKGREEN
        print "==> Starting VM. "
        subprocess.call(['sudo', which('corectl'), "run", "--volume", "var_lib_docker.img", "--cloud_config", "kubernetes/dev/environments/corectl/single-node/all-in-one.yaml", "--cpus", "2", "--memory", "4096", "--name", "mist-01",  "-d"])
    elif action.startswith('ssh'):
        action = action.replace('ssh -c', ' ssh mist-01')
        subprocess.call('sudo %s %s' % (which('corectl'), action), shell=True)
    return
