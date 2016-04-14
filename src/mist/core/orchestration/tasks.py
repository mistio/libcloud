"""Tasks related to orchestration."""

import re
import time
import uuid
import requests
import tempfile
import os
import dsl_parser.parser as parser

from mist.core import config

from mist.core.orchestration.models import Template



from celery.exceptions import SoftTimeLimitExceeded
from mist.io.tasks import app

import mist.core.helpers

import mist.io.methods


import logging
logging.basicConfig(level=config.PY_LOG_LEVEL,
                    format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)
log = logging.getLogger(__name__)


@app.task(soft_time_limit=3600, time_limit=3630)
def create_stack(email, template_id, inputs='', workflow= '', username='',
                 password='', job_id='', action_prefix=''):
    ret = {
        'job_id': job_id or uuid.uuid4().hex,
        'email': email,
        'template_id': template_id,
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
        user = mist.core.helpers.user_from_email(email)
        template = Template.objects.get(user_id=user.get_id(), id=template_id)
        if template.location_type == 'inline':
            path = "/tmp/mist_template_%s" % ret['job_id']
            source = template.template
        elif template.location_type == 'github':
            repo = template.template.replace("https://github.com/","")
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
        else:  # url
            path = template.template
        wparams = ['src/run_script/run.py']
        wparams.append("-v")
        if inputs:
            wparams.append("-p")
            wparams.append(inputs)
        if template.entrypoint:
            wparams.append("-f")
            wparams.append(template.entrypoint)
        wparams.append("-t")
        if workflow:
            wparams.append("-w")
            wparams.append(workflow)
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
            except Exception as exc:
                pass
            if exit_code > 0:
                ret['error'] = 'Template exited with return code %s' % exit_code
        except SoftTimeLimitExceeded:
            ret['error'] = 'Template execution time limit exceeded'
        except Exception as exc:
            ret['error'] = str(exc)
    mist.core.helpers.log_event(event_type='job',
                                action=action_prefix + 'template_finished',
                                **ret)
    if ret['error']:
        log.info('Stack creation failed: %s', ret)
    else:
        log.info('Stack creation succeeded: %s', ret)
    ret['started_at'] = started_at
    ret['finished_at'] = time.time()
    title = "Execution of '%s' template " % template.name
    title += "failed" if ret['error'] else "succeeded"
    mist.io.methods.notify_user(
        user, title,
        command=ret['command'],
        output=ret['stdout'],
        duration=ret['finished_at'] - ret['started_at'],
        retval=ret['exit_code'],
        error=ret['error'],
    )
    if ret['error']:
        title += " for user %s" % user.email
        mist.io.methods.notify_admin(
            title, "%s\n\n%s" % (ret['stdout'], ret['error'])
        )
    return ret


# @app.task(soft_time_limit=3600, time_limit=3630)
