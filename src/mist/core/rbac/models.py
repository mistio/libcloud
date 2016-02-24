import mongoengine as me

from mist.core import config


try:
    me.connect(db='mist2', host=config.MONGO_URI)
except:
    pass


class Rule(me.EmbeddedDocument):
    operator = me.StringField(max_length=5, required=True,
                              choices=('ALLOW', 'DENY'))
    action = me.StringField(max_length=20)
    rtype = me.StringField(max_length=20)
    rid = me.StringField(max_length=64)
    rtags = me.DictField(null=True)

    def clean(self):
        """Basic sanitization of fields"""
        if self.rtags == {}:
            self.rtags = None  # no reason to store empty dict
        if self.rid and self.rtags:
            raise me.ValidationError("Resource id and tags can't be "
                                     "configured at the same time.")

    def match(self, rtype, action, rid='', rtags=None):
        if self.rtype and self.rtype != rtype:
            return
        if self.action and self.action != action:
            return
        if self.rid and self.rid != rid:
            return
        if self.rtags:
            for key, value in self.rtags.items():
                if key not in rtags or rtags[key] != value:
                    return
        return self.operator

    def __str__(self):
        """Return human readable representation of rule"""
        rule = '%s %s ON %s' % (self.operator, self.action or '*',
                                self.rtype or '*')
        if self.rid:
            rule += ' WHERE $id = %s' % self.rid
        elif self.rtags:
            rule += ' WHERE ' + ', '.join(' = '.join(map(str, item))
                                          for item in self.rtags.items())
        return rule


class Policy(me.EmbeddedDocument):
    rules = me.ListField(me.EmbeddedDocumentField(Rule))
    operator = me.StringField(max_length=5, required=True,
                              choices=('ALLOW', 'DENY'))

    meta = {'collection': 'policies'}

    def match(self, rtype, action, rid='', rtags=None):
        for rule in self.rules:
            match = rule.match(rtype, action, rid, rtags)
            if match:
                return match
        return self.operator

    def __str__(self):
        """Return human readable representation of policy"""
        return '\n'.join(map(str, self.rules) + ['%s * ON *' % self.operator])


def join_match(policies, rtype, action, rid='', rtags=None):
    for policy in policies:
        if policy.match() == 'ALLOW':
            return 'ALLOW'
    return 'DENY'


def intersect_match(policies, rtype, action, rid='', rtags=None):
    for policy in policies:
        if policy.match() == 'DENY':
            return 'DENY'
    return 'ALLOW'
