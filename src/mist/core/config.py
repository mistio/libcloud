MEMCACHED_HOST = ['127.0.0.1:11211']

LISTEN_HOST = ('', 6543)

SESSION_OPTS = {
    'session.type': 'ext:memcached',
    'session.url': '127.0.0.1:11211',
    'session.cookie_expires': True,    
}

JOBQUEUE_LIMIT = 20

SECRET = "saltypepper"