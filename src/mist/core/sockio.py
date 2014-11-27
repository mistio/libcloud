import time

import gevent

from socketio.namespace import BaseNamespace

from mist.core import config
from mist.core.helpers import user_from_request
from mist.core.helpers import log_event, get_log_events

import mist.io.sockio


import logging
logging.basicConfig(level=config.PY_LOG_LEVEL,
                    format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)
log = logging.getLogger(__name__)


class MistNamespace(mist.io.sockio.MistNamespace):
    def initialize(self):
        super(MistNamespace, self).initialize()
        log_event(self.user.email, 'session', 'open')
        log.info("Initializing mist namespace for %s - %s", self.user.email,
                 self.socket.sessid)

    def disconnect(self, silent=False):
        try:
            # reload the session, to avoid saving a stale or deleted session
            self.request.environ['beaker.session'].load()
        except Exception as exc:
            log.error("MistNamespace: Reloading request session: %r", exc)
        log_event(self.user.email, 'session', 'close')
        log.info("Disconnect mist namespace for %s - %s", self.user.email,
                 self.socket.sessid)
        return super(MistNamespace, self).disconnect(silent=silent)


class ShellNamespace(mist.io.sockio.ShellNamespace):
    def initialize(self):
        super(ShellNamespace, self).initialize()
        log_event(self.user.email, 'shell', 'open')
        log.info("Initializing shell namespace for %s - %s", self.user.email,
                 self.socket.sessid)

    def disconnect(self, silent=False):
        try:
            # reload the session, to avoid saving a stale or deleted session
            self.request.environ['beaker.session'].load()
        except Exception as exc:
            log.error("ShellNamespace: reloading request session: %r", exc)
        log_event(self.user.email, 'shell', 'close')
        log.info("Disconnecting shell namespace for %s - %s", self.user.email,
                 self.socket.sessid)
        return super(ShellNamespace, self).disconnect(silent=silent)


class LogsNamespace(BaseNamespace):
    def initialize(self):
        self.user = user_from_request(self.request)
        if self.user.role != 'Admin':
            raise Exception()
        log.info("Initializing logs namespace for %s - %s", self.user.email,
                 self.socket.sessid)
        self.poller = None
        self.poller_kwargs = {'stop': time.time()}

    def poll_db(self, sleep=10):
        while True:
            self.poller_kwargs['start'] = self.poller_kwargs['stop']
            self.poller_kwargs['stop'] = time.time()
            events = list(get_log_events(**self.poller_kwargs))
            if events:
                self.emit('logs', events)
            time.sleep(sleep)

    def on_get_logs(self, params):

        if self.poller is not None:
            self.poller.kill()
            self.poller = None

        kwargs = {}
        event_type = params.get('event_type')
        if event_type:
            if event_type not in ('request', 'incident'):
                log.error("Invalid event type: %s", event_type)
            else:
                kwargs['event_type'] = event_type
        for key in ('email', 'error', 'newest'):
            if key in params:
                kwargs[key] = params[key]
        for key in ('start', 'stop', 'limit'):
            if key in params:
                try:
                    kwargs[key] = int(params[key])
                except:
                    log.error("Invalid value for '%s': %s", key, params[key])
        if not 0 < kwargs.get('limit', 0) <= 100:
            kwargs['limit'] = 100

        if 'stop' not in kwargs:
            kwargs['stop'] = time.time()
            start_poller = True
        else:
            start_poller = False

        self.emit('logs', list(get_log_events(**kwargs)))

        if start_poller:
            log.info("Will start polling")
            self.poller_kwargs = kwargs
            self.poller_kwargs.pop('limit', None)
            self.poller = self.spawn(self.poll_db)

    def disconnect(self, silent=False):
        try:
            # reload the session, to avoid saving a stale or deleted session
            self.request.environ['beaker.session'].load()
        except Exception as exc:
            log.error('Error reloading request session: %r', exc)
        log.info("Disconnecting logs namespace for %s - %s", self.user.email,
                 self.socket.sessid)
        return super(LogsNamespace, self).disconnect(silent=silent)
