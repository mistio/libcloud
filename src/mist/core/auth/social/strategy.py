import mist.core.config

from mist.core.exceptions import RedirectError

from social.utils import build_absolute_uri
from social.apps.pyramid_app.utils import get_helper
from social.strategies.pyramid_strategy import PyramidStrategy

import logging

log = logging.getLogger(__name__)


class MistStrategy(PyramidStrategy):
    """
    a class that overrides the PyramidStrategy and handles the integration with
     beaker session
    """
    REVOKE_TOKENS_ON_DISCONNECT = True
    GITHUB_REVOKE_TOKENS_ON_DISCONNECT = True

    def __init__(self, storage, request, tpl=None):
        super(MistStrategy, self).__init__(storage, request, tpl)

    def session_get(self, name, default=None):
        """Return session value for given key"""
        if name:
            session = self.request.environ['session']
            return session.context.get(name, default)
        return default

    def session_set(self, name, value):
        """Set session value for given key"""
        if name:
            session = self.request.environ['session']
            session.context[name] = value
            session.save()

    def session_pop(self, name):
        """Pop session value for given key"""
        session = self.request.environ['session']
        if name and name in session.context:
            del session.context[name]
            session.save()

    def redirect(self, url):
        if url is None:
            raise ValueError('url is None')
        raise RedirectError(url)

    def build_absolute_uri(self, path=None):
        """Build absolute URI with given (optional) path"""
        log.info('Building absolute uri for host url %s and path %s' %
                 (mist.core.config.CORE_URI, path))
        host_url = mist.core.config.CORE_URI
        if path is not None and path != '':
            social_auth_prefix = get_helper("PREFIX")
            context_path = path.split(social_auth_prefix)
            if len(context_path) > 1:
                context_path = context_path[1]
            if not host_url.endswith('/'):
                host_url += '/'
            if social_auth_prefix.startswith('/'):
                social_auth_prefix = social_auth_prefix[1:]
            if social_auth_prefix.endswith('/') and context_path.startswith(
                    '/'):
                context_path = context_path[1:]
            host_url += social_auth_prefix + context_path
        return build_absolute_uri(host_url, None)
