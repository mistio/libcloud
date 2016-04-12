from mist.core.helpers import view_config

# @view_config(route_name='scripts', request_method='POST', renderer='json')
# def add_script(request):
#     """
#     Add script to user scripts
#     ---
#     name:
#       type: string
#     script:
#       type: string
#       required: true
#     location_type:
#       type: string
#       required: true
#     entrypoint:
#       type: string
#     exec_type:
#       type: string
#       required: true
#     description:
#       type: string
#     """
# @view_config(route_name='api_v1_templates', request_method='POST',
#              renderer='json')
# @view_config(route_name='templates', request_method='POST', renderer='json')
# def add_template(request):
#     """
#     Add template to user/org templates
#     ---
#     name:
#       type: string
#       required: true
#     template:
#       type: string
#       required: true
#     location_type:
#       type: string
#       required: true
#     entrypoint:
#       type: string
#     exec_type:
#       type: string
#       required: true
#     description:
#       type: string
#     """
#     auth_context = auth_context_from_request(request)
#     template_tags = auth_context.get_tags("template", "add")
#     if template_tags is None:
#         raise UnauthorizedError()
#     params = params_from_request(request)
#     required_params = ('name', 'template', 'location_type', 'exec_type')
#     optional_params = ('entrypoint', 'description')
#     for key in required_params:
#         if not params.get(key):
#             raise RequiredParameterMissingError(key)
#         kwargs[key] = params.get(key)
#     for key in optional_params:
#         if params.get(key):
#             kwargs[key] = params.get(key)
#     template = Template(owner=auth_context.owner, **kwargs)
#     template.save()
#     return template.get_public_view()


# @view_config(route_name='template', request_method='GET', renderer='json')
# def show_template(request):
#     """Show template details and job history"""
#     user = user_from_request(request)
#     template_id = request.matchdict['template_id']
#     try:
#         template = Template.objects.get(user_id=user.get_id(), id=template_id)
#     except:
#         raise NotFoundError("Template not found")
#     jobs = mist.core.helpers.get_stories(
#         'job', user.email, template_id=template_id
#     )
#     ret_dict['jobs'] = [job['job_id'] for job in jobs]
#     return ret_dict



# @view_config(route_name='template', request_method='PUT', renderer='json')
# def edit_template(request):
#     """Edit template (rename only as for now)"""
#     template_id = request.matchdict['template_id']
#     new_name = params_from_request(request).get('new_name')
#     new_description = params_from_request(request).get('new_description')
#     if not new_name:
#         raise RequiredParameterMissingError("new_name")

#     user = user_from_request(request)
#     try:
#         template = Template.objects.get(user_id=user.get_id(), id=template_id)
#         template.name = new_name
#         if new_description:
#             template.description = new_description
#         template.save()
#     except:
#         raise NotFoundError("Template not found")
#     ret = {'new_name': new_name}
#     if isinstance(new_description, basestring):
#         ret['new_description'] = new_description
#     return ret


# @view_config(route_name='template', request_method='POST', renderer='json')
# def run_template(request):
#     """Start a template job to run the template"""
#     user = user_from_request(request)
#     template_id = request.matchdict['template_id']
#     params = params_from_request(request)
#     inputs = params.get("inputs", "")
#     try:
#         Template.objects.get(user_id=user.get_id(), id=template_id)
#     except:
#         raise NotFoundError("Template not found")
#     job_id = mist.core.methods.run_template(user, template_id, inputs)
#     return {'job_id': job_id}


# @view_config(route_name='stack', request_method='POST', renderer='json')
# def create_stack(request):
#     """Start a template job to run the template"""
#     user = user_from_request(request)
#     params = params_from_request(request)
#     template_id = params.get('template_id')
#     if not template_id:
#         raise RequiredParameterMissingError("template_id")
#     deploy_now = params.get("deploy")
#     if deploy_now:
#         inputs = params.get("inputs", "")
#         if not inputs:
#             raise RequiredParameterMissingError("inputs")
#     try:
#         Template.objects.get(user_id=user.get_id(), id=template_id)
#     except:
#         raise NotFoundError("Template not found")
#     job_id = mist.core.methods.run_template(user, template_id, inputs)
#     return {'job_id': job_id}


#####################
##Orchestration API##
#####################

# $add_template
## [post] /templates
### ~scripts
import uuid
import mist.core.orchestration.methods as methods
from mist.core.auth.methods import auth_context_from_request
from mist.core.helpers import params_from_request
from mist.core.exceptions import NotFoundError, UnauthorizedError, RequiredParameterMissingError

from mist.core.orchestration.models import Template


@view_config(route_name='api_v1_templates', request_method='POST',
             renderer='json')
@view_config(route_name='templates', request_method='POST', renderer='json')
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
    auth_context = auth_context_from_request(request)
    template_tags = auth_context.get_tags("template", "add")
    if template_tags is None:
        raise UnauthorizedError()
    params = params_from_request(request)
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
    template.save()
    # template = methods.analyze_template(template)
    return {"template": template.as_dict()}




# $remove_template
## [delete] /templates

@view_config(route_name='api_v1_template', request_method='DELETE', renderer='json')
@view_config(route_name='template', request_method='DELETE', renderer='json')
def delete_template(request):
    """Delete template
    ---
    template_id:
      type: string
    """
    auth_context = auth_context_from_request(request)
    template_tags = auth_context.get_tags("template", "remove")
    if template_tags is None:
        raise UnauthorizedError()
    template_id = request.matchdict['template_id']
    try:
        template = Template.objects.get(owner=auth_context.owner, id=template_id)
        template.delete()
    except:
        raise NotFoundError("Template not found")
    return {"ok": True}


# $list_templates
## [get] /templates
### ~scripts

@view_config(route_name='api_v1_templates', request_method='GET', renderer='json')
@view_config(route_name='templates', request_method='GET', renderer='json')
def list_templates(request):
    """List user templates"""
    auth_context = auth_context_from_request(request)
    template_tags = auth_context.get_tags("template", "read")
    if template_tags is None:
        raise UnauthorizedError()
    templates = []
    # FIX: A filtered template list must be called
    for template in Template.objects(owner=auth_context.owner):
        sdict = template.as_dict()
        templates.append(sdict)
    return templates

# $show_template
## [get] /template/{template_id}
### ~scripts

@view_config(route_name='api_v1_template', request_method='GET', renderer='json')
@view_config(route_name='template', request_method='GET', renderer='json')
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
    ret_dict = {"template": template.as_dict()}
    jobs = mist.core.helpers.get_stories(
        'job', owner.id, template_id=template_id
    )
    ret_dict['jobs'] = [job['job_id'] for job in jobs]
    return ret_dict



# $update_template
## [put] /templates
### ~scripts


# $show_template
## [get] /template/{template_id}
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


