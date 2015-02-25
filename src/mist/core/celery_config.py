"""Override celery config from mist.io"""

from mist.io.celery_config import *

CELERYD_CONCURRENCY = 64

CELERY_ROUTES = {'mist.core.tasks.run_script': {'queue': 'scripts'}}
