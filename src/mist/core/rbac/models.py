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
        """
        Sanitize and validate values of fields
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
        12)The resource of a rule can be an empty string or none, meaning that
            the action will be applied to all types of resources.
        """

        def normalize_string(s, field):
            if s is None:
                s = ''
            elif isinstance(s, unicode):
                s = s.encode('ascii', 'ignore')
            elif not isinstance(s, basestring):
                raise me.ValidationError('%s must be unicode or string' % field)
            return s

        self.operator = normalize_string(self.operator,
                                         'Rule operator').upper()

        self.rtype = normalize_string(self.rtype,
                                      'Rtype').lower()
        self.rtype = '' if self.rtype == 'all' or self.rtype == '*' else self.rtype

        self.rid = normalize_string(self.rid, 'Resource id')

        self.action = normalize_string(self.action,
                                       'Action').lower()
        self.action = '' if self.action == 'all' or self.action == '*' else self.action

        if self.action and self.action not in ALL_ACTIONS:
            raise me.ValidationError('Unknown action: %s' % self.action)

        if self.rtags is None:
            self.rtags = {}
        elif self.rtags == '' or self.rtags == u'':
            self.rtags = {}
        elif not isinstance(self.rtags, dict):
            raise me.ValidationError('Resource tags must be a dictionary')

        if self.rtype != '' and self.rtype not in PERMISSIONS.keys():
            raise me.ValidationError('Resource type must be one off '
                                     '%s' % PERMISSIONS.keys())

        if self.action != '':
            if self.rtype == '':
                if self.action not in ['read', 'edit']:
                    raise me.ValidationError(
                                    'Allowed actions are: All, Read and Edit')
            elif self.action not in PERMISSIONS[self.rtype]:
                raise me.ValidationError('This action is not allowed for this'
                                         ' resource type')

        if self.rid != '' and not self.rtype:
            raise me.ValidationError('If you provide the id of the resource you'
                                     'must also provide the type of the resource')

        if self.rid and self.rtags:
            raise me.ValidationError("Resource id and tags can't be "
                                     "configured at the same time."
                                     "rid=%s,rtags=%s" % (self.rid, self.rtags))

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
