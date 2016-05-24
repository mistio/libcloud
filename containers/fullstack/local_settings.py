GRAPHITE_ROOT = '/srv/graphite'
CONF_DIR = '/srv/graphite/conf'
STORAGE_DIR = '/data/'
CONTENT_DIR = '/srv/graphite/webapp/content'
WHISPER_DIR = '/data/whisper'
LOG_DIR = '/var/log/'
INDEX_FILE = '/data/search_index'  # Search index file
DATABASES = {
    'default': {
        'NAME': '/data/graphite.db',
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
