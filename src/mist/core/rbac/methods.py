import mist.core.user.models
import mist.core.auth.models
import mist.core.tag.models

from mongoengine import DoesNotExist

from mist.core.exceptions import NotFoundError
from mist.core.exceptions import UnauthorizedError
from mist.core.exceptions import PolicyUnauthorizedError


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
                                            #resource_type=rtype,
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


def validate_rule_rid(rule, owner):
    if rule.rid != '':
        # this import is here because it might cause a circular dependency
        from mist.core.helpers import get_resource_model
        ResourceModel = get_resource_model(rule.rtype)
        try:
            obj = ResourceModel.objects.get(id=rule.rid)
        except DoesNotExist:
            raise NotFoundError('%s with id %s does not '
                                'exist or you are not permitted'
                                ' to use it' % (rule.rtype, rule.rid))
        # this check is used because machine model doesn't have an
        # owner field
        if obj.owner != owner:
            raise UnauthorizedError()


# SEC TODO check actual permissions
def filter_org(auth_context):
    if not auth_context.org:
        return {}

    org = auth_context.org.as_dict()

    # SEC return my teams + visible teams or all teams if owner
    teams = [team for team in org['teams'] if team['visible'] \
                or auth_context.user.id in team['members'] \
                or auth_context.is_owner()]

    # Get info about members in my teams or of all org if owner
    team_mates = set()
    for t in teams:
        for m in t['members']:
            team_mates.add(m)

    members = [m for m in org['members'] if auth_context.is_owner() \
                    or m['id'] in team_mates]
    org['teams'] = teams
    org['members'] = members

    return org
