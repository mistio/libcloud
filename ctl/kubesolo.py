import os
import subprocess

from general import OKGREEN, WARNING, ATTENTION, END, HOME
from general import yes_no_input




def check_kubesolo():
    try:
        kubesolo_exists = subprocess.check_output([HOME + "/kube-solo/bin/corectl", "ps"])
    except:
        return False

    if kubesolo_exists:
        print "==> Kube-solo found", OKGREEN

    if '4 vCPU' in kubesolo_exists and '3072 RAM' in kubesolo_exists:
        print "==> VM specs", OKGREEN
    else:
        f = open(HOME + "/kube-solo/settings/k8solo-01.toml", "r")
        filedata = f.read()
        f.close()

        if 'cpus = 2' in filedata:
            print ATTENTION, "==> Setting vCPUs to 4", OKGREEN
            filedata = filedata.replace('cpus = 2', 'cpus = 4')

        if 'memory = "2048"' in filedata:
            print ATTENTION, "==> Setting RAM to 3072", OKGREEN
            filedata = filedata.replace('memory = "2048"', 'memory = "3072"')

        f = open(HOME + "/kube-solo/settings/k8solo-01.toml", "w")
        f.write(filedata)
        f.close()

    if '3072 RAM' not in kubesolo_exists:
        print ATTENTION, "==> Setting RAM to 3072", OKGREEN

    return True


def kubesolo(env, action, interactive=False):
    if action == 'up':
        subprocess.call("cd `cat ~/kube-solo/.env/resouces_path` && ./reload.command && cd -", shell=True)
    elif action.startswith('ssh'):
        action = action.replace('ssh -c', 'ssh k8solo-01')
        subprocess.call("~/kube-solo/bin/corectl %s" % action, shell=True)
    return
