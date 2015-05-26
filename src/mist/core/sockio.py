import time
import json
import random

from sockjs.tornado import SockJSRouter

from mist.io.sockjs_mux import MultiplexConnection
from mist.io.amqp_tornado import Consumer

from mist.core import config
from mist.core.helpers import log_event, get_log_events, get_stories
from mist.core.helpers import subscribe_log_events

import mist.io.sock


import logging
logging.basicConfig(level=config.PY_LOG_LEVEL,
                    format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)
log = logging.getLogger(__name__)


class MainConnection(mist.io.sock.MainConnection):
    def on_open(self, conn_info):
        super(MainConnection, self).on_open(conn_info)
        ip, user_agent, session_id = mist.io.sock.get_conn_info(conn_info)
        self.log_kwargs = {'ip': ip,
                           'user_agent': user_agent,
                           'session_id': self.session_id,
                           'email': self.user.email,
                           'event_type': 'session'}
        log_event(action='connect', **self.log_kwargs)

    def on_close(self):
        log_event(action='disconnect', **self.log_kwargs)
        return super(MainConnection, self).on_close()


class ShellConnection(mist.io.sock.ShellConnection):
    def on_open(self, conn_info):
        super(ShellConnection, self).on_open(conn_info)
        ip, user_agent, session_id = mist.io.sock.get_conn_info(conn_info)
        self.log_kwargs = {'ip': ip,
                           'user_agent': user_agent,
                           'session_id': self.session_id,
                           'email': self.user.email,
                           'event_type': 'shell'}
        self.started_at = 0
        self.capture = []
        self.provider = ''

    def on_shell_open(self, data):
        self.started_at = time.time()
        super(ShellConnection, self).on_shell_open(data)
        self.log_kwargs.update(self.ssh_info)
        log_event(action='open', **self.log_kwargs)

    def emit_shell_data(self, data):
        # capture data coming from server to termjs
        self.capture.append((time.time(), 'data', data))
        super(ShellConnection, self).emit_shell_data(data)

    def on_shell_resize(self, columns, rows):
        # capture term resize event coming from termjs to server
        self.capture.append((time.time(), 'resize', (columns, rows)))
        super(ShellConnection, self).on_shell_resize(columns, rows)

    def on_close(self):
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
        return super(ShellConnection, self).on_close()


class LogsConsumer(Consumer):
    def __init__(self, email, callback,
                 amqp_url='amqp://guest:guest@127.0.0.1/'):
        super(LogsConsumer, self).__init__(
            amqp_url=amqp_url,
            exchange='events',
            queue='mist-logs-%d' % random.randrange(2 ** 20),
            exchange_type='topic',
            routing_key = '%s.*.*.*' % email.lower().replace('.', '^'),
            exchange_kwargs={'auto_delete': True},
            queue_kwargs={'auto_delete': True, 'exclusive': True},
        )
        self.callback = callback

    def on_message(self, unused_channel, basic_deliver, properties, body):
        super(LogsConsumer, self).on_message(
            unused_channel, basic_deliver, properties, body
        )
        try:
            # bring extra key-value pairs to top level
            for key, val in json.loads(body.pop('extra')).items():
                body[key] = val
        except:
            pass
        self.callback(json.loads(body))


class LogsConnection(mist.io.sock.MistConnection):
    def on_open(self, conn_info):
        super(LogsConnection, self).on_open(conn_info)
        self.enforce_logs_for = self.user.email
        self.consumer = None

    def on_ready(self):
        if self.consumer is None:
            self.consumer = LogsConsumer(self.enforce_logs_for or '*',
                                         self.emit_event)
            self.consumer.run()
        else:
            log.error("It seems we have received 'on_ready' more than once.")
        for stype in ('incident', 'job', 'shell', 'session'):
            self.send_stories(stype)

    def emit_event(self, event):
        log.info('Received event from amqp')
        if event.get('_stories'):
            for stype in set([stype for sid, stype in event['_stories']]):
                self.send_stories(stype)
        event = self.filter_log_entry(event)
        if event:
            self.send('event', event)

    def on_get_logs(self, params):
        log.info('on_get_logs: params %s', params)
        kwargs = {}
        event_type = params.get('event_type')
        if event_type:
            if event_type not in ('request', 'incident',
                                  'session', 'shell', 'job'):
                log.error("Invalid event type: %s", event_type)
            else:
                kwargs['event_type'] = event_type
        for key in ('error', 'newest', 'backend_id',
                    'machine_id', 'script_id'):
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
        self.send('logs', logs)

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
            self.send(ename, stories)

    def filter_log_entry(self, log_entry):
        log_entry.pop('_exc', None)
        log_entry.pop('_traceback', None)
        log_entry.pop('_stories', None)
        return log_entry

    def on_close(self):
        if self.consumer is not None:
            try:
                self.consumer.stop()
            except Exception as exc:
                log.error("Error closing pika consumer: %r", exc)
        super(LogsConnection, self).on_close()


class ManageLogsConnection(LogsConnection):
    def on_open(self, conn_info):
        super(ManageLogsConnection, self).on_open(conn_info)
        if self.user.role != 'Admin':
            raise Exception("Non-admin tried to connect to "
                            "ManageLogsConnection: %s" % self.user.email)
        self.enforce_logs_for = None

    def filter_log_entry(self, log_entry):
        return log_entry


def make_router():
    return SockJSRouter(
        MultiplexConnection.get(
            main=MainConnection,
            shell=ShellConnection,
            logs=LogsConnection,
            manage_logs=ManageLogsConnection,
        ),
        '/socket'
    )
