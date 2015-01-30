import time


import gevent
from pymongo import MongoClient
from bson.objectid import ObjectId
from socketio.namespace import BaseNamespace


from mist.core import config
from mist.core.helpers import user_from_request, ip_from_request
from mist.core.helpers import log_event, get_log_events
from mist.core.helpers import subscribe_log_events

import mist.io.sockio


import logging
logging.basicConfig(level=config.PY_LOG_LEVEL,
                    format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)
log = logging.getLogger(__name__)


class LogEventMixin(object):
    def init(self):
        super(LogEventMixin, self).init()
        self.event_ref_id = None

    def log_event(self, event_type, action, **kwargs):
        return log_event(self.user.email, event_type, action,
                         ip=ip_from_request(self.request),
                         user_agent=self.request.user_agent,
                         socket_id=self.socket.sessid,
                         session_id=self.session_id,
                         **kwargs)

    def open_event(self, event_type, action, **kwargs):
        """Works exactly like log_event, but also adds an open_event ref"""
        event = self.log_event(event_type, action, **kwargs)
        if event and not event['error']:
            event_ref = {'email': event['email'],
                         'type': event['type'],
                         'action': event['action'],
                         'time': event['time'],
                         'log_id': event['_id']}
            conn = MongoClient(config.MONGO_URI)
            coll = conn['mist'].openevents
            self.event_ref_id = str(coll.save(event_ref))
            conn.close()
        return event

    def close_event(self, event_type, action, **kwargs):
        """Works exactly like log_event, but also deletes open_event ref"""
        event = self.log_event(event_type, action, **kwargs)
        if self.event_ref_id:
            conn = MongoClient(config.MONGO_URI)
            coll = conn['mist'].openevents
            try:
                coll.remove({'_id': ObjectId(self.event_ref_id)})
                self.event_ref_id = None
            except Exception as exc:
                log.error("Couldn't find open event to close: %r", exc)
            conn.close()
            # TODO delete event_ref_id
        else:
            log.error("No self.event_ref_id saved to be now deleted")
        return event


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
        self.subscriber = self.spawn(
            subscribe_log_events,
            callback=lambda msg: self.emit('event', msg.body),
            email='*' if self.user.role == 'Admin' else user.email,
        )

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

        self.emit('logs', list(get_log_events(**kwargs)))
