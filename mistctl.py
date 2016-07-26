#!/usr/bin/env python
# PYTHON_ARGCOMPLETE_OK

import os
import sys
import fileinput
import tempfile
import subprocess
import argparse
import shutil

from ctl.general import DEFAULTS
from ctl.general import check_tools

try:
    import argcomplete
    argcomplete_present = True
except ImportError:
    argcomplete_present = False


def _replace_in_file(file, find_exp, replace_exp):
    for line in fileinput.input(file, inplace=1):
        if find_exp in line:
            line = line.replace(find_exp, replace_exp)
        sys.stdout.write(line)


def replace_in_files(tag, uwsgi_replicas, sockjs_replicas, celery_replicas, temp_dir):
    core_path = os.path.join(temp_dir, 'core')
    file_names = os.listdir(core_path)
    files = []
    for file in file_names:
        files.append(os.path.join(core_path, file))


    for file in files:
        _replace_in_file(file, 'REPLACE_TAG', tag)
        _replace_in_file(file, 'REPLACE_CELERY_REPLICAS', str(celery_replicas))
        _replace_in_file(file, 'REPLACE_SOCKJS_REPLICAS', str(sockjs_replicas))
        _replace_in_file(file, 'REPLACE_UWSGI_REPLICAS', str(uwsgi_replicas))

    print "[OK] Replaced in files"


def use_context(context_name):
    error = subprocess.call("kubectl config use-context %s" % context_name, shell=True)
    if error:
        print "[Error] Can use context: %s" % context_name
        sys.exit(error)


def rolling_update(temp_dir):
    error = subprocess.call('kubectl apply -f %s' % os.path.join(temp_dir, 'core'), shell=True)
    if error:
        print "[Error] While rolling update"
        sys.exit(error)
    else:
        print "[OK] Rolling update finished. Enjoy!"


def main():
    check_tools()
    main_parser = argparse.ArgumentParser(description="Command and Conquer our cluster")
    # subparsers = main_parser.add_subparsers(help='Cluster to use', dest='cluster')
    available_environments = DEFAULTS.keys()
    main_parser.add_argument('cluster', help="Cluster to use", choices=available_environments)
    main_parser.add_argument('tag', help="Tag/version to deploy")
    main_parser.add_argument('--context-name', help="Override default context_name")
    main_parser.add_argument('--uwsgi-replicas', help="Override default uwsgi replicas", type=int)
    main_parser.add_argument('--sockjs-replicas', help="Override default sockjs replicas", type=int)
    main_parser.add_argument('--celery-replicas', help="Override default celery replicas", type=int)

    args = main_parser.parse_args()
    if argcomplete_present:
        argcomplete.autocomplete(main_parser)

    cluster = args.cluster
    context_name = args.context_name or DEFAULTS[cluster]['context_name']
    use_context(context_name)

    temp_dir = tempfile.mkdtemp()
    print "[OK] Using temp directory: %s" % temp_dir
    shutil.copytree('kubernetes/deployments/core', os.path.join(temp_dir, 'core'))
    print "[OK] Copied files to %s " % os.path.join(temp_dir, 'core')

    uwsgi_replicas = args.uwsgi_replicas or DEFAULTS[cluster]['uwsgi_replicas']
    celery_replicas = args.celery_replicas or DEFAULTS[cluster]['celery_replicas']
    sockjs_replicas = args.sockjs_replicas or DEFAULTS[cluster]['sockjs_replicas']

    replace_in_files(args.tag, uwsgi_replicas, sockjs_replicas, celery_replicas, temp_dir)

    rolling_update(temp_dir)

if __name__ == "__main__":
    main()
