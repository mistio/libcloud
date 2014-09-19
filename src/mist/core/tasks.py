import requests

from mist.io.celery_app import app

from mist.core import config

import mist.core.methods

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
    requests.delete(url, params=params)
