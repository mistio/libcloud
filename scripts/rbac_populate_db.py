from mist.core.user.models import User, Organization, Team
from mist.core.cloud.models import Cloud, Machine
from mist.core.keypair.models import Keypair
from mist.core.rbac.models import Rule
from mist.core.tag.models import Tag

print

users = {}
for name in ('user', 'owner', 'member1', 'member2'):
    email = '%s@dr.dr' % name
    try:
        user = User.objects.get(email=email)
        print "User %s already exists." % email
    except:
        print "Creating user %s with password 'dr'..." % email
        user = User(email=name+'@dr.dr', status='confirmed', first_name=name)
        user.set_password('dr')
        user.save()
    users[name] = user

print
print '-' * 80
print

try:
    org = Organization.objects.get(name='org')
    print "Organization 'org' already exists."
except:
    print "Creating Organization 'org'"
    org = Organization(name='org')
    org.save()
print

for team_name, user_name in (('Owners', 'owner'),
                             ('prod', 'member1'),
                             ('dev', 'member2')):
    try:
        team = org.teams.get(name=team_name)
        print "Team %s already exists." % team_name
    except:
        print "Creating team %s." % team_name
        team = Team(name=team_name)
        org.teams.append(team)
    print "Making sure %s is in team %s." % (user_name, team_name)
    org.add_member_to_team(team_name, users[user_name])
    if team_name != 'Owners':
        policy = team.policy.rules.filter(operator='ALLOW',
                                          rtags={'role': team_name}).first()
        if policy:
            print ("Rule ALLOW * ON * WHERE role == %s "
                   "already exists" % team_name)
        else:
            print "Adding rule ALLOW * ON * WHERE role == %s..." % team_name
            team.policy.rules.append(Rule(operator='ALLOW',
                                          rtags={'role': team_name}))
    print
org.save()

print '-' * 80
print

for owner in (users['user'], org):
    for name, tags in (('Docker1', {'role': 'prod'}),
                       ('Docker2', {'role': 'dev'}),
                       ('Docker3', {})):
        try:
            cloud = Cloud.objects.get(owner=owner, title=name)
            print "Cloud %s in %s already exists." % (name, owner)
        except:
            print "Creating cloud %s on %s..." % (name, owner)
            cloud = Cloud(owner=owner, title=name, provider='docker',
                          apiurl='127.0.0.1', docker_port=2375)
            cloud.save()
        if tags:
            for key, value in tags.items():
                try:
                    Tag.objects.get(resource=cloud, owner=owner,
                                    key=key, value=value)
                    print "Tag %s:%s on cloud %s on %s already exists." % (
                        key, value, name, owner
                    )
                except:
                    print "Adding tag %s:%s on cloud %s on %s..." % (
                        key, value, name, owner
                    )
                    Tag(resource=cloud, owner=owner,
                        key=key, value=value).save()
    print

print '-' * 80
print

for owner in (users['user'], org):
    for name, tags in (('Key1', {'role': 'prod'}),
                       ('Key2', {'role': 'dev'}),
                       ('Key3', {})):
        try:
            keypair = Keypair.objects.get(owner=owner, name=name)
            print "Keypair %s in %s already exists." % (name, owner)
        except:
            print "Creating keypair %s on %s..." % (name, owner)
            keypair = Keypair(owner=owner, name=name)
            keypair.generate()
            keypair.save()
        if tags:
            for key, value in tags.items():
                try:
                    Tag.objects.get(resource=keypair, owner=owner,
                                    key=key, value=value)
                    print "Tag %s:%s on keypair %s on %s already exists." % (
                        key, value, name, owner
                    )
                except:
                    print "Adding tag %s:%s on keypair %s on %s..." % (
                        key, value, name, owner
                    )
                    Tag(resource=keypair, owner=owner,
                        key=key, value=value).save()
    print
