import re

import mongoengine as me

from mist.core.config import MONGO_URI


try:
    me.connect(db='mist2', host=MONGO_URI)
except:
    pass


PERMISSIONS = {
    'cloud': [
        'add',
        'read',
        'edit',
        'remove',
        'create_resources',  # refers to creating resource
        'edit_tags',
        'read_logs',
    ],
    'machine': [
        'read',
        'edit',
        'create',
        'edit_tags',
        'edit_rules',
        'edit_graphs',
        'edit_custom_metrics',
        'start',
        'stop',
        'reboot',
        'destroy',
        'resize',
        'run_script',
        'open_shell',
        'associate_key',
        'disassociate_key',
        'read_logs',
    ],
    'script': [
        'add',
        'read',
        'edit',
        'run',
        'remove',
        'edit_tags',
        'read_logs',
    ],
    'key': [
        'add',
        'read',
        'read_private',
        'edit',
        'remove',
        'edit_tags',
        'read_logs',
    ],
    'template': [
        'add',
        'read',
        'edit',
        'remove',
        'apply'
        'edit_tags',
        'read_logs',
    ],
    'stack': [
        'create',
        'read',
        'edit',
        'remove',
        'run_workflow'
        'edit_tags',
        'read_logs',
    ],
    'team': [
        'add',
        'read',
        'edit',
        'remove',
        'edit_tags',
        'read_logs',
    ],
}

ALL_ACTIONS = set()
map(ALL_ACTIONS.update, PERMISSIONS.values())


class Rule(me.EmbeddedDocument):
    operator = me.StringField(max_length=5, required=True,
                              choices=('ALLOW', 'DENY'))
    action = me.StringField(max_length=20, default="")
    rtype = me.StringField(max_length=20, default="")
    rid = me.StringField(max_length=64, default="")
    rtags = me.DictField(default={})

    def validate(self, clean=True):
        if self.rtags:
            regex = re.compile(r'^[a-z0-9_-]+$')
            for key, value in self.rtags.iteritems():
                if not key:
                    raise me.ValidationError('You cannot add a tag without a '
                                             'key')
                elif not regex.match(key) or (value and not regex.match(value)):
                    raise me.ValidationError('Tags must be in key=value '
                                             'format and only contain the '
                                             'characters a-z, 0-9, _, -')
        super(Rule, self).validate(clean=True)

    def clean(self):
        """Basic sanitization of fields"""
        # need to store empty dict for the comfort of the frontend developer
        # if self.rtags == {}:
        #     self.rtags = None  # no reason to store empty dict
        if self.rid and self.rtags:
            raise me.ValidationError("Resource id and tags can't be "
                                     "configured at the same time."
                                     "rid=%s,rtags=%s" % (self.rid, self.rtags))
        if self.rtype:
            if self.rtype not in PERMISSIONS:
                raise me.ValidationError("Unknown rtype '%s'." % self.rtype)
            if self.action and self.action not in PERMISSIONS[self.rtype]:
                raise me.ValidationError("Unknown action '%s' for rtype '%s'."
                                         % (self.action, self.rtype))
        elif self.action and self.action not in ALL_ACTIONS:
            raise me.ValidationError("Unknown action '%s'." % self.action)

    def match_partial(self, rtype, action):
        if self.rtype and self.rtype != rtype:
            return False
        if self.action and self.action != action:
            return False
        return True

    def match(self, rtype, action, rid='', rtags=None):
        if not self.match_partial(rtype, action):
            return False
        if self.rid and self.rid != rid:
            return False
        if self.rtags:
            if not rtags:
                return False
            if isinstance(rtags, list):
                # Also accept rtags as a list of 1 item dicts
                assert all(isinstance(item, dict) and len(item) == 1
                           for item in rtags)
                rtags = {item.keys()[0]: item.values()[0] for item in rtags}
            for key, value in self.rtags.items():
                if key not in rtags:
                    return False
                if rtags[key] != value and (rtags[key] or value):
                    return False
        return True

    def __str__(self):
        """Return human readable representation of rule"""
        rule = '%s %s ON %s' % (self.operator, self.action or '*',
                                self.rtype or '*')
        if self.rid:
            rule += ' WHERE $id = %s' % self.rid
        elif self.rtags:
            rule += ' WHERE '
            rule += ' AND '.join('%s = %s' % (key, value) if value else key
                                 for key, value in self.rtags.items())
        return rule


class Policy(me.EmbeddedDocument):
    rules = me.EmbeddedDocumentListField(Rule)
    operator = me.StringField(max_length=5, required=True, default='DENY',
                              choices=('ALLOW', 'DENY'))

    def get_matches(self, rtype, action):
        matches = [rule for rule in self.rules
                   if rule.match_partial(rtype, action)]
        return matches + [Rule(operator=self.operator)]

    def get_allow_matches(self, rtype, action):
        return [rule for rule in self.get_matches(rtype, action)
                if rule.operator == 'ALLOW']

    def has_perm(self, rtype, action, rid='', rtags=None):
        for rule in self.rules:
            if rule.match(rtype, action, rid, rtags):
                return rule.operator == 'ALLOW'
        return self.operator == 'ALLOW'

    def __str__(self):
        """Return human readable representation of policy"""
        return '\n'.join(map(str, self.rules) + ['%s * ON *' % self.operator])
