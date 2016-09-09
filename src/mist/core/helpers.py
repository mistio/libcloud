import os
import sys
import json
import zlib
import struct
import tarfile
import StringIO
import memcache
import datetime
import logging
import smtplib
import traceback

import mongoengine as me

from mongoengine import Q

from mongoengine import DoesNotExist

from time import time, sleep, strftime
from email.utils import formatdate, make_msgid

from Crypto.Cipher import AES
from Crypto.Hash import SHA256
from Crypto.Hash.HMAC import HMAC
from Crypto.Hash.SHA256 import SHA256Hash
from Crypto.Random import get_random_bytes

from pymongo import MongoClient
from bson.objectid import ObjectId
from base64 import urlsafe_b64encode

from pyramid.view import view_config as pyramid_view_config

from mist.core import config

from mist.core.exceptions import *
import mist.io.helpers
import mist.core.user.models

from social.exceptions import MissingBackend

from pyramid.httpexceptions import HTTPNotFound
from pyramid.httpexceptions import HTTPError

from social.apps.pyramid_app.utils import load_backend
from social.apps.pyramid_app.utils import load_strategy

from mist.core.rbac.models import PERMISSIONS
from mist.core.user.models import Promo


logging.basicConfig(level=config.PY_LOG_LEVEL,
                    format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)

log = logging.getLogger(__name__)

all_routes = {}


import mist.core.auth.methods


def snake_to_camel(s):
    return reduce(lambda y, z: y + z.capitalize(), s.split('_'))


def logging_view_decorator(func):
    """Decorator that logs a view function's request and response."""
    def logging_view(context, request):
        """Call view function and log API request and its response.

        If an exception is raised inside a view, then the exception handler
        view will be activated and the request along with its error response
        will be handled there.

        """

        # hack to preserve view function's name if an exception is raised
        # and handled by exception handler (otherwise we got exception_handler
        # as view_name)
        if not hasattr(request, 'real_view_name'):
            request.real_view_name = func.func_name

        # check if exception occurred
        try:
            response = func(context, request)
        except HTTPError as e:
            if request.path_info.startswith('/social_auth/complete'):
                log.info("There was a bad error during SSO connection: %s, and "
                         "request was %s" % (repr(e), request.__dict__))
            raise e
        # check if exception occured
        exc_flag = (config.LOG_EXCEPTIONS and
                    isinstance(context, Exception) and
                    not isinstance(context, MistError))

        if request.method in ('GET', 'HEAD') and not exc_flag:
            # only continue to log non GET/HEAD requests
            # that didn't raise exceptions)
            return response
        elif request.real_view_name in ('rule_triggered', 'not_found'):
            # don't log these views no matter what
            return response

        # log request #
        log_dict = {
            'event_type': 'request',
            'action': request.real_view_name,
            'request_path': request.path_info,
            'request_method': request.method,
            'request_ip': ip_from_request(request),
            'user_agent': request.user_agent,
            'response_code': response.status_code,
            'error': response.status_code >= 400,
        }

        # log original exception
        if isinstance(context, MistError):
            if context.orig_exc:
                log_dict['_exc'] = repr(context.orig_exc)
                log_dict['_exc_type'] = type(context.orig_exc)
                if context.orig_traceback:
                    log_dict['_traceback'] = context.orig_traceback
        elif isinstance(context, Exception):
            log_dict['_exc'] = repr(context)
            log_dict['_exc_type'] = type(context)
            log_dict['_traceback'] = traceback.format_exc()

        # log user
        session = request.environ['session']
        user = session.get_user(effective=False)
        #    swagIt(request,response,func)
        if user is not None:
            log_dict['user_id'] = user.id
            sudoer = session.get_user()
            if sudoer != user:
                log_dict['sudoer_id'] = sudoer.id
            auth_context = mist.core.auth.methods.auth_context_from_request(request)
            log_dict['owner_id'] = auth_context.owner.id
        else:
            log_dict['user_id'] = None
            log_dict['owner_id'] = None

        from mist.core.auth.models import ApiToken, datetime_to_str
        if isinstance(session, ApiToken):
            if not 'dummy' in session.name:
                log_dict['api_token_id'] = str(session.id)
                log_dict['api_token_name'] = session.name
                log_dict['api_token'] = session.token[:4] + '***CENSORED***'
                log_dict['token_expires'] = datetime_to_str(session.expires())

        # log matchdict and params
        params = dict(params_from_request(request))
        for key in ['email', 'cloud', 'machine', 'rule', 'script_id']:
            if key != 'email' and key in request.matchdict:
                if not key.endswith('_id'):
                    log_dict[key + '_id'] = request.matchdict[key]
                else:
                    log_dict[key] = request.matchdict[key]
                continue
            if key != 'email':
                key += '_id'
            if key in params:
                log_dict[key] = params.pop(key)
            if snake_to_camel(key) in params:
                log_dict[key] = params.pop(snake_to_camel(key))

        for key in ('priv', 'password', 'new_password', 'apikey', 'apisecret',
                    'cert_file', 'key_file'):
            if params.get(key):
                params[key] = '***CENSORED***'
        if log_dict['action'] == 'add_cloud':
            provider = params.get('provider')
            censor = {'vcloud': 'password',
                      'indonesian_vcloud': 'password',
                      'ec2': 'api_secret',
                      'rackspace': 'api_key',
                      'nephoscale': 'password',
                      'softlayer': 'api_key',
                      'digitalocean': 'token',
                      'gce': 'private_key',
                      'azure': 'certificate',
                      'linode': 'api_key',
                      'docker': 'auth_password',
                      'hp': 'password',
                      'openstack': 'password'}.get(provider)
            if censor and censor in params:
                params[censor] = '***CENSORED***'
        log_dict['request_params'] = params

        # log response body
        try:
            bdict = json.loads(response.body)
            for key in ('job_id', ):
                if key in bdict and key not in log_dict:
                    log_dict[key] = bdict[key]
            if 'cloud' in bdict and 'cloud_id' not in log_dict:
                log_dict['cloud_id'] = bdict['cloud']
            if 'machine' in bdict and 'machine_id' not in log_dict:
                log_dict['machine_id'] = bdict['machine']
            if log_dict['action'] == 'update_rule':
                if 'id' in bdict and 'rule_id' not in log_dict:
                    log_dict['rule_id'] = bdict['id']
            for key in ('priv', ):
                if key in bdict:
                    bdict[key] = '***CENSORED***'
            if 'token' in bdict:
                bdict['token'] = bdict['token'][:4] + '***CENSORED***'
            log_dict['response_body'] = json.dumps(bdict)
        except:
            log_dict['response_body'] = response.body

        # override logged action for specific views
        if log_dict['action'] == 'machine_actions':
            action = log_dict['request_params'].pop('action', None)
            if action:
                log_dict['action'] = '%s_machine' % action
        elif log_dict['action'] == 'toggle_cloud':
            state = log_dict['request_params'].pop('new_state', None)
            if state == '1':
                log_dict['action'] = 'enable_cloud'
            elif state == '0':
                log_dict['action'] = 'disable_cloud'
        elif log_dict['action'] == 'update_monitoring':
            if log_dict['request_params'].pop('action', None) == 'enable':
                log_dict['action'] = 'enable_monitoring'
            else:
                log_dict['action'] = 'disable_monitoring'

        # we save log_dict in mongo logging collection
        log_event(**log_dict)

        # if a bad exception didn't occur then return, else log it to file
        if not exc_flag:
            return response

        # log bad exception to file
        log.info("Bad exception occured, logging to file")
        lines = []
        lines.append("Exception: %s" % log_dict.pop('_exc'))
        lines.append("Exception type: %s" % log_dict.pop('_exc_type'))
        lines.append("Time: %s" % strftime("%Y-%m-%d %H:%M %Z"))
        lines += (
            ["%s: %s" % (key, value) for key, value in log_dict.items()
             if value and key != '_traceback']
        )
        for key in ('owner', 'user', 'sudoer'):
            _id = log_dict.get('%s_id' % key)
            if _id:
                try:
                    value = mist.core.user.models.Owner.objects.get(id=_id)
                    lines.append("%s: %s" % (key, value))
                except Owner.DoesNotExist:
                    pass
                except Exception as exc:
                    log.error("Error finding user in logged exc: %r", exc)
        lines.append("-" * 10)
        lines.append(log_dict['_traceback'])
        lines.append("=" * 10)
        msg = "\n".join(lines) + "\n"
        directory = "var/log/exceptions"
        if not os.path.exists(directory):
            os.makedirs(directory)
        filename = "%s/%s" % (directory, int(time()))
        with open(filename, 'w+') as f:
            f.write(msg)
            # traceback.print_exc(file=f)

        return response

    return logging_view


def view_config(*args, **kwargs):
    """Override pyramid's view_config to log API requests and responses."""

    return pyramid_view_config(*args, decorator=logging_view_decorator,
                               **kwargs)


def params_from_request(request):
    """Get the parameters dict from request.

    Searches if there is a json payload or http parameters and returns
    the dict.

    """
    try:
        params = request.json_body
    except:
        params = request.params
    return params or {}


def user_from_field(key, value):
    return mist.core.user.models.User.objects.get(**{key:value})


class CheckSumError(Exception):
    pass


def _lazysecret(secret, blocksize=32, padding='}'):
    """pads secret if not legal AES block size (16, 24, 32)"""
    if not len(secret) in (16, 24, 32):
        return secret + (blocksize - len(secret)) * padding
    return secret


def encrypt(plaintext, secret, lazy=True, checksum=True):
    """encrypt plaintext with secret
    plaintext   - content to encrypt
    secret      - secret to encrypt plaintext
    lazy        - pad secret if less than legal blocksize (default: True)
    checksum    - attach crc32 byte encoded (default: True)
    returns ciphertext
    """

    secret = _lazysecret(secret) if lazy else secret
    encobj = AES.new(secret, AES.MODE_CFB, 'q'*16)

    if plaintext.__class__ is unicode:
        plaintext = plaintext.encode('utf-8')

    if checksum:
        plaintext += struct.pack("i", zlib.crc32(plaintext))

    return encobj.encrypt(plaintext).encode('hex')


def decrypt(ciphertext, secret, lazy=True, checksum=True):
    """decrypt ciphertext with secret
    ciphertext  - encrypted content to decrypt
    secret      - secret to decrypt ciphertext
    lazy        - pad secret if less than legal blocksize (default: True)
    checksum    - verify crc32 byte encoded checksum (default: True)
    returns plaintext
    """

    secret = _lazysecret(secret) if lazy else secret

    encobj = AES.new(secret, AES.MODE_CFB, 'q'*16)
    plaintext = encobj.decrypt(ciphertext.decode('hex'))

    if checksum:
        crc, plaintext = (plaintext[-4:], plaintext[:-4])
        if not crc == struct.pack("i", zlib.crc32(plaintext)):
            raise CheckSumError("checksum mismatch")

    return plaintext


def encrypt2(plaintext, key=config.SECRET, key_salt='', no_iv=False):
    """Encrypt shit the right way"""

    # sanitize inputs
    key = SHA256.new(key + key_salt).digest()
    if len(key) not in AES.key_size:
        raise Exception()
    if isinstance(plaintext, unicode):
        plaintext = plaintext.encode('utf-8')

    # pad plaintext using PKCS7 padding scheme
    padlen = AES.block_size - len(plaintext) % AES.block_size
    plaintext += chr(padlen) * padlen

    # generate random initialization vector using CSPRNG
    iv = '\0' * AES.block_size if no_iv else get_random_bytes(AES.block_size)

    # encrypt using AES in CFB mode
    ciphertext = AES.new(key, AES.MODE_CFB, iv).encrypt(plaintext)

    # prepend iv to ciphertext
    if not no_iv:
        ciphertext = iv + ciphertext

    # return ciphertext in hex encoding
    return ciphertext.encode('hex')


def decrypt2(ciphertext, key=config.SECRET, key_salt='', no_iv=False):
    """Decrypt shit the right way"""

    # sanitize inputs
    key = SHA256.new(key + key_salt).digest()
    if len(key) not in AES.key_size:
        raise Exception()
    if len(ciphertext) % AES.block_size:
        raise Exception()
    try:
        ciphertext = ciphertext.decode('hex')
    except TypeError:
        log.warning("Ciphertext wasn't given as a hexadecimal string.")

    # split initialization vector and ciphertext
    if no_iv:
        iv = '\0' * AES.block_size
    else:
        iv = ciphertext[:AES.block_size]
        ciphertext = ciphertext[AES.block_size:]

    # decrypt ciphertext using AES in CFB mode
    plaintext = AES.new(key, AES.MODE_CFB, iv).decrypt(ciphertext)

    # validate padding using PKCS7 padding scheme
    padlen = ord(plaintext[-1])
    if padlen < 1 or padlen > AES.block_size:
        raise Exception()
    if plaintext[-padlen:] != chr(padlen) * padlen:
        raise Exception()
    plaintext = plaintext[:-padlen]

    return plaintext


def clear_cache(key):
    """Clear cached response for key.

    """
    cache = memcache.Client(config.MEMCACHED_HOST)
    cache.delete(str(key))
    log.info("clearing cache for key %s" % key)


def log_event(owner_id, event_type, action, error=None, story_id='',
              user_id=None, _mongo_conn=None, **kwargs):
    """Log dict of the keyword arguments passed"""
    conn = _mongo_conn if _mongo_conn else MongoClient(config.MONGO_URI)
    coll = conn['mist'].logging

    try:
        def _default(obj):
            return {'_python_object': str(obj)}

        event = {
            'owner_id': str(owner_id),
            'type': str(event_type),
            'action': str(action),
            'time': time(),
            'error': error if error is not None else False,
            'extra': json.dumps(kwargs, default=_default),
        }
        if user_id:
            event['user_id'] = user_id
            event['email'] = mist.core.user.models.User.objects.get(id=user_id).email
        for key in ('cloud_id', 'machine_id', 'script_id', 'rule_id',
                    'job_id', 'shell_id', 'session_id', 'incident_id'):
            if key in kwargs:
                event[key] = kwargs.pop(key)
        event['_id'] = str(coll.save(event.copy()))
        try:
            stories = log_story(event, _mongo_conn=conn)
        except Exception as exc:
            log.error("failed to log story: %s %s %s %s %s Error %r",
                      owner_id, event_type, error, action, kwargs, exc)
            stories = []
    except Exception as exc:
        log.error("failed to log event: %s %s %s %s %s Error %r",
                  owner_id, event_type, error, action, kwargs, exc)
        return
    finally:
        if not _mongo_conn:
            conn.close()

    # broadcast events to rabbitmq 'events' exchange
    parts = ['owner_id', 'type', 'action']
    keys = [str(event[key]).lower().replace('.', '^') for key in parts]
    keys.append('true' if event['error'] else 'false')
    routing_key = '.'.join(keys)
    _event = event.copy()
    _event['_stories'] = stories
    mist.io.helpers.amqp_publish('events', routing_key, _event,
                                 ex_type='topic', ex_declare=True)
    event.pop('extra')
    event.update(kwargs)
    return event


def log_story(event, _mongo_conn=None):
    fields = ('owner_id', 'user_id',
              'cloud_id', 'machine_id', 'script_id', 'rule_id',
              'job_id', 'incident_id', 'shell_id', 'session_id')
    story = {'log_ids': [event['_id']], 'error': event['error'],
             'started_at': event['time'], 'finished_at': 0}
    story.update({key: event[key] for key in event if key in fields})
    etype, eaction = event['type'], event['action']
    conn = _mongo_conn if _mongo_conn else MongoClient(config.MONGO_URI)
    coll = conn['mist'].stories

    # find all relevant stories
    prev_stories, new_stories = [], []
    # autodiscover/autocreate relevant stories based on
    # job_id, incident_id, shell_id, session_id
    for story_type in ('job', 'incident', 'shell', 'session'):
        story_id_lbl = '%s_id' % story_type
        if story_id_lbl in story:
            story_ids = story[story_id_lbl]
            if isinstance(story_ids, basestring):
                story_ids = story_ids.split(',')
            for story_id in story_ids:
                prev_story = coll.find_one({'story_id': story_id})
                if prev_story:
                    prev_stories.append(prev_story)
                else:
                    _story = {'type': story_type, 'story_id': story_id}
                    _story.update(story)
                    new_stories.append(_story)
    # manual discovery of relevant stories for specific cases
    # close any relevant incidents if appropriate
    closes_inc = ('update_rule', 'delete_rule', 'destroy_machine',
                  'disable_monitoring')
    if event.get('owner_id') and eaction in closes_inc:
        log.error('event will close incident(s): %s', event)
        incident_stories = []
        # find all open incidents matching this event
        query = {'owner_id': event['owner_id'],
                 'type': 'incident', 'finished_at': 0}
        for key in ('cloud_id', 'machine_id', 'rule_id'):
            if key in event:
                query[key] = event[key]
        # append them to prev_stories so that the event will be logged there
        # and the incident will be closed
        log.error('incidents query: %s', query)
        for story in conn['mist'].stories.find(query):
            log.error('Found incident to be closed: %s', story)
            prev_stories.append(story)

    ret = []

    # create new stories
    for story in new_stories:
        # if log came with an error, close the story (single event story)
        if story['error']:
            story['finished_at'] = event['time']

        # start create machine story (possibly for multiple machines)
        if etype == 'request' and eaction == 'create_machine':
            try:
                params = json.loads(event['extra'])['request_params']
            except Exception as exc:
                log.error("log_story: Couldn't load params %r", exc)
                params = {}
            quantity = params.get('quantity', 1)
            story['quantity'] = quantity
            subres = {'success': 0, 'error': 0, 'skipped': 0,
                      'pending': quantity}
            summary = {'create': subres.copy(), 'probe': subres.copy()}
            if not params.get('async'):
                summary['create']['pending'] = 0
                summary['create']['success'] = 1
            if params.get('monitoring'):
                summary['monitoring'] = subres.copy()
            if params.get('script_id') or params.get('script'):
                summary['script'] = subres.copy()
            story['summary'] = summary

        # start incident story
        # elif etype == 'incident' and eaction == 'rule_triggered':
            # TODO: put custom logic for incident stories here

        coll.save(story)
        ret.append((story['story_id'], story['type']))

    # append to previous stories
    for story in prev_stories:
        started = conn['mist'].logging.find_one(
            {'_id': ObjectId(story['log_ids'][0])}
        )
        if 'extra' in started:
            try:
                # bring extra key-value pairs to top level
                for key, val in json.loads(started['extra']).items():
                    started[key] = val
                started.pop('extra')
            except:
                pass
        update = {'$push': {'log_ids': event['_id']}, '$set': {}}
        if event['error']:
            update['$set']['error'] = event['error']
        stype = story['type']
        etype, eaction = event['type'], event['action']
        if stype == 'shell' and etype == 'shell' and eaction == 'close':
            update['$set']['finished_at'] = event['time']
        elif stype == 'session':
            if etype == 'session' and eaction == 'disconnect':
                update['$set']['finished_at'] = event['time']
        elif stype == 'incident':
            # close incident if a relevent request specified above
            if eaction in closes_inc:
                update['$set']['finished_at'] = event['time']
            # or if we got a rule_untriggered log entry
            elif etype == 'incident' and eaction == 'rule_untriggered':
                update['$set']['finished_at'] = event['time']
        elif stype == 'job':
            if etype == 'job':
                if started['action'] == 'run_script':
                    if eaction == 'script_finished':
                        update['$set']['finished_at'] = event['time']
                elif started['action'] in ['create_stack', 'execute_workflow',
                                           'workflow_started']:
                    if eaction == 'workflow_finished':
                        update['$set']['finished_at'] = event['time']
                elif started['action'] == 'deploy_collectd_started':
                    if eaction == 'deploy_collectd_finished':
                        update['$set']['finished_at'] = event['time']
                elif started['action'] == 'undeploy_collectd_started':
                    if eaction == 'undeploy_collectd_finished':
                        update['$set']['finished_at'] = event['time']
                elif started['action'] == 'create_machine':
                    assert 'summary' in story
                    inc = {}
                    if eaction == 'machine_creation_finished':
                        inc['summary.create.pending'] = -1
                        if not event['error']:
                            inc['summary.create.success'] = 1
                        else:
                            inc['summary.create.error'] = 1
                            inc['summary.probe.skipped'] = 1
                            inc['summary.probe.pending'] = -1
                            if 'script' in story['summary']:
                                inc['summary.script.skipped'] = 1
                                inc['summary.script.pending'] = -1
                            if 'monitoring' in story['summary']:
                                inc['summary.monitoring.skipped'] = 1
                                inc['summary.monitoring.pending'] = -1
                    elif eaction == 'probe':
                        inc['summary.probe.pending'] = -1
                        if not event['error']:
                            inc['summary.probe.success'] = 1
                        else:
                            inc['summary.probe.error'] = 1
                            if 'script' in story['summary']:
                                inc['summary.script.skipped'] = 1
                                inc['summary.script.pending'] = -1
                            if 'monitoring' in story['summary']:
                                inc['summary.monitoring.skipped'] = 1
                                inc['summary.monitoring.pending'] = -1
                    elif eaction in ('deploy_collectd_finished',
                                     'enable_monitoring_failed'):
                        assert 'monitoring' in story['summary']
                        inc['summary.monitoring.pending'] = -1
                        if not event['error']:
                            inc['summary.monitoring.success'] = 1
                        else:
                            inc['summary.monitoring.error'] = 1
                    elif eaction in ('deployment_script_finished',
                                     'script_finished'):
                        assert 'script' in story['summary']
                        inc['summary.script.pending'] = -1
                        if not event['error']:
                            inc['summary.script.success'] = 1
                        else:
                            inc['summary.script.error'] = 1
                    update['$inc'] = inc
                    # atomic updates
                    update = {key: val for key, val in update.items()
                              if val}
                    if update:
                        conn['mist'].stories.update(
                            {'story_id': story['story_id']}, update
                        )
                    story = coll.find_one({'story_id': story['story_id']})
                    update = {}
                    pending = 0
                    for key in story['summary']:
                        pending += story['summary'][key].get('pending', 0)
                    if not pending:
                        update = {'$set': {'finished_at': event['time']}}
        update = {key: val for key, val in update.items()
                  if val}
        if update:
            conn['mist'].stories.update({'story_id': story['story_id']},
                                        update)
        ret.append((story['story_id'], story['type']))
    if not _mongo_conn:
        conn.close()
    return ret


def close_story(story_id):
    conn = MongoClient(config.MONGO_URI)    # todo vasilief
    conn['mist'].stories.remove({'story_id': story_id})
    conn.close()


def get_stories(story_type='', owner_id='', user_id='',
                cloud_id='', machine_id='', script_id='', rule_id='',
                error=False, pending=None, sort='started_at', sort_order=-1,
                limit=0, **kwargs):
    query = kwargs
    if story_type:
        query['type'] = story_type
    if owner_id:
        query['owner_id'] = owner_id
    if user_id:
        query['user_id'] = user_id
    if cloud_id:
        query['cloud_id'] = cloud_id
    if machine_id:
        query['machine_id'] = machine_id
    if script_id:
        query['script_id'] = script_id
    if rule_id:
        query['rule_id'] = rule_id
    if pending is True:
        query['finished_at'] = 0
    elif pending is False:
        query['finished_at'] = {'$ne': 0}
    if error:
        query['error'] = {'$nin': [None, False]}

    conn = MongoClient(config.MONGO_URI)   # todo vasil
    coll = conn['mist'].stories
    stories = list(coll.find(query or {}).sort(sort, sort_order).limit(limit))
    log_ids = [ObjectId(log_id)
               for story in stories for log_id in story['log_ids']]
    events = {}
    for event in conn['mist'].logging.find({'_id': {'$in': log_ids}}):
        events[str(event.pop('_id'))] = event
    for story in stories:
        story.pop('_id')
        story['logs'] = []
        for log_id in story.pop('log_ids'):
            if log_id in events:
                event = events[log_id]
                if 'extra' in event:
                    try:
                        # bring extra key-value pairs to top level
                        for key, val in json.loads(event['extra']).items():
                            event[key] = val
                        event.pop('extra')
                    except:
                        pass
            else:
                log.error('Log_id %s not found', log_id)
                event = {}
            story['logs'].append(event)
    return stories


def get_story(story_id):
    stories = get_stories(story_id=story_id)
    if not stories:
        raise NotFoundError(story_id)
    if len(stories) > 1:
        log.error('MULTIPLE ENTRIES WITH SAME STORY ID?????')
    return stories[0]


def subscribe_log_events_raw(callback=None, routing_keys=('#')):
    raise NotImplementedError()  # change email to owner.id etc
    def preparse_event_dec(func):
        def wrapped(msg):
            try:
                # bring extra key-value pairs to top level
                for key, val in json.loads(msg.body.pop('extra')).items():
                    msg.body[key] = val
            except:
                pass
            return func(msg)
        return wrapped

    def echo(msg):
        event = msg.body
        # print msg.delivery_info.get('routing_key'),
        try:
            if 'email' in event and 'type' in event and 'action' in event:
                print event.pop('email'), event.pop('type'), \
                    event.pop('action')
            err = event.pop('error', False)
            if err:
                print '  error:', err
            time = event.pop('time')
            if time:
                print '  date:', datetime.datetime.fromtimestamp(time)
            for key, val in event.items():
                print '  %s: %s' % (key, val)
        except:
            print event

    if callback is None:
        callback = echo
    callback = preparse_event_dec(callback)
    log.info('Subscribing to log events with routing keys %s', routing_keys)
    mist.io.helpers.amqp_subscribe('events', callback, ex_type='topic',
                                   routing_keys=routing_keys)


def subscribe_log_events(callback=None, email='*', event_type='*', action='*',
                         error='*'):
    raise NotImplementedError()  # change email to owner.id etc
    keys = [str(var).lower().replace('.', '^')
            for var in (email, event_type, action, error)]
    routing_key = '.'.join(keys)
    subscribe_log_events_raw(callback, [routing_key])


def get_log_events(owner_id='', user_id='', event_type='', action='',
                   error=None, start=0, stop=0, limit=0, newest=True,
                   **kwargs):
    """
    Get logging events
    :param owner_id:
    :param user_id:
    :param event_type:
    :param action:
    :param error:
    :param start:
    :param stop:
    :param limit:
    :param newest:
    :param kwargs:
    :return:
    """

    connection = MongoClient(config.MONGO_URI)
    logging = connection['mist'].logging
    query = kwargs
    if owner_id:
        query['owner_id'] = owner_id
    if user_id:
        query['user_id'] = user_id
    if event_type:
        if isinstance(event_type, basestring):
            event_type = event_type.split(',')
        try:
            query['type'] = {'$in': list(event_type)}
        except:
            pass
    if action:
        query['action'] = action
    if error:
        query['error'] = {'$nin': [None, False]}
    timerange = {}
    if start:
        timerange['$gte'] = start
    if stop:
        timerange['$lt'] = stop
    if timerange:
        query['time'] = timerange
    order = -1 if newest is True else None
    cursor = logging.find(query).sort('time', order).limit(limit)
    for event in cursor:
        event.pop('_id')  # remove mongo _id field
        try:
            # bring extra key-value pairs to top level
            for key, val in json.loads(event.pop('extra')).items():
                event[key] = val
        except:
            pass

        if not event.get('type') or not event.get('action'):
            log.error("Event missing type or action: %s", event)
            continue
        yield event
    connection.close()


def send_email(subject, body, recipients, sender=None, bcc=None, attempts=3):
    """Send email.

    subject: email's subject
    body: email's body
    recipients: an email address as a string or an iterable of email addresses
    sender: the email address of the sender. default value taken from config

    """
    if isinstance(subject, str):
        subject = subject.decode('utf-8', 'ignore')

    if not sender:
        sender = config.EMAIL_FROM
    if isinstance(recipients, basestring):
        recipients = [recipients]
    headers = [
        "From: %s" % sender,
        "To: %s" % ", ".join(recipients),
        "Subject: %s" % subject,
        "Date: %s" % formatdate(),
        "Message-ID: %s" % make_msgid()
    ]
    if bcc:
        headers.append("Bcc: %s" % bcc)
        recipients.append(bcc)

    if isinstance(body, str):
        body = body.decode('utf8')

    message = "%s\r\n\r\n%s" % ("\r\n".join(headers), body)
    message = message.encode('utf-8', 'ignore')

    mail_settings = config.MAILER_SETTINGS
    host = mail_settings.get('mail.host')
    port = mail_settings.get('mail.port', '5555')
    username = mail_settings.get('mail.username')
    password = mail_settings.get('mail.password')
    tls = mail_settings.get('mail.tls')
    starttls = mail_settings.get('mail.starttls')

    # try 3 times to circumvent network issues
    for attempt in range(attempts):
        try:
            if tls and not starttls:
                server = smtplib.SMTP_SSL(host, port)
            else:
                server = smtplib.SMTP(host, port)
            if tls and starttls:
                server.starttls()
            if username:
                server.login(username, password)

            ret = server.sendmail(sender, recipients, message)
            server.quit()
            return True
        except smtplib.SMTPException as exc:
            if attempt == attempts - 1:
                log.error("Could not send email after %d retries! Error: %r",
                          attempts, exc)
                return False
            else:
                log.warn("Could not send email! Error: %r", exc)
                log.warn("Retrying in 5 seconds...")
                sleep(5)


def ip_from_request(request):
    """Extract IP address from HTTP Request headers."""
    return (request.get('HTTP_X_REAL_IP') or
            request.get('HTTP_X_FORWARDED_FOR') or
            request.get('REMOTE_ADDR') or
            '0.0.0.0')


def curr_plan_as_dict(owner):
    """Returns the current user plan as a dict to be sent to javascript.

    If no plan exists, it returns an empty dict.
    If a plan is expired, the has_expired flag is set.

    """
    if not owner.plans:
        return {}
    plan = owner.plans[-1]
    return {
        'title': plan.title,
        'started': plan.started,
        'expiration': plan.expiration,
        'promo_code': plan.promo_code,
        'has_expired': plan.has_expired(),
        'isTrial': plan.isTrial,
        'machine_limit': plan.machine_limit,
    }


def get_all_user_plan_info(user):
    """
    Helper function returns a view of user current plan
    and available promo codes
    """
    def promo_reduced_view(promo):
        return {
            'plans': promo.plans,
            'title': promo.code,
            'discount': promo.discount,
            'duration': promo.duration,
            'expiration': datetime.date.fromtimestamp(promo.expiration).isoformat(),
            'description': promo.describe(),
            'stripe_coupon_id': promo.stripe_coupon_id,
            'send_to_purchase': promo.send_to_purchase
        }
    promos = []
    promo_objects = Promo.objects(code__in=user.promo_codes,
                                  expiration__gt=time())  # was expiration
    for promo in promo_objects:
        promos.append(promo_reduced_view(promo))
    curr_plan = curr_plan_as_dict(user)
    if curr_plan:
        if curr_plan.get('promo_code'):
            try:
                promo = Promo.objects.get(code=curr_plan['promo_code'])
                curr_plan['promo_code'] = promo_reduced_view(promo)
            except DoesNotExist:
                log.info("No promo with code %s found for user"
                         " %s" % (curr_plan['promo_code'], user.email))
                curr_plan['promo_code'] = None
        else:
            curr_plan['promo_code'] = None

    return curr_plan, promos


def choose_monitor_server():
    """Returns the server responsible for monitoring the specified machine.

    Do some nifty balancing and return the IP of the relevant monitor server.
    TODO: Replace dummy code

    """
    # connection = MongoClient(config.MONGO_URI)
    # monitors = connection['mist'].monitors.find({'status': 'active'})
    # log.debug("monitor = '%s' (%d)" % (monitors, monitors.count()))
    # best_monitor = monitors[0]
    # for monitor in monitors:
    #     if monitor['users'] < best_monitor['users']:
    #         best_monitor = monitor
    # return best_monitor
    return {'uri': config.MONITOR_URI}


def get_subscription_history(owner):
    """Return the subscription history of the user.

    Returns a list of the subscription events for a user. The list contains
    dict with 'title', 'action' and 'time' fields. It is used to display
    a user's subscription history in the account page.

    """
    history = []
    for plan in owner.plans:
        if plan.started:
            history.append({
                'title': plan.title,
                'action': 'started',
                'time': plan.started,
                'promo_code': plan.promo_code,
                'isTrial': plan.isTrial,
            })
        if plan.expiration:
            action = 'expired' if plan.expiration < time() else 'will expire'
            history.append({
                'title': plan.title,
                'action': action,
                'time': plan.expiration,
                'promo_code': plan.promo_code,
                'isTrial': plan.isTrial,
            })
    return history


def has_beta_access(user):
    """Returns flag defining whether the frontend will display beta features"""
    if user.role == 'Admin':
        return True
    if user.email in config.BETA_ACCESS_USERS:
        return True
    return user.beta_access


def ts_to_str(timestamp):
    """Return a timestamp as a nicely formated datetime string."""
    try:
        date = datetime.datetime.fromtimestamp(timestamp)
        date_string = date.strftime("%d/%m/%Y %H:%M %Z")
        return date_string
    except:
        return None

def mac_sign(kwargs=None, expires=None, key='', mac_len=0, mac_format='hex'):
    key = key or config.SIGN_KEY
    if not key:
        raise Exception('No key configured for signing the HMAC')
    if not kwargs:
        raise Exception('No message provided to be signed')
    if expires:
        kwargs['_expires'] = int(time() + expires)
    parts = ["%s=%s" % (key, kwargs[key]) for key in sorted(kwargs.keys())]
    msg = "&".join(parts)
    hmac = HMAC(str(key), msg=str(msg), digestmod=SHA256Hash())
    if mac_format == 'b64':
        tag = urlsafe_b64encode(hmac.digest()).rstrip('=')
    elif mac_format == 'bin':
        tag = hmac.digest()
    else:
        tag = hmac.hexdigest()
    if mac_len:
        tag = tag[:mac_len]
    kwargs['_mac'] = tag


def mac_verify(kwargs=None, key='', mac_len=0, mac_format='hex'):
    key = key or config.SIGN_KEY
    if not key:
        raise Exception('No key configured for HMAC verification')
    if not kwargs:
        raise Exception('No message provided to be verified')
    expiration = kwargs.get('_expires', 0)
    mac = kwargs.pop('_mac', '')
    mac_sign(kwargs=kwargs, key=key, mac_len=mac_len, mac_format=mac_format)
    fresh_mac = kwargs.get('_mac', '')
    if not fresh_mac or fresh_mac != mac:
        raise Exception('Bad HMAC')
    if expiration and expiration < time():
        raise Exception('HMAC expired')
    for kw in ('_expires', '_mac'):
        if kw in kwargs:
            del kwargs[kw]


def tarball_from_files(files):
    """Files must be a dict with filenames as keys and contents as values"""
    fobj = StringIO.StringIO()
    tarball = tarfile.open(fileobj=fobj, mode='w:gz')
    for name, content in files.items():
        fobj_tmp = StringIO.StringIO(content)
        tinfo = tarfile.TarInfo(name)
        tinfo.size = len(content)
        tarball.addfile(tinfo, fileobj=fobj_tmp)
    tarball.close()
    fobj.seek(0)
    return fobj.read()


def transform_resource_properties(params):
    resource_type_params = {
        "image": ["cloud_id", "image_id"],
        "network": ["cloud_id", "network_id"],
        "machine": ["cloud_id", "machine_id"],
        "script": ["script_id"],
        "key": ["key_id"],
        "cloud": ["cloud_id"],
        "template": ["template_id"],
        "stack": ["stack_id"]
    }
    args = []
    for resource_type in resource_type_params:
        valid = True
        for param in resource_type_params[resource_type]:
            if not params.get(param):
                valid = False
        if valid:
            break
    if valid:
        for param in resource_type_params[resource_type]:
            args.append(params.get(param))
    else:
        return "", []
    return resource_type, args


def initiate_social_auth_request(request, route_name=None, backend=None):
    if not backend:
        backend = request.matchdict.get('backend')
        if not backend:
            log.info('Backend was not found in the request. Request object was '
                     '%s', request.__dict__)
            raise HTTPNotFound('Missing backend')

    uri = request.route_url(route_name, backend=backend) if route_name else ''

    request.strategy = load_strategy(request)
    try:
        request.backend = load_backend(request.strategy, backend, uri)
    except MissingBackend as e:
        log.info("There was an exception when completing oauth2 connect "
                 "request: %s. Request object was %s" % (repr(e),
                                                         request.__dict__))
        raise HTTPNotFound("Mist.io does not support oauth2 authentication "
                           "with %s\n" % backend)

rtype_to_classpath = {
    'cloud': 'mist.core.cloud.models.Cloud',
    'machine': 'mist.core.cloud.models.Machine',
    'script': 'mist.core.script.models.Script',
    'key': 'mist.core.keypair.models.Keypair',
    'keypair': 'mist.core.keypair.models.Keypair',
    'template': 'mist.core.orchestration.models.Template',
    'stack': 'mist.core.orchestration.models.Stack',
    'tunnel': 'mist.core.vpn.models.Tunnel',
}


def get_resource_model(rtype):
    model_path = rtype_to_classpath[rtype]
    mod, member = model_path.rsplit('.', 1)
    __import__(mod)
    return getattr(sys.modules[mod], member)


def get_object_with_id(owner, rid, rtype, *args, **kwargs):
    query = {}
    if rtype in ['machine', 'network', 'image', 'location']:
        if 'cloud_id' not in kwargs:
            raise RequiredParameterMissingError('No cloud id provided')
        else:
            query.update({'cloud': kwargs['cloud_id']})
    if rtype == 'machine':
        query.update({'machine_id': rid})
    else:
        query.update({'id': rid})

    if rtype not in ['machine', 'image']:
        query.update({'owner': owner})

    try:
        resource_obj = get_resource_model(rtype).objects.get(**query)
    except DoesNotExist:
        raise NotFoundError('Resource with this id could not be located')

    return resource_obj
