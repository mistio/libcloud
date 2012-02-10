MEMCACHED_HOST = ['127.0.0.1:11211']

LISTEN_HOST = ('', 8888)

SESSION_OPTS = {
    'session.type': 'ext:memcached',
    'session.url': '127.0.0.1:11211',
    'session.cookie_expires': True,    
}