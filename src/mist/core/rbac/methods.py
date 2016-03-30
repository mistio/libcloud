import mist.core.user.models
import mist.core.auth.models

from mist.core.exceptions import UserUnauthorizedError
from mist.core.exceptions import ForbiddenError


class AuthContext(object):
    def __init__(self, user, org=None, token=None):

        assert isinstance(user, mist.core.user.models.User)
        self.user = user

        if org is not None:
            assert isinstance(org, mist.core.user.models.Organization)
            if user not in org.members:
                raise UserUnauthorizedError()
        self.org = org

        if token is not None:
            assert isinstance(token, mist.core.auth.models.AuthToken)
        self.token = token

        self.owner = org if org is not None else user

    def is_owner(self):
        if self.org is None:
            return True
        return self.user in self.org.teams.get(name='Owners').members

    def has_perm(self, rtype, action, rid='', rtags=None):
        # private context
        if self.org is None:
            return True

        allowed = False

        # org context: allow if any team allows
        for team in self.org.teams:
            if self.user in team.members:
                if team.policy.has_perm(rtype, action, rid, rtags):
                    allowed = True
                    break

        # since tags are used for policy rules, currently only owners can edit
        # them
        if action == 'edit_tags' and not self.is_owner():
            allowed = False

        # an optional api token policy can further restrict permissions
        if isinstance(self.token, mist.core.auth.models.ApiToken):
            if self.token.policy is not None:
                if not self.token.policy.has_perm(rtype, action, rid, rtags):
                    allowed = False

        return allowed

    def get_tags(self, rtype, action):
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

        # check if there is a team with the allow default operator
        # for team in self.org.teams:
        #     if self.user in team.members and team.:
        raise ForbiddenError('You do not have sufficient privileges to %s a'
                             ' %s' % (action, rtype))

    def serialize(self):
        """This returns the basic context info in a dict of strings and can
        safely be passed to celery tasks etc. To recreate the context, just
        feed it to AuthContext.deserialize"""
        return {
            'user_id': self.user.id,
            'org_id': self.org.id if self.org is not None else None,
            'token_id': self.token.id if self.token is not None else None,
        }

    @staticmethod
    def deserialize(serialized):
        if not isinstance(serialized, dict):
            raise TypeError("Expected serialized AuthContext as dict, "
                            "got %r instead." % serialized)
        user_id = serialized.get('user_id')
        org_id = serialized.get('org_id')
        token_id = serialized.get('token_id')
        user = mist.core.user.models.User.objects.get(id=user_id)
        if org_id:
            org = mist.core.user.models.Organization.objects.get(id=org_id)
        else:
            org = None
        if token_id:
            token = mist.core.auth.models.AuthToken.objects.get(id=token_id)
        else:
            token = None
        return AuthContext(user, org, token)

