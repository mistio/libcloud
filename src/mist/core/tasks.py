import re
import time
import uuid
import requests
import StringIO
import tempfile
import subprocess
import os
import json
import dsl_parser.parser as parser

from celery.exceptions import SoftTimeLimitExceeded
from celery import group

from mist.io.tasks import app

from mist.core.user.models import Owner
from mist.core.user.models import User
from mist.core.user.models import Organization
from mist.core.cloud.models import Cloud, Machine
from mist.core.script.models import Script
from mist.core import config

from mist.core.orchestration.models import Template, Stack

import mist.core.methods
import mist.core.helpers
import mist.core.cronjobs.models
import mist.io.methods
import mist.io.tasks
import mist.io.shell
import mist.io.helpers
from mist.io.exceptions import MistError

import logging
logging.basicConfig(level=config.PY_LOG_LEVEL,
                    format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)
log = logging.getLogger(__name__)


@app.task(bind=True, default_retry_delay=5, max_retries=3)
def send_email(self, subject, body, recipients, sender=None, bcc=None):
    if not mist.core.helpers.send_email(subject, body, recipients,
                                        sender=sender, bcc=bcc, attempts=1):
        raise self.retry()
    return True


@app.task
def deploy_collectd(owner, cloud_id, machine_id, extra_vars, job_id='',
                    plugins=None):
    if isinstance(owner, basestring) and '@' in owner:
        owner = User.objects.get(email=owner)
    else:
        owner = Owner.objects.get(id=owner)
    cloud = Cloud.objects.get(owner=owner, id=cloud_id)
    machine = Machine.objects.get(cloud=cloud, machine_id=machine_id)
    machine.installation_status.state = 'installing'
    machine.save()

    mist.io.helpers.trigger_session_update(owner, ['monitoring'])

    log_dict = {
        'owner_id': owner.id,
        'event_type': 'job',
        'cloud_id': cloud_id,
        'machine_id': machine_id,
        'job_id': job_id or uuid.uuid4().hex,
    }
    mist.core.helpers.log_event(action='deploy_collectd_started', **log_dict)
    ret_dict = mist.io.methods.deploy_collectd(owner, cloud_id, machine_id,
                                               extra_vars)
    error = False if ret_dict['success'] else (ret_dict['error_msg'] or True)
    if plugins and not error:
        for script_id in plugins:
            try:
                ret = mist.core.methods.deploy_and_assoc_python_plugin_from_script(
                    owner, cloud_id, machine_id, script_id, ret_dict['host']
                )
            except Exception as exc:
                mist.core.helpers.log_event(
                    action='deploy_collectd_python_plugin',
                    plugin_script_id=script_id, error=str(exc), **log_dict
                )
                if not error:
                    error = "Deployment of '%s' plugin failed." % script_id
            else:
                mist.core.helpers.log_event(
                    action='deploy_collectd_python_plugin',
                    plugin_script_id=script_id, metric_id=ret['metric_id'],
                    stdout=ret['stdout'], **log_dict
                )

    mist.core.helpers.log_event(action='deploy_collectd_finished',
                                error=error,
                                stdout=ret_dict['stdout'],
                                **log_dict)

    if ret_dict['success']:
        machine.installation_status.state = 'succeeded'
    else:
        machine.installation_status.state = 'failed'
    machine.installation_status.finished_at = time.time()
    machine.installation_status.stdout = ret_dict['stdout']
    machine.installation_status.error_msg = ret_dict['error_msg']
    machine.save()
    mist.io.helpers.trigger_session_update(owner, ['monitoring'])


@app.task
def undeploy_collectd(owner, cloud_id, machine_id):
    if isinstance(owner, basestring) and '@' in owner:
        owner = User.objects.get(email=owner)
    else:
        owner = Owner.objects.get(id=owner)
    log_dict = {
        'owner_id': owner.id,
        'event_type': 'job',
        'cloud_id': cloud_id,
        'machine_id': machine_id,
        'job_id': uuid.uuid4().hex,
    }
    mist.core.helpers.log_event(action='undeploy_collectd_started', **log_dict)
    ret_dict = mist.io.methods.undeploy_collectd(owner, cloud_id, machine_id)
    error = False if ret_dict['success'] else (ret_dict['error_msg'] or True)
    mist.core.helpers.log_event(action='undeploy_collectd_finished',
                                error=error,
                                stdout=ret_dict['stdout'],
                                **log_dict)


@app.task
def group_machines_actions(owner, action, name, machines_per_cloud):
    """
    Accepts a list of lists in form  cloud_id,machine_id and pass them
    to run_machine_action like a group

    :param user_email:
    :param action:
    :param name:
    :param machines_per_cloud:
    :return: glist
    """
    glist = []

    for cloud_id, machine_id in machines_per_cloud:
        glist.append(run_machine_action.s(owner.id, action, name,
                                          cloud_id, machine_id))
    return group(glist)()


@app.task(soft_time_limit=3600, time_limit=3630)
def run_machine_action(owner_id, action, name, cloud_id, machine_id):
    """
    Calls specific action for a machine and log the info
    :param email:
    :param action:
    :param name:
    :param cloud_id:
    :param machine_id:
    :return:
    """
    # user = mist.core.helpers.user_from_email(email)
    cronjob_id = mist.core.cronjobs.models.\
        UserPeriodicTask.objects.get(owner=owner_id, name=name).id

    log_dict = {
        'owner_id': owner_id,
        'event_type': 'cronjob',
        'cloud_id': cloud_id,
        'machine_id': machine_id,
        'cronjob_id': str(cronjob_id),
    }

    owner = Owner.objects.get(id=owner_id)

    if action in ('start', 'stop', 'reboot', 'destroy'):
        if action == 'start':
            mist.core.helpers.log_event(action='Start', **log_dict)
            try:
                mist.io.methods.start_machine(owner, cloud_id, machine_id)
            except Exception as exc:
                mist.core.helpers.log_event(action='Start failed',
                                            error=str(exc), **log_dict)
            else:
                mist.core.helpers.log_event(action='Start finished'
                                        , **log_dict)
        elif action == 'stop':
            mist.core.helpers.log_event(action='Stop', **log_dict)
            try:
                mist.io.methods.stop_machine(owner, cloud_id, machine_id)
            except Exception as exc:
                mist.core.helpers.log_event(action='Stop failed', error=str(exc),
                                            **log_dict)
            else:
                mist.core.helpers.log_event(action='Stop finished', **log_dict)
        elif action == 'reboot':
            mist.core.helpers.log_event(action='Reboot', **log_dict)
            try:
                mist.io.methods.reboot_machine(owner, cloud_id, machine_id)
            except Exception as exc:
                mist.core.helpers.log_event(action='Reboot failed',
                                            error=str(exc), **log_dict)
            else:
                mist.core.helpers.log_event(action='Reboot finished',
                                        **log_dict)
        elif action == 'destroy':
            mist.core.helpers.log_event(action='Destroy', **log_dict)
            try:
                mist.io.methods.destroy_machine(owner, cloud_id, machine_id)
            except Exception as exc:
                mist.core.helpers.log_event(action='Destroy failed',
                                            error=str(exc),
                                            **log_dict)
            else:
                mist.core.helpers.log_event(action='Destroy finished',
                                            **log_dict)


@app.task
def group_run_script(owner, script_id, machines_per_cloud):
    """
    Accepts a list of lists in form  cloud_id,machine_id and pass them
    to run_machine_action like a group

    :param user_email:
    :param script_id:
    :param machines_per_cloud:
    :return:
    """
    glist = []
    for cloud_id, machine_id in machines_per_cloud:
            glist.append(run_script.s(owner.id, script_id,
                                      cloud_id, machine_id))
    return group(glist)()


@app.task(soft_time_limit=3600, time_limit=3630)
def run_script(owner, script_id, cloud_id, machine_id, params='', host='',
               key_id='', username='', password='', port=22, job_id='',
               action_prefix='', su=False, env=""):
    if not isinstance(owner, Owner):
        if isinstance(owner, basestring):
            if '@' in owner:
                owner = User.objects.get(email=owner)
            else:
                owner = Owner.objects.get(id=owner)
    ret = {
        'owner_id': owner.id,
        'job_id': job_id or uuid.uuid4().hex,
        'script_id': script_id,
        'cloud_id': cloud_id,
        'machine_id': machine_id,
        'params': params,
        'env': env,
        'su': su,
        'host': host,
        'key_id': key_id,
        'ssh_user': username,
        'port': port,
        'command': '',
        'stdout': '',
        'exit_code': '',
        'wrapper_stdout': '',
        'extra_output': '',
        'error': False,
    }
    started_at = time.time()
    machine_name = ''
    try:
        cloud = Cloud.objects.get(owner=owner, id=cloud_id)
        script = Script.objects.get(owner=owner, id=script_id)
        if not host:
            for machine in mist.io.methods.list_machines(owner, cloud_id):
                if machine['id'] == machine_id:
                    ips = [ip for ip in machine['public_ips']
                           if ':' not in ip]
                    if ips:
                        host = ips[0]
                        ret['host'] = host
                    machine_name = machine['name']
                    break
        if not host:
            raise MistError("No host provided and none could be discovered.")
        shell = mist.io.shell.Shell(host)
        ret['key_id'], ret['ssh_user'] = shell.autoconfigure(
            owner, cloud_id, machine_id, username, password, port
        )
        if script.location_type == 'inline':
            path = "/tmp/mist_script_%s" % ret['job_id']
            source = script.script
            if script.exec_type == 'collectd_python_plugin':
                # wrap collectd python plugin so that it can run as script
                if not source.startswith('#!'):
                    source = '#!/usr/bin/env python\n\n' + source
                source += '\n\nprint read()\n'
            sftp = shell.ssh.open_sftp()
            sftp.putfo(StringIO.StringIO(source), path)
        elif script.location_type == 'github':
            path = 'https://api.github.com/repos/%s/tarball' % script.script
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
            path = script.script
        wparams = "-v"
        if script.exec_type == 'ansible':
            wparams += " -a"
            params = '"%s"' % params.replace('"', r'\"')
        if params:
            wparams += " -p '%s'" % params
        if env:
            wparams += " -e '%s'" % env
        if su:
            wparams += " -s"
        if script.entrypoint:
            wparams += " -f %s" % script.entrypoint
        if su:
            wparams += " -s"
        wparams += " %s" % path
        with open('src/run_script/run.py') as fobj:
            wscript = fobj.read()

        # check whether python exists

        exit_code, wstdout = shell.command("command -v python")

        if exit_code > 0:
            command = "/bin/bash %s %s" % (path, params)
            if su:
                command = 'sudo ' + command
        else:
            command = "python - %s << EOF\n%s\nEOF\n" % (wparams, wscript)
        ret['command'] = command
    except Exception as exc:
        ret['error'] = str(exc)
    event = mist.core.helpers.log_event(
        event_type='job', action=action_prefix+'script_started', **ret
    )
    log.info('Script started: %s', ret)
    if not ret['error']:
        try:
            exit_code, wstdout = shell.command(command)
            shell.disconnect()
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
                        if part[0] == 'script':
                            ret['stdout'] = part[2]
                        elif part[0] == 'outfile':
                            ret['extra_output'] = part[2]
            except Exception as exc:
                pass
            if exit_code > 0:
                ret['error'] = 'Script exited with return code %s' % exit_code
        except SoftTimeLimitExceeded:
            ret['error'] = 'Script execution time limit exceeded'
        except Exception as exc:
            ret['error'] = str(exc)
    mist.core.helpers.log_event(event_type='job',
                                action=action_prefix+'script_finished',
                                **ret)
    if ret['error']:
        log.info('Script failed: %s', ret)
    else:
        log.info('Script succeeded: %s', ret)
    ret['started_at'] = started_at
    ret['finished_at'] = time.time()
    title = "Execution of '%s' script " % script.name
    title += "failed" if ret['error'] else "succeeded"
    mist.io.methods.notify_user(
        owner, title,
        cloud_id=cloud_id,
        machine_id=machine_id,
        machine_name=machine_name,
        output=ret['stdout'],
        duration=ret['finished_at'] - ret['started_at'],
        retval=ret['exit_code'],
        error=ret['error'],
    )
    if ret['error']:
        title += " for user %s" % owner.id
        mist.io.methods.notify_admin(
            title, "%s\n\n%s" % (ret['stdout'], ret['error']), team = 'dev'
        )
    return ret


@app.task
def revoke_token(token):
    from mist.core.auth.models import AuthToken
    auth_token = AuthToken.objects.get(token=token)
    auth_token.invalidate()
    auth_token.save()



@app.task(soft_time_limit=3600, time_limit=3630)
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
