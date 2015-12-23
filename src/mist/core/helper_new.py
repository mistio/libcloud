import yaml
from mist.core.swagger.models import Swagger
def swagIt():
    try:
        swag = Swagger.objects.get(version = "latest")
    except:
        swag = Swagger()
        swag.spec = {}
    sparams = {
        "operationId": func.func_name,
        "description": func.func_doc,
        "summary": " ".join(func.func_name.split("_")).title(),
        "parameters": [],
        "responses": {}
    }
    body = {
        "name": "body",
        "in": "body",
        "properties":{}
    }
    def types(p):
        if p in ["true","false"]:
            p = json.loads(p)
        return {
            str: "string",
            bool: "boolean",
            list: "array",
            dict: "object",
            unicode: "string",
            type(None): "null",
            int: "integer",
            float: "float"
        }[type(p)]

    try:
        for p in request.json_body:
            body["properties"][p] = {
                "type":types(request.json_body[p]),
                "x-ample": request.json_body[p]
            }
        sparams["parameters"].append(body)
    except:
        print "No Json Body"
    pathparams = {}
    try:
        for p in request.matchdict:
            sparams["parameters"].append({
                    "name": p,
                    "in": "path",
                    "type": types(request.matchdict[p]),
                    "required":"true",
                    "x-ample": request.matchdict[p]
                })
            pathparams[request.matchdict[p]] = p
    except:
        print "no path params"
    for p in request.headers:
        if p == "Authorization":
            sparams["security"]=[]
            sparams["security"].append({
                    "name": p,
                    "in": "header",
                    "type": types(request.headers[p]),
                    "x-ample": request.headers[p]
                })
        elif p == "Api-Version":
            sparams["parameters"].append({
                    "name": p,
                    "in": "header",
                    "type": types(request.headers[p]),
                    "x-ample": request.headers[p]
                })
    resp = {
        str(response.status_code):{
            "description": "",
            "schema": {
            }
        }
    }
    try:
        body = json.loads(response.body)
        resp[str(response.status_code)]["schema"]["type"] = types(body)
    except:
        body = ""
        resp[str(response.status_code)]["schema"]["type"] = types(response.body)
        resp[str(response.status_code)]["x-ample"] = response.body
        if len(resp[str(response.status_code)]["x-ample"]) > 120:
            resp[str(response.status_code)]["x-ample"] = resp[str(response.status_code)][
                 "x-ample"][:60] + "..." + resp[str(response.status_code)][
                                                "x-ample"][60:]
    if types(body) == "array":
        resp[str(response.status_code)]["schema"]["items"] = {
            "properties":{}
        }
        for pitem in body:
            for p in pitem:
                print "#"*100
                print types(pitem[p])
                resp[str(response.status_code)]["schema"][
                                           "items"][
                                           "properties"][
                                           p]={
                                                "type": types(pitem[p]),
                                                "x-ample": pitem[p]
                                           }
    elif types(body) == "object":
        resp[str(response.status_code)]["schema"]["properties"] = {}
        for p in body:
            resp[str(response.status_code)]["schema"][
                                       "properties"][
                                       p]={
                                            "type": types(body[p]),
                                            "x-ample": body[p]
                                       }

    sparams['responses'].update(resp)
    logreq = {
        request.method: sparams
    }
    path = request.current_route_path()
    for p in pathparams:
        path = path.replace(p,"{"+pathparams[p]+"}")
    paramet = {
            path: logreq
        }
    if path in swag.spec:
        if request.method in swag.spec[path]:
            if response.status_code not in swag.spec[path][request.method]["responses"]:
                swag.spec[path][request.method]["responses"].update(resp)
        else:
            swag.spec[path][request.method] = sparams
    else:
        print path
        swag.spec[path] = logreq

    swag.save()
    paramet = json.dumps(swag.spec)
    paramet = json.loads(paramet)
    print yaml.safe_dump(paramet,  allow_unicode=True
        , default_flow_style=False)
