import csv
from time import time
from datetime import datetime

from mist.core.user.models import User

def nice_date(tstamp):
    if not tstamp:
        return None
    try:
        return str(datetime.fromtimestamp(int(tstamp)))
    except:
        return 'ERROR'

def print_csv():
    """Export all users to csv."""
    users = User.objects.all()
    with open('mist-%s.csv' % int(time()), 'wb') as csvfile:
        mistwriter = csv.writer(csvfile)
        index = 1
        mistwriter.writerow([
            'email',
            'first_name',
            'last_name',
            'status',
            'registration_date',
            'activation_date',
            'last_login',
            'monitored_machines',
        ])
        for user in users:
            try:
                if user.email:
                    mistwriter.writerow([
                        user.email,
                        user.first_name,
                        user.last_name,
                        user.status,
                        nice_date(user.registration_date),
                        nice_date(user.activation_date),
                        nice_date(user.last_login),
                        user.count_mon_machines(),
                    ])
            except:
                pass
        index += 1

def main():
    print_csv()

if __name__ == "__main__":
    main()
