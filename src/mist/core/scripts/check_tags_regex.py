import re
from mist.core.user.models import User, Organization
from mist.core.tag.models import Tag


def check_tags():
    pattern_k = re.compile('^[a-z0-9_-]+$')
    pattern_v = re.compile('^$|^[a-z0-9_-]+$')

    r_tags = []
    nr_tags = []
    for org in Organization.objects():
        for team in org.teams:
            for rule in team.policy.rules:
                for k,v in rule.rtags.items():
                    tag = {k:v}
                    if pattern_k.match(k) and pattern_v.match(v):
                        r_tags.append(tag)
                    else:
                        nr_tags.append(tag)
    print r_tags
    print nr_tags


if __name__ == '__main__':
    check_tags()

