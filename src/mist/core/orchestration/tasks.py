"""Tasks related to orchestration."""

import re
import time
import uuid
import requests
import tempfile
import subprocess
import os
import json
import dsl_parser.parser as parser

from mist.core import config

from mist.core.orchestration.models import Template, Stack



from celery.exceptions import SoftTimeLimitExceeded
from mist.io.tasks import app

from mist.core.user.models import User, Owner
import mist.core.helpers

import mist.io.methods


import logging
logging.basicConfig(level=config.PY_LOG_LEVEL,
                    format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)
log = logging.getLogger(__name__)



@app.task
def run_workflow(owner, stack_id, workflow='install', workflow_inputs=None, job_id='',
                 action_prefix=''):

    if not isinstance(owner, Owner):
        if isinstance(owner, basestring):
            if '@' in owner:
                owner = User.objects.get(email=owner)
            else:
                owner = Owner.objects.get(id=owner)

    stack = Stack.objects.get(owner=owner, id=stack_id)
    stack.status = "start_creation"
    template = stack.template
    inputs = stack.inputs
    ret = {
        'job_id': job_id or uuid.uuid4().hex,
        'owner_id': owner.id,
        'template_id': template.id,
        'inputs': inputs,
        'command': '',
        'stdout': '',
        'exit_code': '',
        'wrapper_stdout': '',
        'extra_output': '',
        'error': False,
    }
    started_at = time.time()
    try:
        if template.location_type == 'inline':
            path = "/tmp/mist_template_%s" % ret['job_id']
            source = template.template
        elif template.location_type == 'github':
            repo = template.template.replace("https://github.com/", "")
            repo = repo.split("#")
            if len(repo)>1:
                branch = repo[1]
            else:
                branch = "master"
            repo = repo[0]
            if repo.endswith("/"):
                repo = repo.rstrip("/")
            path = 'https://api.github.com/repos/%s/tarball' % repo
            token = config.GITHUB_BOT_TOKEN
            if token:
                headers = {'Authorization': 'token %s' % token}
            else:
                headers = {}
            resp = requests.get(path, headers=headers,
                                allow_redirects=False)
            if resp.ok and resp.is_redirect and 'location' in resp.headers:
                path = resp.headers['location']
                if branch != "master" and path.endswith("master"):
                    path = path.replace("master", branch)

        else:  # url
            path = template.template
        wparams = ['src/run_script/execute_workflow.py']
        wparams.append("-v")
        if inputs:
            wparams.append("-p")
            wparams.append(json.dumps(inputs))
        if template.entrypoint:
            wparams.append("-f")
            wparams.append(template.entrypoint)
        if workflow:
            wparams.append("-w")
            wparams.append(workflow)
        if stack.node_instances:
            wparams.append("-i")
            wparams.append(json.dumps(stack.node_instances))
        if workflow_inputs:
            wparams.append("-e")
            wparams.append(json.dumps(workflow_inputs))

            # for instance in stack.node_instances:
            #     wparams.append(json.dumps(instance))
        wparams.append(path)
        ret['command'] = " ".join(wparams)
    except Exception as exc:
        ret['error'] = str(exc)
    mist.core.helpers.log_event(
        event_type='job', action=action_prefix + 'template_started', **ret
    )
    log.info('Stack creation started: %s', ret)
    if not ret['error']:
        try:
            try:
                exit_code = 0
                wstdout = subprocess.check_output(wparams)
            except subprocess.CalledProcessError as exc:
                wstdout = exc.output
                exit_code = exc.returncode
            wstdout = wstdout.encode('utf-8', 'ignore')
            wstdout = wstdout.replace('\r\n', '\n').replace('\r', '\n')
            ret['wrapper_stdout'] = wstdout
            ret['exit_code'] = exit_code
            ret['stdout'] = wstdout
            stack.node_instances = []
            try:
                parts = re.findall(r'-----part-([^-]*)-([^-]*)-----\n(.*?)-----part-end-\2-----\n',
                                   wstdout, re.DOTALL)
                if parts:
                    randid = parts[0][1]
                    for part in parts:
                        if part[1] != randid:
                            raise Exception('Different rand ids')
                    for part in parts:
                        if part[0] == 'template':
                            ret['stdout'] = part[2]
                        elif part[0] == 'outfile':
                            ret['extra_output'] = part[2]
                        elif part[0] == "cloudifyinstance":
                            inst = json.loads(part[2])
                            stack.node_instances.append(inst)
            except Exception as exc:
                print "#"*11
                print exc
                pass
            if exit_code > 0:
                ret['error'] = 'Template exited with return code %s' % exit_code
        except SoftTimeLimitExceeded:
            ret['error'] = 'Template execution time limit exceeded'
        except Exception as exc:
            ret['error'] = str(exc)
    stack.save()
    mist.core.helpers.log_event(event_type='job',
                                action=action_prefix + 'template_finished',
                                **ret)
    if ret['error']:
        stack.status = "Error: %s" % ret
        log.info('Stack creation failed: %s', ret)
    else:
        stack.status = "Success: %s" % ret
        log.info('Stack creation succeeded: %s', ret)
    stack.save()
    ret['started_at'] = started_at
    ret['finished_at'] = time.time()
    title = "Execution of '%s' template " % template.name
    title += "failed" if ret['error'] else "succeeded"
    if workflow == "uninstall":
        stack.delete()
    mist.io.methods.notify_user(
        owner, title,
        command=ret['command'],
        output=ret['stdout'],
        duration=ret['finished_at'] - ret['started_at'],
        retval=ret['exit_code'],
        error=ret['error'],
    )
    if ret['error']:
        title += " for owner %s" % owner.id
        mist.io.methods.notify_admin(
            title, "%s\n\n%s" % (ret['stdout'], ret['error'])
        )
    return ret
