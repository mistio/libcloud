import time

import gevent

from socketio.namespace import BaseNamespace

from mist.core import config
from mist.core.helpers import user_from_request
from mist.core.helpers import get_log_events


import logging
logging.basicConfig(level=config.PY_LOG_LEVEL,
                    format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)
log = logging.getLogger(__name__)


class LogsNamespace(BaseNamespace):
    def initialize(self):
        self.user = user_from_request(self.request)
        if self.user.role != 'Admin':
            raise Exception()
        log.info("Initializing logs namespace for %s", self.user.email)
        self.spawn(self.poll_db)

    def poll_db(self, sleep=10):
        stop = time.time()
        self.emit('logs', list(get_log_events(stop=stop, limit=100)))
        while True:
            start, stop = stop, time.time()
            events = list(get_log_events(start=start, stop=stop))
            if events:
                self.emit('logs', events)
            time.sleep(sleep)

    def disconnect(self, silent=False):
        if multi_user:
            # reload the session, to avoid saving a stale or deleted session
            self.request.environ['beaker.session'].load()
        return super(LogsNamespace, self).disconnect(silent=silent)
