from mist.io.helpers import trigger_session_update

from mist.core.helpers import view_config, get_stories
from mist.core import methods as core_methods
from mist.core.orchestration import methods
from mist.core.auth.methods import auth_context_from_request
from mist.core.methods import set_tags
from mist.core.helpers import params_from_request
from mist.core.exceptions import NotFoundError, UnauthorizedError, RequiredParameterMissingError

from mist.core.orchestration.models import Template, Stack


# SEC TODO add required permissions in docstring
@view_config(route_name='api_v1_templates', request_method='POST',
             renderer='json')
def add_template(request):
    """
    Add template to user/org templates
    ---
    name:
      type: string
      required: true
    template:
      type: string
      required: true
    location_type:
      type: string
      required: true
    entrypoint:
      type: string
    exec_type:
      type: string
      required: true
    description:
      type: string
    """
    # SEC
    auth_context = auth_context_from_request(request)
    required_tags = auth_context.get_tags("template", "add")
    # /SEC

    params = request.json_body
    required_params = ('name', 'template', 'location_type', 'exec_type')
    optional_params = ('entrypoint', 'description')
    kwargs = {}
    for key in required_params:
        if not params.get(key):
            raise RequiredParameterMissingError(key)
        kwargs[key] = params.get(key)
    for key in optional_params:
        if params.get(key):
            kwargs[key] = params.get(key)

    template = Template(owner=auth_context.owner, **kwargs)
    template = methods.analyze_template(template)
    template.save()

    set_tags(auth_context.owner, required_tags, ['template', template.id]);
    trigger_session_update(auth_context.owner, ['templates'])

    return {"template": template.as_dict()}


# SEC TODO add required permissions on docstring
@view_config(route_name='api_v1_template', request_method='DELETE',
             renderer='json')
def delete_template(request):
    """Delete template
    ---
    template_id:
      type: string
    """
    auth_context = auth_context_from_request(request)
    template_id = request.matchdict['template_id']

    # SEC require REMOVE permission on script
    template_tags = core_methods.get_template_tags(auth_context.owner, template_id)
    if not auth_context.has_perm('script', 'remove', template_id, template_tags):
        raise UnauthorizedError()
    # /SEC

    try:
        template = Template.objects.get(owner=auth_context.owner, id=template_id)
        template.update(set__deleted=True)
        trigger_session_update(auth_context.owner, ['templates'])
    except:
        raise NotFoundError("Template not found")
    return {"ok": True}


# SEC TODO add required permissions to docstring
@view_config(route_name='api_v1_templates', request_method='GET', renderer='json')
def list_templates(request):
    """List user templates"""

    # SEC
    auth_context = auth_context_from_request(request)
    # /SEC

    return methods.filter_list_templates(auth_context)


# SEC
@view_config(route_name='api_v1_stacks', request_method='GET', renderer='json')
def list_stacks(request):
    """List user stacks"""

    auth_context = auth_context_from_request(request)
    return methods.filter_list_stacks(auth_context)


# $show_template
## [get] /template/{template_id}
### ~scripts
@view_config(route_name='api_v1_template', request_method='GET', renderer='json')
def show_template(request):
    """Show template details and job history"""
    auth_context = auth_context_from_request(request)
    template_tags = auth_context.get_tags("template", "read")
    if template_tags is None:
        raise UnauthorizedError()
    template_id = request.matchdict['template_id']
    try:
        template = Template.objects.get(owner=auth_context.owner, id=template_id)
    except:
        raise NotFoundError("Template not found")
    ret_dict = template.as_dict()
    jobs = get_stories(
        'job', auth_context.owner.id, template_id=template_id
    )
    ret_dict['jobs'] = [job['job_id'] for job in jobs]
    return ret_dict


# SEC FIXME document permissions in docstring
@view_config(route_name='api_v1_stacks', request_method='POST', renderer='json')
def create_stack(request):
    """Start a template job to run the template"""
    auth_context = auth_context_from_request(request)
    params = request.json_body
    template_id = params.get('template_id')
    stack_name = params.get('name')
    stack_description = params.get('description')
    deploy = params.get("deploy")
    if not stack_name:
        raise RequiredParameterMissingError("name")
    if not template_id:
        raise RequiredParameterMissingError("template_id")
    try:
        template = Template.objects.get(owner=auth_context.owner,
                                        id=template_id)
    except:
        raise NotFoundError("Template not found")
    ret = {}

    # SEC
    stack_tags = auth_context.get_tags("stack", "create")
    stack = methods.create_stack(auth_context.owner, template,
                                 stack_name,
                                 description=stack_description,
                                 stack_tags=stack_tags)
    # /SEC

    inputs = params.get("inputs")
    if inputs:
        stack.inputs = {'install': inputs}
        stack.save()
    ret["stack"] = stack.as_dict()

    job_id = False
    if deploy:
        if not inputs:
            raise RequiredParameterMissingError("inputs")
        job_id = methods.run_workflow(auth_context.owner, stack,
                                      "install", inputs)
    if job_id:
        stack.job_id = ret['job_id'] = job_id

    stack.deploy = deploy
    stack.save()
    trigger_session_update(auth_context.owner, ['stacks'])

    return ret


# SEC FIXME implement & document permission checks
@view_config(route_name='api_v1_stack', request_method='POST', renderer='json')
def run_workflow(request):
    """Start a template job to run the template"""
    auth_context = auth_context_from_request(request)
    params = request.json_body
    stack_id = request.matchdict["stack_id"]
    try:
        stack = Stack.objects.get(owner=auth_context.owner, id=stack_id)
    except:
        raise NotFoundError("Stack not found")
    inputs = params.get("inputs", None)
    workflow = params.get("workflow")
    if not workflow:
        raise RequiredParameterMissingError("workflow")

    if inputs:
        stack.inputs[workflow] = inputs

    if workflow == "install":
        stack.deploy = True

    ret = {}
    ret["job_id"] = methods.run_workflow(auth_context.owner, stack,
                                         workflow, inputs)
    stack.job_id = ret["job_id"]
    stack.save()

    return ret


# SEC FIXME document permission checks
@view_config(route_name='api_v1_stack', request_method='DELETE', renderer='json')
def delete_stack(request):
    """Start a template job to run the template"""
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)
    stack_id = request.matchdict["stack_id"]
    stack_tags = core_methods.get_stack_tags(auth_context.owner, stack_id)
    # SEC require REMOVE permission on script
    if not auth_context.has_perm('stack', 'remove', stack_id, stack_tags):
        raise UnauthorizedError()
    # /SEC

    try:
        stack = Stack.objects.get(owner=auth_context.owner, id=stack_id)
    except:
        raise NotFoundError("Stack not found")
    inputs = params.get("inputs", {})
    ret = {}
    ret["job_id"] = methods.run_workflow(auth_context.owner, stack,
                                         "uninstall", inputs)
    stack.update(set__deleted=True)
    trigger_session_update(auth_context.owner, ['stacks'])

    return ret


@view_config(route_name='api_v1_stack', request_method='GET', renderer='json')
def show_stack(request):
    """Start a template job to run the template"""
    auth_context = auth_context_from_request(request)
    params = params_from_request(request)
    stack_id = request.matchdict["stack_id"]
    try:
        stack = Stack.objects.get(owner=auth_context.owner, id=stack_id)
    except:
        raise NotFoundError("Stack not found")
    inputs = params.get("inputs", {})

    return stack.as_dict()


# $update_template
## [put] /templates
### ~scripts



# $create_stack
## [post] /stacks
### [%template_id]

# $deploy_stack , $run_workflow("install")
## [put] /stack/{stack_id}/install
### [inputs]

# $run_workflow
## [put] /stack/{stack_id}/{workflow}

# $show_stack

# $delete_stack , $run_workflow("uninstall")
## [delete] /stack/{stack_id}/uninstall
## [get] /stack/{stack_id}

# $list_stacks
## [get] /stacks
# $edit_stack
