import time
import uuid

import requests

from mist.io.celery_app import app

from mist.core import config

import mist.core.methods
import mist.core.helpers
import mist.io.methods
import mist.io.helpers

import logging
logging.basicConfig(level=config.PY_LOG_LEVEL,
                    format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)
log = logging.getLogger(__name__)


@app.task
def cleanup_dockerjob(job_id):
    job = mist.core.model.get_ansible_job(job_id)
    job.stdout = mist.core.methods.get_docker_logs(job.dock_id)
    job.save()
    url = "%s/containers/%s" % (config.DOCKERHOST_URL, job.dock_id)
    params = {'v': 1, 'force': 1}
    mist.io.methods.notify_admin('Ansible job cleaned up: %s' % job_id,
                                 str(job.as_dict()))
    requests.delete(url, params=params)


@app.task
def deploy_collectd(email, backend_id, machine_id, extra_vars):
    user = mist.core.helpers.user_from_email(email)
    with user.lock_n_load():
        machine = user.backends[backend_id].machines[machine_id]
        machine.installation_status.state = 'installing'
        user.save()
    mist.io.helpers.trigger_session_update(user.email, ['monitoring'])

    log_dict = {
        'email': email,
        'event_type': 'job',
        'backend_id': backend_id,
        'machine_id': machine_id,
        'job_id': uuid.uuid4().hex,
    }
    mist.core.helpers.log_event(action='deploy_collectd_started', **log_dict)
    ret_dict = mist.io.methods.deploy_collectd(user, backend_id, machine_id,
                                               extra_vars)
    error = False if ret_dict['success'] else (ret_dict['error_msg'] or True)
    mist.core.helpers.log_event(action='deploy_collectd_finished',
                                error=error,
                                stdout=ret_dict['stdout'],
                                **log_dict)

    with user.lock_n_load():
        machine = user.backends[backend_id].machines[machine_id]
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
def undeploy_collectd(email, backend_id, machine_id):
    user = mist.core.helpers.user_from_email(email)
    log_dict = {
        'email': email,
        'event_type': 'job',
        'backend_id': backend_id,
        'machine_id': machine_id,
        'job_id': uuid.uuid4().hex,
    }
    mist.core.helpers.log_event(action='undeploy_collectd_started', **log_dict)
    ret_dict = mist.io.methods.undeploy_collectd(user, backend_id, machine_id)
    error = False if ret_dict['success'] else (ret_dict['error_msg'] or True)
    mist.core.helpers.log_event(action='undeploy_collectd_finished',
                                error=error,
                                stdout=ret_dict['stdout'],
                                **log_dict)
