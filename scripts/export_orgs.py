import csv
import sys
from time import time
from datetime import datetime

from mist.core.user.models import User, Organization, Team, Owner
from mist.core.cloud.models import Cloud, Machine

def nice_date(tstamp):
    if not tstamp:
        return None
    try:
        return str(datetime.fromtimestamp(int(tstamp)))
    except:
        return 'ERROR'


def print_csv():
    """Export all orgs to csv."""
    orgs = Organization.objects.all()
    with open('orgs-%s.csv' % int(time()), 'wb') as csvfile:
        mistwriter = csv.writer(csvfile)
        index = 1
        mistwriter.writerow([
            'name',
            'plan',
            'machines',
            'teams',
            'owner',
            'members',
            'last_login',
        ])

        for org in orgs:
            try:
                if org.name:
                    name = org.name.encode('utf-8')
                    teams = org.teams.count()
                    machines = org.total_machine_count
                    if org.plans:
                        plan = org.plans[-1].title
                    else:
                        plan = ''
                    members = []
                    owners = []
                    latest_login = None

                    for member in org.members:
                        user = User.objects.get(id=member.id)
                        members.append(str(user.email))
                        if latest_login:
                            lastest_login = max(latest_login, user.last_login)
                        else:
                            latest_login = user.last_login

                    for team in org.teams:
                        if team.name == 'Owners':
                            for member in team.members:
                                owners.append(str(member.email))

                    mistwriter.writerow([
                        name,
                        plan,
                        machines,
                        teams,
                        ",".join(owners),
                        ",".join(members),
                        nice_date(latest_login)
                    ])
            except:
                print sys.exc_info()[1]
                pass
        index += 1

def main():
    print_csv()

if __name__ == "__main__":
    main()
