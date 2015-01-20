import time

import gevent

from socketio.namespace import BaseNamespace

from mist.core import config
from mist.core.helpers import user_from_request, ip_from_request
from mist.core.helpers import log_event, get_log_events

import mist.io.sockio


import logging
logging.basicConfig(level=config.PY_LOG_LEVEL,
                    format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)
log = logging.getLogger(__name__)


class LogEventMixin(object):
    def log_event(self, event_type, action, **kwargs):
        log_event(self.user.email, event_type, action,
                  ip=ip_from_request(self.request),
                  user_agent=self.request.user_agent,
                  socket_id=self.socket.sessid,
                  session_id=self.session_id,
                  **kwargs)


class MistNamespace(mist.io.sockio.MistNamespace, LogEventMixin):
    def init(self):
        super(MistNamespace, self).init()
        self.log_event('session', 'connect')

    def disconnect(self, silent=False):
        self.log_event('session', 'disconnect')
        return super(MistNamespace, self).disconnect(silent=silent)


class ShellNamespace(mist.io.sockio.ShellNamespace, LogEventMixin):
    def init(self):
        super(ShellNamespace, self).init()
        self.started_at = 0
        self.capture = []

    def on_shell_open(self, data):
        self.started_at = time.time()
        super(ShellNamespace, self).on_shell_open(data)
        self.log_event('shell', 'open', **self.ssh_info)

    def emit_shell_data(self, data):
        # capture data coming from server to termjs
        self.capture.append((time.time(), 'data', data))
        super(ShellNamespace, self).emit_shell_data(data)

    def on_shell_resize(self, columns, rows):
        # capture term resize event coming from termjs to server
        self.capture.append((time.time(), 'resize', (columns, rows)))
        super(ShellNamespace, self).on_shell_resize(columns, rows)

    def disconnect(self, silent=False):
        if self.ssh_info:
            # if not self.ssh_info then namespace initialized
            # but shell_open has happened
            if self.capture:
                # save captured data
                capture = mist.core.model.ShellCapture()
                capture.email = self.user.email
                capture.capture_id = self.session_id
                capture.backend_id = self.ssh_info['backend_id']
                capture.machine_id = self.ssh_info['machine_id']
                capture.key_id = self.ssh_info.get('key_id')
                capture.host = self.ssh_info['host']
                capture.ssh_user = self.ssh_info.get('ssh_user')
                capture.started_at = self.started_at
                capture.finished_at = time.time()
                capture.columns = self.ssh_info['columns']
                capture.rows = self.ssh_info['rows']
                capture.capture = [(tstamp - self.capture[0][0], event, data)
                                    for tstamp, event, data in self.capture]
                capture.save()
            self.log_event('shell', 'close', **self.ssh_info)
        return super(ShellNamespace, self).disconnect(silent=silent)


class LogsNamespace(mist.io.sockio.CustomNamespace):
    def init(self):
        self.poller = None
        self.poller_kwargs = {'stop': time.time()}
        if self.user.role != 'Admin':
            self.poller_kwargs['email'] = user.email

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
            if event_type not in ('request', 'incident',
                                  'session', 'shell', 'job'):
                log.error("Invalid event type: %s", event_type)
            else:
                kwargs['event_type'] = event_type
        for key in ('error', 'newest'):
            if key in params:
                kwargs[key] = params[key]
        if self.user.role != 'Admin' and 'email' in params:
            kwargs['email'] = params['email']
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
