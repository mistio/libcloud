import os
import sys


DEFAULTS = {
    'lifeofbrian': {
        'fqdn': 'lifeofbrian.ops.mist.io',
        'build_tag': 'staging',
        'context_name': 'gke_mist-ops_us-east1-c_life-of-brian',
        'sockjs_replicas': 2,
        'celery_replicas': 1,
        'uwsgi_replicas': 2
    },
    'dogfood': {
        'fqdn': 'dogfood.ops.mist.io',
        'build_tag': 'staging',
        'context_name': 'gke_mist-ops_us-east1-c_dogfood',
        'sockjs_replicas': 3,
        'celery_replicas': 2,
        'uwsgi_replicas': 3
    },
    'tesla': {
        'fqdn': 'tesla.prod.mist.io',
        'build_tag': 'staging',
        'context_name': 'gke_mist-prod_us-central1-a_tesla',
        'sockjs_replicas': 4,
        'celery_replicas': 2,
        'uwsgi_replicas': 4
    }
}


def check_tools():
    gcloud_exists = os.popen("command -v gcloud").read()
    kubectl_exists = os.popen("command -v kubectl").read()

    if not gcloud_exists:
        print "[Warning] gcloud not in PATH"
    else:
        print "[OK] gcloud found in PATH"

    if not kubectl_exists:
        print "[Error] kubectl not in PATH"
        sys.exit(666)
    else:
        print "[OK] kubectl found in PATH"
