from mist.core.orchestration.helpers import download
from mist.core.orchestration.helpers import unpack
from mist.core.orchestration.helpers import find_path
import requests
import tempfile
import os
import dsl_parser.parser as parser


from mist.core import config

# from mist.core.orchestration.models import Template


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
    machine_types = ['monitoring', 'cloud_id', 'cloud_name', 'size_id', 'image_id', 'location_id', 'networks', 'name']
    key_types = ['key_name', 'key_id']
    # types = {
    #     ("cloud_id", "cloud_name"): ["cloudsArray"],
    #     ("image_id"): ["clouds","$.cloud", "imagesArray"]
    # }
    for node in nodes:
        name = node["id"]
        mist_types = {}
        mist_types['keypairs'] = {}
        mist_types['servers'] = {}
        for cfy_type in node["type_hierarchy"]:
            if cfy_type == "cloudify.mist.nodes.KeyPair":
                mist_types['keypairs'][name] = {}
            if cfy_type == "cloudify.mist.nodes.Server":
                mist_types["servers"][name] = {}
    for node in nodes:
        name = node["id"]

        properties = node["properties"]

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

def get_workflows(parsed):
    nodes = parsed["nodes"]
    workflows = {}
    for node in nodes:
        lifecycle = node["interfaces"]["cloudify.interfaces.lifecycle"]
        for workflow in lifecycle:
            if lifecycle[workflow].get("implementation"):
                if workflow in workflows:
                    workflows[workflow]["actions"].append({
                        # lifecycle[workflow]["implementation"]: lifecycle[workflow]["inputs"],
                        "used_in": node["id"]
                    })
                else:
                    workflows[workflow] = {
                        "actions": [{
                            # lifecycle[workflow]["implementation"]: lifecycle[workflow]["inputs"],
                            "used_in": node["id"]
                        }]
                    }
    return workflows


def analyze_template(template):
    if template.exec_type == 'cloudify':
        if template.location_type == 'github':
            repo = template.template.replace("https://github.com/", "")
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
            tarball_path = 'https://api.github.com/repos/%s/tarball/master' % repo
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
        template.inputs = get_input_types(parsed)
        template.save()
        return template