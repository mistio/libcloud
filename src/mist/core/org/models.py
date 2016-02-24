import mongoengine as me


from mist.core import config

from mist.core.exceptions import ConflictError, NotFoundError

import mist.core.user
import mist.core.rbac


try:
    me.connect(db='mist2', host=config.MONGO_URI)
except:
    pass


class Team(me.EmbeddedDocument):
    name = me.StringField(required=True)
    description = me.StringField()
    members = me.ListField(me.ReferenceField(mist.core.user.models.User))
    policy = me.EmbeddedDocumentField(mist.core.rbac.Policy)


class Organization(mist.core.user.models.Owner):
    name = me.StringField(required=True)

    owners = me.ListField(me.ReferenceField(mist.core.user.models.User))
    members = me.ListField(me.ReferenceField(mist.core.user.models.User))

    teams = me.ListField(me.ReferenceField(Team))

    def _find_team(self, team):
        name = team.name if isinstance(team, Team) else str(team)
        for i, team in enumerate(self.teams):
            if team.name == name:
                return i, team
        raise NotFoundError("Team with name '%s' doesn't exist." % name)

    def find_team(self, team):
        return self._find_team(team)[1]

    def add_team(self, team):
        team = team if isinstance(team, Team) else Team(name=team)
        try:
            self.find_team(self, team)
        except NotFoundError:
            self.teams.append(team)
        else:
            raise ConflictError("Team named '%s' already exists." % team.name)
        return team

    def remove_team(self, team):
        return self.teams.pop(self._find_team(team)[0])

    def make_member(self, user):
        if user not in self.members:
            self.members.append(user)
        if user in self.owners:
            self.owners.pop(self.owners.index(user))

    def make_owner(self, user):
        if user not in self.owners:
            self.owners.append(user)
        if user in self.members:
            self.members.pop(self.members.index(user))

    def remove_member(self, user):
        if user in self.owners:
            self.owners.pop(self.owners.index(user))
        if user in self.members:
            self.members.pop(self.members.index(user))

    def add_member_to_team(self, user, team):
        team = self.find_team(team)
        if user not in team.members:
            team.members.append(user)
        if user not in self.members and user not in self.owners:
            self.members.append(user)

    def remove_member_from_team(self, user, team):
        team = self.find_team(team)
        if user not in team.members:
            raise NotFoundError("User %s is not in team %s."
                                % (user, team.name))
