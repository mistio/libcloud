import time
import json
import random

from sockjs.tornado import SockJSRouter

from mist.io.sockjs_mux import MultiplexConnection
from mist.io.amqp_tornado import Consumer

from mist.core import config
from mist.core.helpers import log_event, get_stories

from mist.core.methods import filter_list_logs, filter_log_event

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
                           'owner_id': self.auth_context.owner.id,
                           'user_id': self.auth_context.user.id,
                           'event_type': 'session'}
        log_event(action='connect', **self.log_kwargs)

    def on_close(self, stale=False):
        if not self.closed:
            kwargs = {}
            if stale:
                kwargs['stale'] = True
            kwargs.update(self.log_kwargs)
            log_event(action='disconnect', **kwargs)
        return super(MainConnection, self).on_close(stale=stale)


class LogsConsumer(Consumer):
    def __init__(self, owner_id, callback,
                 amqp_url=config.BROKER_URL):
        super(LogsConsumer, self).__init__(
            amqp_url=amqp_url,
            exchange='events',
            queue='mist-logs-%d' % random.randrange(2 ** 20),
            exchange_type='topic',
            routing_key = '%s.*.*.*' % owner_id,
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
        self.enabled = True
        if self.auth_context.org is None:
            self.enforce_logs_for = self.auth_context.user.id
        else:
            self.enforce_logs_for = self.auth_context.org.id
        self.consumer = None

    def on_ready(self):
        if not self.enabled:
            for stype in ('incident', 'job', 'shell', 'session'):
                self.send('open_' + stype + 's', [])
            self.send('logs', [])
            return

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
            event.pop('_id', None)
            try:
                # bring extra key-value pairs to top level
                for key, val in json.loads(event.pop('extra')).items():
                    event[key] = val
            except:
                pass
            # filter event for rbac reasons
            event = filter_log_event(self.auth_context, event)
            if event:
                self.send('event', event)

    def on_get_logs(self, params):
        if not self.enabled:
            return
        log.info('on_get_logs: params %s', params)
        kwargs = {}
        event_type = params.get('event_type')
        if event_type:
            if event_type not in ('request', 'incident',
                                  'session', 'shell', 'job'):
                log.error("Invalid event type: %s", event_type)
            else:
                kwargs['event_type'] = event_type
        for key in ('error', 'newest', 'cloud_id',
                    'machine_id', 'script_id'):
            if key in params:
                kwargs[key] = params[key]
        if self.enforce_logs_for is not None:
            kwargs['owner_id'] = self.enforce_logs_for
        for key in ('start', 'stop', 'limit'):
            if key in params:
                try:
                    kwargs[key] = int(params[key])
                except:
                    log.error("Invalid value for '%s': %s", key, params[key])
        if not 0 < kwargs.get('limit', 0) <= 100:
            kwargs['limit'] = 100

        logs = []
        # filter events fr rbac reasons
        for entry in filter_list_logs(auth_context=self.auth_context,
                                      **kwargs):
            entry = self.filter_log_entry(entry)
            if entry:
                logs.append(entry)
        self.send('logs', logs)

    def send_stories(self, stype):
        kwargs = {'pending': True}
        if self.enforce_logs_for is not None:
            kwargs['owner_id'] = self.enforce_logs_for
        stories = get_stories(stype, **kwargs)
        ename = 'open_%ss' % stype
        log.info('Will emit %d %s for %s', len(stories), ename,
                 self.auth_context.user.email)
        if stype == 'incident':
            kwargs = {'limit': 10,
                     'finished_at': {'$gt': time.time() - 7 * 24 * 60 * 60}}
            if self.enforce_logs_for is not None:
                kwargs['owner_id'] = self.enforce_logs_for
            closed = get_stories(stype, **kwargs)
            log.info('Will emit %d closed_incidents for %s', len(closed),
                     self.auth_context.user.email)
            stories.extend(closed)
        self.send(ename, stories)

    def filter_log_entry(self, log_entry):
        log_entry.pop('_exc', None)
        log_entry.pop('_traceback', None)
        log_entry.pop('_stories', None)
        return log_entry

    def on_close(self, stale=False):
        if self.consumer is not None:
            try:
                self.consumer.stop()
            except Exception as exc:
                log.error("Error closing pika consumer: %r", exc)
        super(LogsConnection, self).on_close(stale=stale)


class ManageLogsConnection(LogsConnection):
    def on_open(self, conn_info):
        super(ManageLogsConnection, self).on_open(conn_info)
        if self.user.role != 'Admin':
            raise Exception("Non-admin tried to connect to "
                            "ManageLogsConnection: %s" % self.user.email)
        self.enforce_logs_for = None
        self.enabled = True

    def filter_log_entry(self, log_entry):
        return log_entry


def make_router():
    return SockJSRouter(
        MultiplexConnection.get(
            main=MainConnection,
            shell=mist.io.sock.ShellConnection,
            logs=LogsConnection,
            manage_logs=ManageLogsConnection,
        ),
        '/socket'
    )
