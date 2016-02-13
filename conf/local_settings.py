GRAPHITE_ROOT = '/srv/graphite'
CONF_DIR = '/srv/graphite/conf'
STORAGE_DIR = '/svr/graphite/storage/'
CONTENT_DIR = '/srv/graphite/webapp/content'
WHISPER_DIR = '/svr/graphite/storage/whisper'
LOG_DIR = '/srv/graphite/storage/log/'
INDEX_FILE = '/srv/graphite/storage/search_index'  # Search index file
DATABASES = {
    'default': {
        'NAME': '/srv/graphite/storage/graphite.db',
        'ENGINE': 'django.db.backends.sqlite3',
        'USER': '',
        'PASSWORD': '',
        'HOST': '',
        'PORT': ''
    }
}

CLUSTER_SERVERS = []
# List all local running carbon-cache instances (their cache query ports)
CARBONLINK_HOSTS = ['127.0.0.1:7002']

LOG_RENDERING_PERFORMANCE = False
LOG_CACHE_PERFORMANCE = False
LOG_METRIC_ACCESS = False
