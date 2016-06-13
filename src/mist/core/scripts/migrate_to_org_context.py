from mist.core.user.models import User, Organization
from mist.core.cloud.models import Cloud


def migrate_personal_users():
    for user in User.objects():
        if not Organization.objects(members=user):
            if not Cloud.objects(owner=user):
                # create an org for user and set him as member in owners' team
                org = Organization(name='')
                org.add_member_to_team('Owners', user)
                org.save()


if __name__ == '__main__':
    migrate_personal_users()