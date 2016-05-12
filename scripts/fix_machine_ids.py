import sys
from mist.core.cloud.models import Machine


counter = 0
for machine in Machine.objects:
    if not isinstance(machine.id, basestring):
        machine.delete()
        Machine(**{field: getattr(machine, field)
                   for field in machine._fields if field != 'id'}).save()
        counter += 1
        sys.stdout.write('*')
    else:
        sys.stdout.write('.')
    sys.stdout.flush()
print "Modified %d machines" % counter
