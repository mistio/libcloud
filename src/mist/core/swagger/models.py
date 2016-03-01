import json

import mongoengine as me

from mist.core import config

try:
    me.connect(db='mist2', host=config.MONGO_URI)
except:
    pass

def types(p):
    if p in ["true", "false"]:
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
class Parameter(me.EmbeddedDocument):
    name = me.StringField()
    x_in = me.StringField(choices=["body", "header", "path", "query"])
    x_type = me.StringField(
        choices=["string", "integer", "float", "array", "object", "boolean"])
    required = me.BooleanField()
    example = me.DynamicField()


class Response(me.EmbeddedDocument):
    status_code = me.IntField()
    description = me.StringField()
    x_type = me.StringField(
             choices=["string", "integer", "float", "array", "object", "boolean"])
    item_type = me.StringField(
             choices=["string", "integer", "float", "array", "object", "boolean"])
    properties = me.EmbeddedDocumentListField(Parameter)
    example = me.DynamicField()

class Operation(me.EmbeddedDocument):
    operationId = me.StringField(required=True, primary_key=True)
    method = me.StringField(required=True, choices=[
                            "get", "post", "put", "delete"])
    path = me.StringField(required=True)
    summary = me.StringField()
    description = me.StringField()
    parameters = me.EmbeddedDocumentListField(Parameter)
    responses = me.EmbeddedDocumentListField(Response)

    def extract_schema(self, response, data):
        data_type = types(data)
        if data_type == "string":
            response.item_type = "string"
        if data_type == "object":
            response.item_type = "object"
            for p in data:
                response.properties.append(Parameter(name=p, x_type=types(p),
                                                     example=str(data[p])))
        return response
    def add_response(self, status_code, body):
        response = Response(status_code=status_code)
        try:
            body = json.loads(body)
            if types(body) == "array":
                response.x_type = "array"
                response = self.extract_schema(response, body[0])
            elif types(body) == "object":
                response.x_type = "object"
                response = self.extract_schema(response, body)
        except:
            response.x_type = types(body)
            response.example = body
        print response
        self.responses.append(response)

class Swagger(me.Document):
    version = me.StringField(default="latest")
    produces = me.ListField(
        me.StringField(), default=lambda: ["application/json"])
    schemes = me.ListField(me.StringField(), default=lambda: ["https", "http"])
    swagger = me.FloatField(default=2.0)
    host = me.StringField(default="192.168.64.2:30080/")
    basePath = me.StringField(default="/")
    info = me.DictField(default={
        "description": "Govern your clouds",
        "title": "Mist.io",
        "version": "1.0"
    })
    security = me.ListField(default=[{"api_token": []}])
    securityDefinitions = me.DictField(default={
        "api_token": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header"
        }})
    operations = me.EmbeddedDocumentListField(Operation)

    def paths(self):
        paths = {}
        for op in self.operations:
            schema = {"properties": {}, "type": "object"}
            parameters = []
            body = False
            params = False
            # body = {"in":"body","name":"body","schema":}
            # op = Operation.objects.get(id=str(op.id))
            for par in op.parameters:
                # par = Parameter.objects.get(id=str(par.id))
                params = True
                if par.x_in == "body":
                    if par.required:
                        if not schema.get("required"):
                            schema["required"] = []
                        schema["required"].append(par.name)
                    schema["properties"][par.name]={
                        "type": par.x_type
                    }
                    if par.x_type == "array":
                        schema["properties"][par.name]["items"] = {"type":"string"}
                    if par.example:
                        schema["properties"][par.name]["example"] = par.example
                    body = True
                else:
                    param= {
                        "name": par.name,
                        "in": par.x_in,
                        "required": par.required,
                        "type": par.x_type
                    }
                    if par.example:
                        param["example"] = par.example
                    parameters.append(param)
            path = {
                op.method: {}
            }
            if op.summary:
                path[op.method]["summary"] = op.summary
            if op.description:
                path[op.method]["description"] = op.description
            for t in ["images", "networks", "keys", "machines", "clouds"]:
                if t in op.path:
                    path[op.method]["tags"] = [t]
                    break
            if not path[op.method].get("tags"):
                path[op.method]["tags"] = ["other"]
            path[op.method]["operationId"] = op.operationId
            if params:
                if body:
                    parameters.append({
                        "in":"body",
                        "name":"body",
                        "schema":schema
                    })
                path[op.method]["parameters"] = parameters
            path[op.method]["responses"] = {"default":{"description":"Successfull Operation"}}
            for response in op.responses:
                path[op.method]["responses"][response.status_code] = {"description":""}
                if response.x_type == "string":
                    path[op.method]["responses"][response.status_code]["schema"] = {}
                    path[op.method]["responses"][response.status_code]["schema"]["type"] = "string"
                    path[op.method]["responses"][response.status_code]["schema"]["example"] = response.example
                elif response.x_type == "array":
                    path[op.method]["responses"][response.status_code]["schema"] = {"type":"array","items":{}}
                    if response.item_type == "string":
                        path[op.method]["responses"][response.status_code]["schema"]["items"]["type"] = "string"
                    elif response.item_type == "object":
                        props = {}
                        for prop in response.properties:
                            props[prop.name] = {"type":prop.x_type,"example":prop.example}
                        path[op.method]["responses"][response.status_code]["schema"]["items"]["properties"] = props
                elif response.x_type == "object":
                    props = {}
                    path[op.method]["responses"][response.status_code]["schema"] = {}
                    for prop in response.properties:
                        props[prop.name] = {"type":prop.x_type,"example":prop.example}
                    path[op.method]["responses"][response.status_code]["schema"]["type"] = "object"
                    path[op.method]["responses"][response.status_code]["schema"]["properties"] = props

            if paths.get(op.path):
                paths[op.path].update(path)
            else:
                paths[op.path] = path
        return paths
