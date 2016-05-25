import requests
import tempfile
import os
import uuid
import dsl_parser.parser as parser

from mist.core import config

import mist.core.tasks as tasks
from mist.core import config

from mist.core.methods import set_tags

from mist.core.auth.models import ApiToken
from mist.core.tag.models import Tag

from mist.core.orchestration.helpers import download, unpack, find_path
from mist.core.orchestration.models import Template, Stack


# SEC
def filter_list_templates(auth_context):
    ret = []
    # FIXME: A filtered template list must be called
    for item in Template.objects(owner=auth_context.owner):
        if item.deleted:
            continue
        tags = {tag.key: tag.value
                for tag in Tag.objects(resource=Stack(id=item.id))}
        if auth_context.has_perm('stack', 'read', item.id, tags):
            ret.append(item.as_dict())
    return ret


# SEC
def filter_list_stacks(auth_context):
    ret = []
    for item in Stack.objects(owner=auth_context.owner):
        if item.deleted:
            continue
        tags = {tag.key: tag.value
                for tag in Tag.objects(resource=Stack(id=item.id))}
        if auth_context.has_perm('stack', 'read', item.id, tags):
            ret.append(item.as_dict())
    return ret


def create_stack(owner, template, name, description="", stack_tags=None):
    stack = Stack(owner=owner, template=template,
                  name=name, description=description)
    stack.save()
    if stack_tags:
        set_tags(owner, stack_tags, ['stack', stack.id])
    return stack

def docker_run(name, image, ):
    import libcloud.security
    libcloud.security.VERIFY_SSL_CERT = False;
    if config.DOCKER_CONFIG.get("key.pem") and config.DOCKER_CONFIG.get("cert.pem"):
        # tls auth, needs to pass the key and cert as files
        key_temp_file = NamedTemporaryFile(delete=False)
        key_temp_file.write(config.DOCKER_CONFIG["key.pem"])
        key_temp_file.close()
        cert_temp_file = NamedTemporaryFile(delete=False)
        cert_temp_file.write(config.DOCKER_CONFIG["cert.pem"])
        cert_temp_file.close()
        if config.DOCKER_CONFIG.get("ca.pem"):
            # docker started with tlsverify
            ca_cert_temp_file = NamedTemporaryFile(delete=False)
            ca_cert_temp_file.write(config.DOCKER_CONFIG["ca.pem"])
            ca_cert_temp_file.close()
            libcloud.security.VERIFY_SSL_CERT = True
            libcloud.security.CA_CERTS_PATH.insert(0,ca_cert_temp_file.name)
        conn = driver(host=config.DOCKER_CONFIG["host"],
                      port=config.DOCKER_CONFIG["port"],
                      key_file=key_temp_file.name,
                      cert_file=cert_temp_file.name)

        conn.create_node(name, image, command=None, hostname=None, user='',
                        detach=False, stdin_open=True, tty=True,
                        mem_limit=0, ports=None, environment=None, dns=None,
                        volumes=None, volumes_from=None,
                        network_disabled=False, entrypoint=None,
                        cpu_shares=None, working_dir='', domainname=None,
                        memswap_limit=0, port_bindings={})
    else:
        # FIX ME case of no TLS
        conn = driver(cloud.apikey, cloud.apisecret, cloud.apiurl, cloud.docker_port)



def run_workflow(owner, stack, inputs, workflow):
    job_id = uuid.uuid4().hex
    new_api_token = ApiToken()
    new_api_token.name = "stack_{0}_{1}".format(stack.name, uuid.uuid4().hex)
    new_api_token.ttl = 7200
    new_api_token.set_user(owner)
    new_api_token.save()
    stack.inputs["api_token"] = new_api_token.token
    stack.save()
    tasks.run_workflow.delay(owner.id, stack.id,
                             workflow, workflow_inputs=inputs, job_id=job_id)
    return job_id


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
            repo = repo.split("#")
            if len(repo)> 1:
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
    input_template = {
        "name": "",
        "default": "",
        "value": "",
        "description": "Some input",
        "errorMessage": "Please fill in ",
        "helptext": "",
        "show": True,
        "required": True,
        "type": "text"
    }
    anal_inputs = []
    for inp in inputs:
        inpu = input_template.copy()
        inpu["name"] = inp
        inpu["description"] = inputs[inp].get("description")
        inpu["default"] = inputs[inp].get("default")
        anal_inputs.append(inpu)
    return anal_inputs


# FIXME this is not used anywhere
def get_input_types(parsed):
    inputs = parsed["inputs"]
    for inp in inputs:
        inputs[inp]["used_in"] = []
    nodes = parsed["nodes"]
    machine_types = ['monitoring', 'cloud_id', 'cloud_name', 'size_id', 'image_id', 'location_id', 'networks', 'name']
    key_types = ['key_name', 'key_id']
    # types = {
    #     ("cloud_id", "cloud_name"): ["cloudsArray"],
    #     ("image_id"): ["clouds","$.cloud", "imagesArray"]
    # }
    for node in nodes:
        name = node["id"]
        properties = node["properties"]
        input_template = {
            "name": "",
            "default": "",
            "value": "",
            "description": "",
            "errorMessage": "",
            "helptext": "",
            "show": True,
            "required": True,
            "type": "text",
        }
        # "isLead": True,
        # "query": ["clouds", "$.cloud", "imagesArray"],
        # "showIf": {
        #     "fieldName": "cloud",
        #     "fieldExists": True
        # }

        for key in properties.keys():
            prop = properties[key]
            if isinstance(prop, basestring):
                if key in inputs:
                    input_dict = input_template.copy()
                    input_dict["name"] = key
                    inputs[key] = input_dict
                else:
                    input_dict = input_template.copy()
                    input_dict["name"] = key
                    input_dict["value"] = prop
                    inputs[key] = input_dict
                    # inputs[key] = {
                    #     "value": prop,
                    #     "used_in": [name]
                    # }
            elif isinstance(prop, dict):
                input_name = prop.get("get_input")
                if input_name:
                    if input_name in inputs:
                        input_dict = input_template.copy()
                        input_dict["name"] = input_name
                        inputs[input_name] = input_dict
                        if key == "external_resource_id":
                            if "cloudify.mist.nodes.KeyPair" in node["type_hierarchy"]:
                                inputs[input_name]["query"] = "keysArray"
                            elif "cloudify.mist.nodes.Server" in node["type_hierarchy"]:
                                inputs[input_name]["query"] = "machinesArray"
                                inputs[input_name]["showIf"] = {"fieldName": ""}
                        elif key == "use_external_resource":
                            print "fix me"
                else:
                    for p in prop:
                        if isinstance(prop[p], dict):
                            input_name = prop[p].get("get_input")
                            if input_name:
                                if input_name in inputs:
                                    inputs[input_name]["type"] = p

                                    if not (name in inputs[input_name]["used_in"]):
                                        print node["type_hierarchy"], input_name
                                        for cfy_type in node["type_hierarchy"]:
                                            if cfy_type == "cloudify.mist.nodes.KeyPair":
                                                if input_name in key_types:
                                                    inputs[input_name]["used_in"].append(name)
                                                    inputs[input_name]["owned_by"] = name
                                            if cfy_type == "cloudify.mist.nodes.Server":
                                                if input_name in machine_types:
                                                    inputs[input_name]["used_in"].append(name)
                                                    inputs[input_name]["owned_by"] = name
    return inputs


# FIXME this is not used anywhere
def create_form(parsed):
    inputs = parsed["inputs"]
    input_template = {
        "name": "",
        "default": "",
        "value": "",
        "description": "",
        "errorMessage": "",
        "helptext": "",
        "show": True,
        "required": True,
        "type": "text",
    }
    for inp in inputs:
        inputs[inp].update(input_template)
        inputs[inp]["name"] = inp
    nodes = parsed["nodes"]
    machine_vars = ['monitoring', 'cloud_name', 'size_id', 'image_id', 'location_id', 'networks', 'name']
    key_vars = ['key_name', 'key_id']

    server_types = ("cloudify.mist.nodes.KubernetesMaster",
                    "cloudify.mist.nodes.KubernetesWorker",
                    "cloudify.mist.nodes.Server")
    keypair_types = ("cloudify.mist.nodes.KeyPair")
    mist_types = {}
    mist_types['keypairs'] = {}
    mist_types['servers'] = {}
    for node in nodes:
        name = node["id"]
        if set(node["type_hierarchy"]).isdisjoint(server_types):
            mist_types["servers"][name] = {}
        elif set(node["type_hierarchy"]).isdisjoint(keypair_types):
            mist_types['keypairs'][name] = {}

    for node in nodes:
        name = node["id"]
        properties = node["properties"]
        if name in mist_types["servers"]:
            mist_type = "server"
        elif name in mist_types["keypairs"]:
            mist_type = "keypair"
        else:
            mist_type = "other"
        for prop_name in properties:
            if isinstance(properties[prop_name], dict):
                prop = properties[prop_name]
                if prop.get("get_input"):
                    if mist_type == "server":
                        if prop_name in machine_vars:
                            pass
                    elif mist_type == "keypair":
                        if prop_name in key_vars:
                            pass
                else:
                    for subprop_name in prop:
                        subprop = prop[subprop_name]
                        if subprop.get("get_input"):
                            if mist_type == "server":
                                cloud_input = prop["cloud_id"]["get_input"]
                                if subprop_name in machine_vars:
                                    pass
                            elif mist_type == "keypair":
                                if subprop_name in key_vars:
                                    pass




    #     # "isLead": True,
    #     # "query": ["clouds", "$.cloud", "imagesArray"],
    #     # "showIf": {
    #     #     "fieldName": "cloud",
    #     #     "fieldExists": True
    #     # }
    #     for key in properties.keys():
    #         prop = properties[key]
    #         if isinstance(prop, basestring):
    #             if key in inputs:
    #                 input_dict = input_template.copy()
    #                 input_dict["name"] = key
    #                 inputs[key] = input_dict
    #             else:
    #                 input_dict = input_template.copy()
    #                 input_dict["name"] = key
    #                 input_dict["value"] = prop
    #                 inputs[key] = input_dict
    #                 # inputs[key] = {
    #                 #     "value": prop,
    #                 #     "used_in": [name]
    #                 # }
    #         elif isinstance(prop, dict):
    #             input_name = prop.get("get_input")
    #             if input_name:
    #                 if input_name in inputs:
    #                     input_dict = input_template.copy()
    #                     input_dict["name"] = input_name
    #                     inputs[input_name] = input_dict
    #                     if key == "external_resource_id":
    #                         if "cloudify.mist.nodes.KeyPair" in node["type_hierarchy"]:
    #                             inputs[input_name]["query"] = "keysArray"
    #                         elif "cloudify.mist.nodes.Server" in node["type_hierarchy"]:
    #                             inputs[input_name]["query"] = "machinesArray"
    #                             inputs[input_name]["showIf"] = {"fieldName": ""}
    #                     elif key == "use_external_resource":
    #                         print "fix me"
    #             else:
    #                 for p in prop:
    #                     if isinstance(prop[p], dict):
    #                         input_name = prop[p].get("get_input")
    #                         if input_name:
    #                             if input_name in inputs:
    #                                 inputs[input_name]["type"] = p

    #                                 if not (name in inputs[input_name]["used_in"]):
    #                                     print node["type_hierarchy"], input_name
    #                                     for cfy_type in node["type_hierarchy"]:
    #                                         if cfy_type == "cloudify.mist.nodes.KeyPair":
    #                                             if input_name in key_types:
    #                                                 inputs[input_name]["used_in"].append(name)
    #                                                 inputs[input_name]["owned_by"] = name
    #                                         if cfy_type == "cloudify.mist.nodes.Server":
    #                                             if input_name in machine_types:
    #                                                 inputs[input_name]["used_in"].append(name)
    #                                                 inputs[input_name]["owned_by"] = name
    # return inputs
