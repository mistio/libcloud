import os
import sys
import subprocess

from time import sleep

from general import WARNING, OKGREEN


def kubectl_context(env):
    if env not in ['vagrant/single-node', 'vagrant/multi-node']:
        print "==> Environment not supported yet", WARNING
        sys.exit(1)
    else:
        print "==> Setting kubectl context for environment %s" % env, OKGREEN

    if env == 'vagrant/single-node':
        subprocess.call("./kubectl config set-cluster vagrant-single --server=http://172.17.4.99:8080", shell=True)
        subprocess.call("./kubectl config set-credentials vagrant-admin --username=admin --password=admin", shell=True)
        subprocess.call("./kubectl config set-context vagrant-single --cluster=vagrant-single --user=vagrant-admin",
                        shell=True)
        subprocess.call("./kubectl config use-context vagrant-single", shell=True)


def kubernetes_check_status():
    result = 1
    sys.stdout.write('==> Waiting for kube-apiserver...')
    sys.stdout.flush()
    while result:
        sleep(3)
        result = subprocess.call("./kubectl version", shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        sys.stdout.write('.')
        sys.stdout.flush()
    print
    print "==> kube-apiserver is up and running", OKGREEN

    result = 1
    sys.stdout.write('==> Waiting for kubelet...')
    sys.stdout.flush()
    while result:
        sleep(3)
        result = subprocess.call("./kubectl get nodes | grep kubernetes", shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        sys.stdout.write('.')
        sys.stdout.flush()
    print
    print "==> kube-kubelet is up and running", OKGREEN

    result = 1
    sys.stdout.write('==> Waiting for Sky-DNS pods...')
    sys.stdout.flush()
    while result:
        sleep(3)
        result = subprocess.call("./kubectl get pods --namespace=kube-system | grep dns | grep Running", shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        sys.stdout.write('.')
        sys.stdout.flush()
    print
    print "==> Sky-DNS is up and running", OKGREEN


def check_initialized_pods():
    pods = os.popen("./kubectl get pods").read()
    print pods

    while "0/" in pods:
        sleep(5)
        subprocess.call("clear")
        pods = os.popen("./kubectl get pods").read()
        print pods
