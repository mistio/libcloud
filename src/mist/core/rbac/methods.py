import mist.core.user.models
import mist.core.auth.models
import mist.core.tag.models

from mongoengine import Q
from mongoengine import DoesNotExist

from mist.core.exceptions import PolicyError
from mist.core.exceptions import NotFoundError
from mist.core.exceptions import UnauthorizedError
from mist.core.exceptions import PolicyUnauthorizedError
from mist.core.exceptions import OrganizationAuthorizationFailure


class AuthContext(object):
    def __init__(self, user, token=None):

        assert isinstance(user, mist.core.user.models.User)
        self.user = user

        self.org = None
        if token is not None:
            assert isinstance(token, mist.core.auth.models.AuthToken)
            if token.org and isinstance(token.org,
                                        mist.core.user.models.Organization):
                self.org = token.org
        self.token = token

        self.owner = self.org if self.org is not None else self.user

    def is_owner(self):
        if self.org is None:
            return True
        return self.user in self.org.teams.get(name='Owners').members

    def _raise(self, rtype, action, rid='', rtags=''):
        """Helper to raise PolicyUnauthorizedError with proper message"""
        err = "User '%s' " % self.user.email
        if self.org is not None:
            err += "of organization '%s' " % self.org.name
        err += "is NOT authorized to perform action '%s' " % action
        err += "to resources of type '%s' " % rtype
        if rid:
            err += "with id == '%s'." % rid
        elif rtags:
            err += "with tags %s." % rtags
        raise PolicyUnauthorizedError(err)

    def check_perm(self, rtype, action, rid):
        """Check if permission on resource is granted.

        If permission is not granted, raise a PolicyUnauthorizedError.

        If `rid` is None/False/'', then only check if permission is granted on
        resource type. The `rid` param doesn't have a default value for a
        reason: Since forgetting to provide it would create a security hole,
        one needs to be explicit in wanting to check permissions for a resource
        type and not a specific resource. In this case, the method will return
        the dictionary of resource tags specified in the matching policy rule.
        Otherwise it returns None.

        Note: The tags created in add/created actions should be applied by the
        calling code on the resource to be created.

        """

        # private context
        if self.org is None:
            # keep the convention of returning dict when no rid specified
            return {} if not rid else None

        # fetch rtags
        # NOTE: since resource is a GenericReference, the id is not enough,
        # we need to provide an instance of the appropriate model class
        if rid:
            from mist.core.helpers import get_resource_model
            resource = get_resource_model(rtype)(id=rid)
            rtags = {tag.key: tag.value
                     for tag in mist.core.tag.models.Tag.objects(
                                            owner=self.owner,
                                            resource_type=rtype,
                                            resource=resource)}
        else:
            rtags = self._get_matching_tags(rtype, action)

        # org context: allow if any team allows
        for team in self.org.teams:
            if self.user in team.members:
                if team.policy.has_perm(rtype, action, rid, rtags):
                    break
        else:
            # this gets executed if there's no break out of the loop
            self._raise(rtype, action, rid, rtags)

        # an optional api token policy can further restrict permissions
        if isinstance(self.token, mist.core.auth.models.ApiToken):
            if self.token.policy is not None:
                if not self.token.policy.has_perm(rtype, action, rid, rtags):
                    self._raise(rtype, action, rid, rtags)

        # if no rid specified, return tags of matching rule, else None
        return rtags if not rid else None

    def get_security_tags(self):
        security_tags = []
        for team in self.org.teams:
            for rule in team.policy.rules:
                for key, value in rule.rtags.items():
                    security_tags.append({key: value})
        return security_tags

    def _get_matching_tags(self, rtype, action):
        """
        This method will return a dict with the tags that ALLOW a user to
        perform the action for a resource of type rtype. If the user is in a
        personal context then the dict returned will be empty. If user is
        within an organizational context and there are is no policy for allowing
        that action, then the result will be based on the default operator. If
        the operator is ALLOW then an empty dict will be returned otherwise
        a ForbiddenError exception will be thrown. For now only the first rtags
        found in a rule allowing the action will be returned even if there are
        more than one rules matching in a team or more than one teams with
        rules allowing the action.
        """

        # if user is in personal context then he is allowed everything
        if not self.org:
            return {}

        # check teams where user is a member if there is one rule allowing
        # the action
        for team in self.org.teams:
            if self.user in team.members:
                matches = team.policy.get_allow_matches(rtype, action)
                if matches:
                    return matches[0].rtags or {}

        # if not found, raise
        self._raise(rtype, action)

    def serialize(self):
        """This returns the basic context info in a dict of strings and can
        safely be passed to celery tasks etc. To recreate the context, just
        feed it to AuthContext.deserialize"""
        return {
            'user_id': self.user.id,
            'token_id': self.token.id if self.token is not None else None,
        }

    @staticmethod
    def deserialize(serialized):
        if not isinstance(serialized, dict):
            raise TypeError("Expected serialized AuthContext as dict, "
                            "got %r instead." % serialized)
        user_id = serialized.get('user_id')
        token_id = serialized.get('token_id')
        user = mist.core.user.models.User.objects.get(id=user_id)
        if token_id:
            token = mist.core.auth.models.AuthToken.objects.get(id=token_id)
        else:
            token = None
        return AuthContext(user, token)


def selectively_normalize_and_validate_policy_rules(validate,
                                                    owner=None,
                                                    operator=None,
                                                    rtype=None,
                                                    action=None,
                                                    rid=None,
                                                    rtags=None):
    """
    This function by default turns off all normalization and validation so that
    the user can turn on the procedure for only the fields that he needs.

    You can optionally turn on/off a portion of the process using the settings
    dict
    """
    defaults = {
        'operator': False,
        'rtype': False,
        'action': False,
        'rtags': False,
        'rid': False,
        'tag_and_rid': False,
    }
    defaults.update(validate)
    operator, rtype, action, rid, rtags = normalize_policy_rule_fields(
        operator, rtype, action, rid, rtags, defaults
    )
    validate_policy_rule(owner, operator, rtype, rtags, action, rid, defaults)
    return operator, rtype, action, rid, rtags


def normalize_and_validate_policy_rules(owner=None,
                                        operator=None,
                                        rtype=None,
                                        action=None,
                                        rid=None,
                                        rtags=None,
                                        validate=None):
    """
    By passing the name of the value and a boolean you can turn off the process
    for any of the values. By default everything will be normalized and
    validated. If resource id is given then rtype must also be given for
    validation.
    :return: all the fields
    """
    if not validate:
        validate = {}
    operator, rtype, action, rid, rtags = normalize_policy_rule_fields(
        operator, rtype, action, rid, rtags, validate
    )
    validate_policy_rule(owner, operator, rtype, action, rid, rtags, validate)
    return operator, rtype, action, rid, rtags


def normalize_policy_rule_fields(operator, rtype, action, rid, rtags, settings):
    """
    Process all the policy rule fields into acceptable values.

    You can optionally turn on/off a portion of the process using the settings
    dict
    """

    def normalize_strings(s, error_msg):
        if s is None:
            s = ''
        elif type(s) == unicode:
            s = s.encode('ascii', 'ignore')
        elif type(operator) != str:
            raise PolicyError(error_msg)
        return s

    normalize = {
        'operator': True,
        'rtype': True,
        'action': True,
        'rtags': True,
        'rid': True,
    }
    normalize.update(settings)

    if normalize['operator']:
        operator = normalize_strings(operator, 'Rule operator must be '
                                               'unicode or string').upper()

    if normalize['rtype']:
        rtype = normalize_strings(rtype,
                                  'Rtype must be unicode or string').lower()
        rtype = '' if rtype == 'all' or rtype == '*' else rtype

    if normalize['rid']:
        rid = normalize_strings(rid, 'Resource id must be unicode or string')

    if normalize['action']:
        action = normalize_strings(action,
                                   'Action must be unicode or string').lower()
        action = '' if action == 'all' or action == '*' else action

    if normalize['rtags']:
        if rtags is None:
            rtags = {}
        elif rtags == '' or rtags == u'':
            rtags = {}
        elif type(rtags) != dict:
            raise PolicyError('Resource tags must be a dictionary')

    return operator, rtype, action, rid, rtags


def validate_policy_rule(owner, operator, rtype, action, rid, rtags, settings):
    """
    Validate the policy rule fields
    How the validity of a rule is established in no particular order:
      1) A rule can have just an operator and nothing else.
      2) The operator must be uppercase.
      3) The operator must be either ALLOW or DENY.
      4) If a rule has a resource type it must be one of:
            [cloud, machine, script, key].
      5) The action of a rule must be one of the actions in the PERMISSIONS.
      6) A rule may have either a resource id or a resource tag, none of
            them but not both of them.
      7) If a rule has a resource id then a resource type must also be provided.
      8) If a rule has a resource id the object with that id must exist and must
            be owned by the user.
      9) If a rule has a resource tag it must be a dict.
      10)If an rid is given then an rtype must also be given.
      11)If an action is given but no resource type, allowed values other than
            all are read and edit.

    You can optionally turn on/off a portion of the process using the settings
    dict. Tag and rid validation means that the combination of the values
    will be validated.
    """
    from .models import PERMISSIONS
    from mist.core.helpers import get_resource_model
    validate = {
        'operator': True,
        'rtype': True,
        'action': True,
        'rtags': True,
        'rid': True,
        'tag_and_rid': True,
    }
    validate.update(settings)

    if validate['operator']:
        if operator not in ['ALLOW', 'DENY']:
            raise PolicyError('Operator must be either ALLOW or DENY')

    if validate['rtype']:
        if rtype != '' and rtype not in PERMISSIONS.keys():
            raise PolicyError('Resource type must be one off '
                              '%s' % PERMISSIONS.keys())

    if validate['action']:
        if action != '':
            if rtype == '' and action not in ['read', 'edit']:
                raise PolicyError('Allowed actions are: All, Read and Edit')
            elif action not in PERMISSIONS[rtype]:
                raise PolicyError('This action is not allowed for this'
                                  ' resource type')

    if validate['rid']:
        if rid != '':
            if rtype == '':
                raise PolicyError('If you provide the id of the resource you'
                                  'must also provide the type of the resource')
            ResourceModel = get_resource_model(rtype)
            if rtype == 'script' or rtype == 'key':
                try:
                    ResourceModel.objects.get(Q(owner=owner) &
                                              (Q(id=rid) | Q(name=rid)))
                except DoesNotExist:
                    raise NotFoundError('%s with id %s does not '
                                        'exist' % (rtype, rid))
            else:
                try:
                    obj = ResourceModel.objects.get(id=rid)
                except DoesNotExist:
                    raise NotFoundError('%s with id %s does not '
                                        'exist or you are not permitted'
                                        ' to use it' % (rtype, rid))
                # this check is used because machine model doesn't have an
                # owner field
                if obj.owner != owner:
                    raise UnauthorizedError

    if validate['tag_and_rid']:
        if rid is not '' and len(rtags) > 0:
            raise PolicyError('You must provide either a resource id or a tag '
                              'but not both')

# SEC TODO check actual permissions
def filter_list_teams(auth_context):
    if not auth_context.org:
        return {}

    # SEC return my teams + visible teams or all teams if owner
    teams = [team.as_dict() for team in auth_context.org.teams if team.visible \
            or auth_context.user in team.members or auth_context.is_owner()]

    # Get info about members in my teams or of all org if owner
    team_mates = set()
    for t in teams:
        for m in t['members']:
            team_mates.add(m)


    members = [{ 'id': m.id,
                 'name': ('%s %s' % (m.first_name or '',
                                     m.last_name or '')).strip(),
                 'email': m.email,
                 'pending': m.status != 'confirmed'
              } for m in auth_context.org.members if auth_context.is_owner() \
                    or m.id in team_mates]


    return {'teams': teams,
            'members': members}
