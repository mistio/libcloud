import time


import gevent
from socketio.namespace import BaseNamespace


from mist.core import config
from mist.core.helpers import user_from_request, ip_from_request
from mist.core.helpers import log_event, get_log_events
from mist.core.helpers import open_event, close_event, get_open_events
from mist.core.helpers import subscribe_log_events

import mist.io.sockio


import logging
logging.basicConfig(level=config.PY_LOG_LEVEL,
                    format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)
log = logging.getLogger(__name__)


class LogEventMixin(BaseNamespace):
    def init(self):
        self.log_kwargs = {'ip': ip_from_request(self.request),
                           'user_agent': self.request.user_agent,
                           'socket_id': self.socket.sessid,
                           'session_id': self.session_id}
        self.event_ref_id = None

    def log_event(self, event_type, action, **kwargs):
        kwargs = kwargs.copy()
        kwargs.update(self.log_kwargs)
        log_event(self.user.email, event_type, action, **kwargs)

    def open_event(self, event_type, action, **kwargs):
        kwargs = kwargs.copy()
        kwargs.update(self.log_kwargs)
        event, self.event_ref_id = open_event(self.user.email, event_type,
                                              action, **kwargs)

    def close_event(self, event_type, action, **kwargs):
        kwargs = kwargs.copy()
        kwargs.update(self.log_kwargs)
        if self.event_ref_id:
            close_event(self.user.email, event_type, action,
                        event_ref_id=self.event_ref_id, **kwargs)
        else:
            log.error("No self.event_ref_id saved to be now deleted")
            log_event(self.user.email, event_type, action, **kwargs)


class MistNamespace(mist.io.sockio.MistNamespace, LogEventMixin):
    def init(self):
        super(MistNamespace, self).init()
        self.open_event('session', 'connect')

    def disconnect(self, silent=False):
        self.close_event('session', 'disconnect')
        return super(MistNamespace, self).disconnect(silent=silent)


class ShellNamespace(mist.io.sockio.ShellNamespace, LogEventMixin):
    def init(self):
        super(ShellNamespace, self).init()
        self.started_at = 0
        self.capture = []

    def on_shell_open(self, data):
        self.started_at = time.time()
        super(ShellNamespace, self).on_shell_open(data)
        self.open_event('shell', 'open', **self.ssh_info)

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
            self.close_event('shell', 'close', **self.ssh_info)
        return super(ShellNamespace, self).disconnect(silent=silent)


class LogsNamespace(mist.io.sockio.CustomNamespace):
    def init(self):
        super(LogsNamespace, self).init()
        self.enforce_logs_for = self.user.email

    def on_ready(self):
        self.subscriber = self.spawn(
            subscribe_log_events,
            callback=lambda msg: self.emit_event(msg.body),
            email=self.enforce_logs_for or '*'
        )
        self.send_open_events()

    def emit_event(self, event):
        event = self.filter_log_entry(event)
        if event:
            self.emit('event', event)

    def on_get_logs(self, params):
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
        kwargs['email'] = self.enforce_logs_for or params.get('email') or ''
        for key in ('start', 'stop', 'limit'):
            if key in params:
                try:
                    kwargs[key] = int(params[key])
                except:
                    log.error("Invalid value for '%s': %s", key, params[key])
        if not 0 < kwargs.get('limit', 0) <= 100:
            kwargs['limit'] = 100

        logs = []
        for entry in get_log_events(**kwargs):
            entry = self.filter_log_entry(entry)
            if entry:
                logs.append(entry)
        self.emit('logs', logs)

    def send_open_events(self):
        events = {'shell': [], 'session': [], 'incident': []}
        for event in get_open_events(self.enforce_logs_for):
            if event.get('type') in events:
                events[event['type']].append(event)
            else:
                log.error("unknown open_event type for event %s", event)
        for key in events:
            ename = 'open_%ss' % key
            log.info('Emitting open events %s %s', ename, events[key])
            events_tmp = []
            for event in events[key]:
                event = self.filter_log_entry(event)
                if event:
                    events_tmp.append(event)
            self.emit(ename, events_tmp)

    def filter_log_entry(self, log_entry):
        log_entry.pop('_exc', None)
        log_entry.pop('_traceback', None)
        return log_entry


class ManageLogsNamespace(LogsNamespace):
    def init(self):
        super(ManageLogsNamespace, self).init()
        if self.user.role != 'Admin':
            raise Exception("Non-admin tried to connect to "
                            "ManageLogsNamespace: %s" % self.user.email)
        self.enforce_logs_for = None

    def filter_log_entry(self, log_entry):
        return log_entry
