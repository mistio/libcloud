import re
import time
import uuid
import requests
import StringIO

from celery.exceptions import SoftTimeLimitExceeded
from celery import group

from mist.io.tasks import app

from mist.core import config

import mist.core.methods
import mist.core.helpers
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
    if not mist.core.methods.send_email(subject, body, recipients,
                                        sender=sender, bcc=bcc, attempts=1):
        raise self.retry()
    return True


@app.task
def deploy_collectd(email, cloud_id, machine_id, extra_vars, job_id='',
                    plugins=None):
    user = mist.core.helpers.user_from_email(email)
    with user.lock_n_load():
        machine = user.clouds[cloud_id].machines[machine_id]
        machine.installation_status.state = 'installing'
        user.save()
    mist.io.helpers.trigger_session_update(user.email, ['monitoring'])

    log_dict = {
        'email': email,
        'event_type': 'job',
        'cloud_id': cloud_id,
        'machine_id': machine_id,
        'job_id': job_id or uuid.uuid4().hex,
    }
    mist.core.helpers.log_event(action='deploy_collectd_started', **log_dict)
    ret_dict = mist.io.methods.deploy_collectd(user, cloud_id, machine_id,
                                               extra_vars)
    error = False if ret_dict['success'] else (ret_dict['error_msg'] or True)
    if plugins and not error:
        for script_id in plugins:
            try:
                ret = mist.core.methods.deploy_and_assoc_python_plugin_from_script(
                    user, cloud_id, machine_id, script_id, ret_dict['host']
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

    with user.lock_n_load():
        machine = user.clouds[cloud_id].machines[machine_id]
        if ret_dict['success']:
            machine.installation_status.state = 'succeeded'
        else:
            machine.installation_status.state = 'failed'
        machine.installation_status.finished_at = time.time()
        machine.installation_status.stdout = ret_dict['stdout']
        machine.installation_status.error_msg = ret_dict['error_msg']
        user.save()
    mist.io.helpers.trigger_session_update(user.email, ['monitoring'])


@app.task
def undeploy_collectd(email, cloud_id, machine_id):
    user = mist.core.helpers.user_from_email(email)
    log_dict = {
        'email': email,
        'event_type': 'job',
        'cloud_id': cloud_id,
        'machine_id': machine_id,
        'job_id': uuid.uuid4().hex,
    }
    mist.core.helpers.log_event(action='undeploy_collectd_started', **log_dict)
    ret_dict = mist.io.methods.undeploy_collectd(user, cloud_id, machine_id)
    error = False if ret_dict['success'] else (ret_dict['error_msg'] or True)
    mist.core.helpers.log_event(action='undeploy_collectd_finished',
                                error=error,
                                stdout=ret_dict['stdout'],
                                **log_dict)


@app.task
def group_machines_actions(user_email, action, machines_per_cloud):
    glist = []
    for cloud_id, machine_id in machines_per_cloud:
        glist.append(run_machine_action.s(user_email, action, cloud_id, machine_id))
    return group(glist)()


@app.task(soft_time_limit=3600, time_limit=3630)
def run_machine_action(email, action, cloud_id, machine_id):
    user = mist.core.helpers.user_from_email(email)

    # if action in ('start', 'stop', 'reboot', 'destroy', 'resize', 'rename', 'undefine', 'suspend', 'resume'):
    if action in ('start', 'stop', 'reboot', 'destroy'):
        if action == 'start':
            mist.io.methods.start_machine(user, cloud_id, machine_id)
        elif action == 'stop':
            mist.io.methods.stop_machine(user, cloud_id, machine_id)
        elif action == 'reboot':
            mist.io.methods.reboot_machine(user, cloud_id, machine_id)
        elif action == 'destroy':
            mist.io.methods.destroy_machine(user, cloud_id, machine_id)
        # elif action == 'resize':
        #     mist.methods.resize_machine(user, cloud_id, machine_id, plan_id)
        # elif action == 'rename':
        #     mist.methods.rename_machine(user, cloud_id, machine_id, name)
        # elif action == 'undefine':
        #     mist.methods.undefine_machine(user, cloud_id, machine_id)
        # elif action == 'resume':
        #     mist.methods.resume_machine(user, cloud_id, machine_id)
        # elif action == 'suspend':
        #     mist.methods.suspend_machine(user, cloud_id, machine_id)


@app.task
def group_run_script(user_email, script_id, machines_per_cloud):
    glist = []
    for cloud_id, machine_id in machines_per_cloud:
            glist.append(run_script.s(user_email, script_id, cloud_id, machine_id))
    return group(glist)()


@app.task(soft_time_limit=3600, time_limit=3630)
def run_script(email, script_id, cloud_id, machine_id, params='', host='',
               key_id='', username='', password='', port=22, job_id='',
               action_prefix=''):
    ret = {
        'job_id': job_id or uuid.uuid4().hex,
        'email': email,
        'script_id': script_id,
        'cloud_id': cloud_id,
        'machine_id': machine_id,
        'params': params,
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
        user = mist.core.helpers.user_from_email(email)
        script = user.get_script(script_id)
        cloud = user.clouds[cloud_id]
        if not host:
            for machine in mist.io.methods.list_machines(user, cloud_id):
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
            user, cloud_id, machine_id, username, password, port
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
            wparams += " -p %s" % params
        if script.entrypoint:
            wparams += " -f %s" % script.entrypoint
        wparams += " %s" % path
        with open('src/run_script/run.py') as fobj:
            wscript = fobj.read()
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
        user, title,
        cloud_id=cloud_id,
        machine_id=machine_id,
        machine_name=machine_name,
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
