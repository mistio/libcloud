import os
import re
import sys
import subprocess

from time import sleep

from general import yes_no_input, get_ipaddr
from general import WARNING, OKGREEN, K8S_VERSION, OS_SYSTEM, ATTENTION, END
from general import HOME


def kubectl_context(env):
    if env not in ['vagrant/single-node', 'vagrant/multi-node', 'corectl/single-node']:
        print "==> Environment not supported yet", WARNING
        sys.exit(1)
    else:
        print "==> Setting kubectl context for environment %s, %s" % (env, get_ipaddr(env)), OKGREEN

    if env == 'vagrant/single-node':
        subprocess.call("./kubectl config set-cluster vagrant-single --server=http://%s:8080" % get_ipaddr(env), shell=True)
        subprocess.call("./kubectl config set-credentials vagrant-admin --username=admin --password=admin", shell=True)
        subprocess.call("./kubectl config set-context vagrant-single --cluster=vagrant-single --user=vagrant-admin",
                        shell=True)
        subprocess.call("./kubectl config use-context vagrant-single", shell=True)

    if env == 'corectl/single-node':
        subprocess.call("./kubectl config set-cluster corectl-single --server=http://%s:8080" % get_ipaddr(env), shell=True)
        subprocess.call("./kubectl config set-credentials corectl-admin --username=admin --password=admin", shell=True)
        subprocess.call("./kubectl config set-context corectl-single --cluster=corectl-single --user=vagrant-admin",
                        shell=True)
        subprocess.call("./kubectl config use-context corectl-single", shell=True)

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


def kubernetes_delete_old():
    print "==> Destroying old kubernetes deployment..."
    subprocess.call("./kubectl delete -f kubernetes/dev/k8s/core", shell=True)

def kubernetes_create_new():
    print "==> Initializing new kubernetes deployment..."
    subprocess.call("./kubectl create -f kubernetes/dev/k8s/core", shell=True)

def check_initialized_pods():
    pods = os.popen("./kubectl get pods").read()
    print pods

    while "0/" in pods:
        sleep(5)
        subprocess.call("clear")
        pods = os.popen("./kubectl get pods").read()
        print pods


def check_kubectl_command(interactive=False):
    if os.path.exists('kubectl'):
        version = os.popen("./kubectl version -c").read()
        if 'GitVersion:"%s"' % K8S_VERSION in version:
            print "==> Already downloaded version %s" % K8S_VERSION, OKGREEN
        else:
            if interactive:
                override = yes_no_input("==> Override existing kubectl")
                if override:
                    result = subprocess.call("wget https://storage.googleapis.com/kubernetes-release/release/%s/bin"
                                             "/%s/amd64/kubectl -O kubectl" % (K8S_VERSION, OS_SYSTEM), shell=True)
                    if not result:
                        print "==>", OKGREEN
                    else:
                        print "==>", WARNING
                else:
                    pass
    elif os.path.exists(HOME + '/kube-solo/bin/kubectl'):
        os.symlink(HOME + '/kube-solo/bin/kubectl', 'kubectl')
    else:
        subprocess.call("wget https://storage.googleapis.com/kubernetes-release/release/%s/bin"
                        "/%s/amd64/kubectl -O kubectl" % (K8S_VERSION, OS_SYSTEM), shell=True)
        print "==> Successfully downloaded kubectl version: %s" % K8S_VERSION, OKGREEN

    subprocess.call("chmod +x kubectl", shell=True)


def initialize_mist_services(interactive=False):
    initialize = False

    secrets = os.popen('./kubectl get secrets').read()
    if 'quaykey' not in secrets:
        print "==> Creating quay.io secret"
        subprocess.call("./kubectl create -f kubernetes/dev/k8s/helpers/quay_private_key.yaml", shell=True)

    initialized_pods = os.popen('./kubectl get pods').read()
    if 'uwsgi' not in initialized_pods:
        initialize = True
    if interactive:
        initialize = yes_no_input("==> Start mist.core services (%sno if already initialized%s)" % (ATTENTION, END))

    if initialize:
        print "==> Creating Kubernetes pods and services..."
        subprocess.call("./kubectl create -f kubernetes/dev/k8s/core/", shell=True, stderr=subprocess.PIPE,
                        stdout=subprocess.PIPE)
        print "==> Mist pods and services initialized", OKGREEN
    else:
        print "==> Mist pods and services initialized", OKGREEN


def initialize_monitoring_services(interactive=False):
    initialize = False

    initialized_pods = os.popen('./kubectl get pods').read()
    if 'bucky' not in initialized_pods:
        initialize = True
    if interactive:
        initialize = yes_no_input("==> Start mist.monitor services (%sno if already initialized%s)" % (ATTENTION, END))

    if initialize:
        print "==> Creating monitoring pods and services..."
        subprocess.call("./kubectl create -f kubernetes/dev/k8s/monitor/", shell=True, stderr=subprocess.PIPE,
                        stdout=subprocess.PIPE)
        print "==> Mist pods and services initialized", OKGREEN
    else:
        print "==> Mist pods and services initialized", OKGREEN


def find_pod_id(pod):
    pods = os.popen('./kubectl get pods').read()
    found = re.search('%s-(?<=-)\w+' % pod, pods)
    if found:
        return found.group(0)
    else:
        return None


def logs(pod, historical=False):
    pod = find_pod_id(pod)
    if not pod:
        print "==> Could not find requested pod"
        sys.exit(1)

    args = "-f"
    if historical:
        args += "p"

    try:
        subprocess.call('./kubectl logs %s %s' % (args, pod), shell=True)
    except KeyboardInterrupt:
        pass

def pdb(pod):
    pod = find_pod_id(pod)
    if not pod:
        print "==> Pod not found"
        sys.exit(1)

    subprocess.call('./kubectl exec -it %s -- /usr/bin/telnet 127.0.0.1 4444' % pod, shell=True)


def bash(pod):
    pod = find_pod_id(pod)
    if not pod:
        print "==> Pod not found"
        sys.exit(1)

    subprocess.call('./kubectl exec -it %s -- /bin/bash' % pod, shell=True)

def generate_swagger():
    pod = find_pod_id("uwsgi")
    if not pod:
        print "==> Pod not found"
        sys.exit(1)

    subprocess.call('./kubectl exec -it %s -- python -c "from mist.core.scripts.helpers import generate_swagger; generate_swagger()"' % pod, shell=True)
