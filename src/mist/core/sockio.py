import time


import gevent
from socketio.namespace import BaseNamespace


from mist.core import config
from mist.core.helpers import user_from_request, ip_from_request
from mist.core.helpers import log_event, get_log_events, get_stories
from mist.core.helpers import subscribe_log_events

import mist.io.sockio


import logging
logging.basicConfig(level=config.PY_LOG_LEVEL,
                    format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)
log = logging.getLogger(__name__)


class MistNamespace(mist.io.sockio.MistNamespace):
    def init(self):
        super(MistNamespace, self).init()
        self.log_kwargs = {'ip': ip_from_request(self.request),
                           'user_agent': self.request.user_agent,
                           'socket_id': self.socket.sessid,
                           'session_id': self.session_id,
                           'email': self.user.email,
                           'event_type': 'session'}
        log_event(action='connect', **self.log_kwargs)

    def disconnect(self, silent=False):
        log_event(action='disconnect', **self.log_kwargs)
        return super(MistNamespace, self).disconnect(silent=silent)


class ShellNamespace(mist.io.sockio.ShellNamespace):
    def init(self):
        super(ShellNamespace, self).init()
        self.log_kwargs = {'ip': ip_from_request(self.request),
                           'user_agent': self.request.user_agent,
                           'socket_id': self.socket.sessid,
                           'session_id': self.session_id,
                           'email': self.user.email,
                           'event_type': 'shell'}
        self.started_at = 0
        self.capture = []
        self.provider = ''

    def on_shell_open(self, data):
        self.started_at = time.time()
        super(ShellNamespace, self).on_shell_open(data)
        self.log_kwargs.update(self.ssh_info)
        log_event(action='open', **self.log_kwargs)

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
        self.log_kwargs.update(self.ssh_info)
        log_event(action='close', **self.log_kwargs)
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
        for stype in ('incident', 'job', 'shell', 'session'):
            self.send_stories(stype)

    def emit_event(self, event):
        log.info('Received event from amqp')
        if event.get('_stories'):
            for stype in set([stype for sid, stype in event['_stories']]):
                self.send_stories(stype)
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
        for key in ('error', 'newest', 'backend_id', 'machine_id', 'script_id'):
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

    def send_stories(self, stype):
        stories = get_stories(stype, email=self.enforce_logs_for, pending=True)
        ename = 'open_%ss' % stype
        log.info('Will emit %d %s for %s', len(stories), ename,
                 self.user.email)
        if stype == 'incident':
            closed = get_stories(
                stype, email=self.enforce_logs_for, limit=10,
                finished_at={'$gt': time.time() - 7 * 24 * 60 * 60},
            )
            log.info('Will emit %d closed_incidents for %s', len(closed),
                     self.user.email)
            stories.extend(closed)
        if stories:
            self.emit(ename, stories)

    def filter_log_entry(self, log_entry):
        log_entry.pop('_exc', None)
        log_entry.pop('_traceback', None)
        log_entry.pop('_stories', None)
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
