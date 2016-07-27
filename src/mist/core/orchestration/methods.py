import os
import uuid
import time
import tempfile
import logging
import json

import requests

import dsl_parser.parser as parser

from libcloud.compute.types import Provider
from libcloud.compute.providers import get_driver

from mist.io import helpers as io_helpers
from mist.core import config
from mist.core import helpers as core_helpers
from mist.core.methods import set_tags
from mist.core.auth.models import ApiToken
from mist.core.tag.models import Tag

from mist.core.orchestration.helpers import download, unpack, find_path
from mist.core.orchestration.models import Template, Stack


log = logging.getLogger(__name__)


# SEC
def filter_list_templates(auth_context):
    ret = []
    for item in Template.objects(owner=auth_context.owner):
        if item.deleted:
            continue
        try:
            auth_context.check_perm('template', 'read', item.id)
            ret.append(item.as_dict())
        except:
            continue
    return ret


# SEC
def filter_list_stacks(auth_context):
    ret = []
    for item in Stack.objects(owner=auth_context.owner):
        if item.deleted:
            continue
        try:
            auth_context.check_perm('stack', 'read', item.id)
            ret.append(item.as_dict())
        except:
            continue
    return ret


def create_stack(owner, template, name, description="", stack_tags=None):
    stack = Stack(owner=owner, template=template,
                  name=name, description=description)
    stack.save()
    if stack_tags:
        set_tags(owner, stack_tags, ['stack', stack.id])
    return stack


def docker_run(name, image, env, command):
    if config.DOCKER_TLS_KEY and config.DOCKER_TLS_CERT:
        # tls auth, needs to pass the key and cert as files
        key_temp_file = tempfile.NamedTemporaryFile(delete=False)
        key_temp_file.write(config.DOCKER_TLS_KEY)
        key_temp_file.close()
        cert_temp_file = tempfile.NamedTemporaryFile(delete=False)
        cert_temp_file.write(config.DOCKER_TLS_CERT)
        cert_temp_file.close()
        if config.DOCKER_TLS_CA:
            # docker started with tlsverify
            ca_cert_temp_file = tempfile.NamedTemporaryFile(delete=False)
            ca_cert_temp_file.write(config.DOCKER_TLS_CA)
            ca_cert_temp_file.close()
        driver = get_driver(Provider.DOCKER)
        conn = driver(host=config.DOCKER_IP,
                      port=config.DOCKER_PORT,
                      key_file=key_temp_file.name,
                      cert_file=cert_temp_file.name,
                      ca_cert=ca_cert_temp_file.name)
    else:
        driver = get_driver(Provider.DOCKER)
        conn = driver(host=config.DOCKER_IP, port=config.DOCKER_PORT)

    return conn.create_node(name, image, environment=env, command=command, tty=True)


def run_workflow(auth_context, stack, workflow, inputs=None):
    job_id = uuid.uuid4().hex

    new_api_token = ApiToken()
    new_api_token.name = "stack_{0}_{1}".format(stack.name, uuid.uuid4().hex)
    new_api_token.ttl = 7200
    new_api_token.set_user(auth_context.user)
    new_api_token.org = auth_context.owner
    new_api_token.save()

    inputs = inputs or stack.inputs.get(workflow)
    if workflow == 'install':
        stack.status = "start_creation"
    else:
        stack.status = 'workflow_started'

    stack.job_id = job_id
    stack.save()

    try:
        wparams = [stack.id]
        wparams.append("-v")
        if workflow:
            wparams.append("-w")
            wparams.append(workflow)
        wparams.append("-t")
        wparams.append(new_api_token.token)
        wparams.append("-u")
        wparams.append(config.CORE_URI)
    except Exception as exc:
        log.error(str(exc))
        return False

    log.info("docker run %s %s" % (job_id, " ".join(wparams)))

    container = docker_run(name=job_id,
                           image="mist/cloudify-mist-plugin:latest",
                           env=["PARAMS=" + " ".join(wparams)],
                           command="/entry.sh")

    log_entry = {
        'job_id': job_id,
        'stack_id': stack.id,
        'container_id': container.id,
        'user_email': auth_context.user.email,
        'owner_id': auth_context.owner.id,
        'template_id': stack.template.id,
        'workflow': workflow,
        'inputs': inputs
    }

    core_helpers.log_event(
        event_type='job', action='workflow_started', **log_entry
    )

    return job_id


def finish_workflow(stack, job_id, workflow, exit_code, cmdout, error,
                    node_instances=[], outputs={}):
    prev_stack_status = stack.status

    if error:
        stack.status = 'error'
    else:
        stack.status = 'ok'

    stack.node_instances = node_instances

    if outputs:
        if not stack.outputs:
            stack.outputs = {}
        stack.outputs.update(outputs)

    stack.save()

    io_helpers.trigger_session_update(stack.owner.id, ['stacks'])

    log_entry = {
        'job_id': job_id,
        'owner_id': stack.owner.id,
        'template_id': stack.template.id,
        'workflow': workflow,
        'exit_code': exit_code,
        'cmdout': cmdout,
        'error': error
    }

    core_helpers.log_event(
        event_type='job', action='workflow_finished', **log_entry
    )

    return


def get_workflows(parsed):
    workflows = []
    for workflow_name in parsed["workflows"]:
        workflows.append({"name": workflow_name,
            "params": form_inputs(parsed["workflows"][workflow_name]["parameters"])
        })
    return workflows


def analyze_template(template):
    if template.exec_type == 'cloudify':
        if template.location_type == 'github':
            repo = template.template.replace("https://github.com/", "")
            repo = repo.split('tree/')
            if len(repo) > 1:
                branch = repo[1]
            else:
                branch = "master"
            repo = repo[0]
            if repo.endswith("/"):
                repo = repo.rstrip("/")
            sha_path = 'https://api.github.com/repos/%s/commits' % repo
            token = config.GITHUB_BOT_TOKEN
            if token:
                headers = {'Authorization': 'token %s' % token}
            else:
                headers = {}
            resp = requests.get(sha_path, headers=headers)
            resp = resp.json()
            # latest_sha = resp[0]["sha"]
            tarball_path = 'https://api.github.com/repos/%s/tarball/%s' % (repo, branch)
            resp = requests.get(tarball_path, headers=headers,
                                allow_redirects=False)
            if resp.ok and resp.is_redirect and 'location' in resp.headers:
                path = resp.headers['location']
            else:
                raise Exception("Couldn't download git project")

            tmpdir = tempfile.mkdtemp()
            os.chdir(tmpdir)
            # from run_script import download, unpack, find_path
            path = download(path)
            unpack(path, tmpdir)
            path = find_path(tmpdir, template.entrypoint)
            parsed = parser.parse_from_path(path)
        elif template.location_type == 'url':
            path = download(template.template)
            try:
                unpack(path, tmpdir)
                path = find_path(tmpdir, template.entrypoint)
            except:
                pass
            parsed = parser.parse_from_path(path)
        elif template.location_type == 'inline':
            parsed = parser.parse(template.template)
        template.workflows = get_workflows(parsed)
        template.inputs = form_inputs(parsed["inputs"])
        template.save()
        return template


def form_inputs(inputs):
    ret = []

    for i in inputs:
        ret.append({
            "name" : i,
            "description": inputs[i].get("description", ""),
            "default": inputs[i].get("default", None),
            "show": i not in ['mist_uri', 'mist_username', 'mist_password', 'mist_token'],
            "required": inputs[i].get("required", False),
            "type": "text" #inputs[i].get("type", "string")
        })

    def input_cmp(a, b):
        if 'mist_cloud' in a['name']:
            return -1
        if 'mist_cloud' in b['name']:
            return 1
        if 'mist_location' in a['name']:
            return -1
        if 'mist_location' in b['name']:
            return 1
        if 'mist_size' in a['name']:
            return -1
        if 'mist_size' in b['name']:
            return 1
        if 'mist_image' in a['name']:
            return -1
        if 'mist_image' in b['name']:
            return 1
        if a['name'].startswith('mist') and not b['name'].startswith('mist'):
            return -1
        if b['name'].startswith('mist') and not a['name'].startswith('mist'):
            return 1
        if b['name'].startswith('mist') and b['name'].startswith('mist'):
            if 'cloud' in a['name'] and 'cloud' not in b['name']:
                return -1
            if 'cloud' in b['name']:
                return 1
            if 'location' in a['name'] and 'location' not in b['name']:
                return -1
            if 'size' in a['name'] and 'size' not in b['name']:
                return -1
        return cmp(a['name'], b['name'])

    return sorted(ret, input_cmp)
