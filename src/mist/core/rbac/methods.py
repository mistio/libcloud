from mist.core.exceptions import UserUnauthorizedError
import mist.core.user.models
import mist.core.auth.models


class AuthContext(object):
    def __init__(self, user, token=None):

        assert isinstance(user, mist.core.user.models.User)
        self.user = user

        self.org = None
        if token is not None:
            assert isinstance(token, mist.core.auth.models.AuthToken)
            if token.org is not None:
                self.org = token.org
        self.token = token

        self.owner = self.org if self.org is not None else self.user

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
        if not self.org:
            return {}
        for team in self.org.teams:
            if self.user in team.members:
                matches = team.policy.get_allow_matches(rtype, action)
                if matches:
                    return matches[0].rtags or {}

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

