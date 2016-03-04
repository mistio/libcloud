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
    policy = me.EmbeddedDocumentField(Policy, default=Policy(operator='DENY'),
                                      required=True)


class Organization(mist.core.user.models.Owner):
    name = me.StringField(required=True, unique=True)
    members = me.ListField(me.ReferenceField(User), required=True)
    teams = me.EmbeddedDocumentListField(Team)

    def clean(self):
        used = set()
        if not self.teams.filter(name="owners"):
            self.teams.append(Team(name="owners", members=[self.members[0]]))
        for team in self.teams:
            if team.name in used:
                raise me.ValidationError()
            used.add(team.name)

    def find_team(self, team_name):
        return self.teams.find(name=team_name)
