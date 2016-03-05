import mongoengine as me


from mist.core import config

import mist.core.user.models
import mist.core.rbac.models

User = mist.core.user.models.User
Policy = mist.core.rbac.models.Policy


try:
    me.connect(db='mist2', host=config.MONGO_URI)
except:
    pass


class Team(me.EmbeddedDocument):
    name = me.StringField(required=True)
    description = me.StringField()
    members = me.ListField(me.ReferenceField(User))
    policy = me.EmbeddedDocumentField(Policy,
                                      default=lambda: Policy(operator='DENY'),
                                      required=True)


class Organization(mist.core.user.models.Owner):
    name = me.StringField(required=True) #, unique=True)
    members = me.ListField(me.ReferenceField(User), required=True)
    teams = me.EmbeddedDocumentListField(
        Team,
        default=lambda: [Team(name='Owners', policy=Policy(operator='ALLOW'))]
    )

    def get_team(self, team_name):
        return self.teams.get(name=team_name)

    def add_member_to_team(self, team_name, user):
        team = self.get_team(team_name)
        if user not in team.members:
            team.members.append(user)
        if user not in self.members:
            self.members.append(user)

    def remove_member_from_team(self, team_name, user):
        team = self.get_team(team_name)
        for i, member in enumerate(team.members):
            if user == member:
                team.members.pop(i)
                break

    def clean(self):
        # make sure that each team's name is unique
        used = set()
        for team in self.teams:
            if team.name in used:
                raise me.ValidationError()
            used.add(team.name)

        # make sure that all team members are also org members
        for team in self.teams:
            for i, member in enumerate(list(team.members)):
                if member not in self.members:
                    team.members.pop(i)

        # make sure that owners team is present
        try:
            owners = self.teams.get(name='Owners')
        except me.DoesNotExist:
            raise me.ValidationError("Owners team can't be removed.")

        # make sure that owners team is not empty
        if not owners.members:
            raise me.ValidationError("Owners team can't be empty.")

        # make sure owners policy allows all permissions
        if owners.policy.operator != 'ALLOW':
            raise me.ValidationError("Owners policy must be set to ALLOW.")

        # make sure owners policy doesn't contain specific rules
        if owners.policy.rules:
            raise me.ValidationError("Can't set policy rules for Owners team.")
