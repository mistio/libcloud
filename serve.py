import sys
import signal
import logging

from socketio.server import SocketIOServer
from pyramid.paster import get_app
from gevent import monkey; monkey.patch_all()
import gevent


def main():
    log = logging.getLogger(__name__)

    if len(sys.argv) > 1:
        port = int(sys.argv[1])
    else:
        port = 8081
    app = get_app('uwsgi.ini')

    server = SocketIOServer(('127.0.0.1', port), app, policy_server=False,
                            transports=['websocket', 'xhr-polling'])

    #def sigterm_handler(signum, frame):
    def sigterm_handler():
       log.info('received sigterm **************')
       for key, sock in server.sockets.items():
           sock.kill(detach=True)
       server.stop()
       log.info('received sigterm end **************')

    gevent.signal(signal.SIGTERM, sigterm_handler)

    log.info('Listening on port http://127.0.0.1:%s', port)
    server.serve_forever()


if __name__ == '__main__':
    main()
