import os
import json
import zlib
import struct
import tarfile
import StringIO
import memcache
from Crypto.Cipher import AES
from Crypto.Hash import SHA256
from Crypto.Random import get_random_bytes
from time import time, sleep, strftime
import datetime
from pymongo import MongoClient
from bson.objectid import ObjectId
import jwt
import uuid
from contextlib import contextmanager
from copy import deepcopy
from random import randrange
from base64 import urlsafe_b64encode, urlsafe_b64decode
import smtplib
from random import getrandbits
from email.utils import formatdate, make_msgid
import urllib
import traceback
from functools import wraps
from Crypto.Hash.HMAC import HMAC
from Crypto.Hash.SHA256 import SHA256Hash

from pyramid.response import Response
from pyramid.view import view_config as pyramid_view_config
import beaker.session

from mist.io.helpers import amqp_subscribe, amqp_publish
from mist.core.exceptions import *
from mist.core import config
import mist.core.model

import logging
logging.basicConfig(level=config.PY_LOG_LEVEL,
                    format=config.PY_LOG_FORMAT,
                    datefmt=config.PY_LOG_FORMAT_DATE)
log = logging.getLogger(__name__)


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

        # send request to view and get response
        response = func(context, request)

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
        try:
            log_dict['email'] = user_from_request(request).email
            if request.environ['beaker.session'].get('su'):
                log_dict['sudoer'] = request.environ['beaker.session']['email']
        except UserUnauthorizedError:
            log_dict['email'] = None

        # log matchdict
        if 'cloud' in request.matchdict:
            log_dict['cloud_id'] = request.matchdict['cloud']
        if 'machine' in request.matchdict:
            log_dict['machine_id'] = request.matchdict['machine']
        if 'script_id' in request.matchdict:
            log_dict['script_id'] = request.matchdict['script_id']
        if 'rule' in request.matchdict:
            log_dict['rule_id'] = request.matchdict['rule']

        # log params
        params = dict(params_from_request(request))
        if 'email' in params and not log_dict['email']:
            log_dict['email'] = params.pop('email')
        if 'cloud_id' not in log_dict:
            if 'cloud_id' in params:
                log_dict['cloud_id'] = params.pop('cloud_id')
            elif 'cloudId' in params:
                log_dict['cloud_id'] = params.pop('cloudId')
        if 'machine_id' not in log_dict:
            if 'machine_id' in params:
                log_dict['machine_id'] = params.pop('machine_id')
            elif 'machineId' in params:
                log_dict['machine_id'] = params.pop('machineId')
        if 'script_id' not in log_dict and 'script_id' in params:
            log_dict['script_id'] = params['script_id']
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
    if "backend_id" in params:
        params['cloud_id'] = params.pop('backend_id')
    if "backend" in params:
        params['cloud'] = params.pop('backend')
    return params


def user_from_email(email):
    """Given request and email, initiate User from request settings
    and find user by email.

    """
    user = mist.core.model.User()
    user.get_from_email(email)
    return user


def user_from_field(key, value):
    user = mist.core.model.User()
    user.get_from_field(key, value)
    return user


def user_from_uuid(uuid):
    user2uuid = mist.core.model.User2UUID()
    user2uuid.get_from_uuid(uuid)
    user = user_from_email(user2uuid.email)
    return user


def user_from_request(request, ext_auth=True, admin=False, redirect=False):
    """Given request, initiate User instance (mist.core.model.User)

    This will retrieve storage settings from request object and will create
    a User instance.

    First thing, it will search if user is logged in via session (cookies).
    In that case it will fetch the corresponding user's user object.

    If user isn't logged in via session and ext_auth is True, it will also
    search if the request contains params required for external authentication
    (standalone io to core) and try to get the corresponding user.

    If user isn't found, an UserUnauthorizedError will be raised. If user was
    obtained from external authentication and the credentials don't validate,
    an UserUnauthorizedError will be raised (in case user has a session, he
    has already authenticated).

    If admin is True, it will check if user obtained is an admin and will raise
    an AdminUnauthorizedError otherwise.

    If redirect is True and user wasn't in either session or ext_auth,
    redirect user to login. Once logged in, he will be redirected back to the
    page he was trying to visit the first time.

    If no exceptions were raised and no redirects made, it returns the user
    object.

    """

    email = None
    check_api_token = False
    mist_api_token = ""

    # check if user has cookie session
    session = request.environ['beaker.session']
    if 'email' in session:
        email = session.get('su') or session['email']
    # else check if user externally authenticating (api)
    elif ext_auth and 'Authorization' in request.headers:
        auth_header = request.headers['Authorization'].lower()
        if not auth_header:
            raise UserUnauthorizedError()
        parts = auth_header.split(" ", 1)
        mist_label = parts[0]
        if not mist_label.startswith('mist_'):
            raise UserUnauthorizedError()
        if len(parts) == 1:
            raise BadRequestError()
        api_version = mist_label[5:]
        header_content = parts[1]
        if api_version == "1":
            parts = header_content.split(":")
            if len(parts) != 2:
                raise BadRequestError()
            email, mist_api_token = parts
        else:
            raise BadRequestError("Wrong API version.")
        check_api_token = True

    # if couldn't determine user identity
    if not email:
        # Redirect to login
        if redirect and not check_api_token and request.method == 'GET':
            query = "?" + request.query_string if request.query_string else ''
            return_to = urllib.quote(request.path + query)
            url = "/login?return_to=" + return_to
            raise RedirectError(url)
        raise UserUnauthorizedError()

    # instantiate user
    try:
        user = user_from_email(email)
    except UserNotFoundError:
        raise UserUnauthorizedError(email)

    # if external authentication used, please do authenticate!
    if check_api_token:
        if not user.mist_api_token or user.mist_api_token != mist_api_token:
            raise UserUnauthorizedError(user.email)

    # check if admin
    if admin and user.role != 'Admin':
        raise AdminUnauthorizedError(user.email)

    return user


def user_from_session_id(session_id):
    """Returns beaker session given id"""
    opts = {key.split('.', 1)[1]: val
            for key, val in config.SESSION_OPTS.iteritems()
            if key.startswith('session.')}
    session = beaker.session.Session({}, session_id, **opts)
    if 'email' in session:
        email = session.get('su') or session['email']
        try:
            return user_from_email(email)
        except UserNotFoundError:
            pass
    raise UserUnauthorizedError()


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


def log_event(email, event_type, action, error=None, story_id='',
              _mongo_conn=None, **kwargs):
    """Log dict of the keyword arguments passed"""
    conn = _mongo_conn if _mongo_conn else MongoClient(config.MONGO_URI)
    coll = conn['mist'].logging

    try:
        def _default(obj):
            return {'_python_object': str(obj)}

        event = {
            'email': str(email),
            'type': str(event_type),
            'action': str(action),
            'time': time(),
            'error': error if error is not None else False,
            'extra': json.dumps(kwargs, default=_default),
        }
        for key in ('cloud_id', 'machine_id', 'script_id', 'rule_id',
                    'job_id', 'shell_id', 'session_id', 'incident_id'):
            if key in kwargs:
                event[key] = kwargs.pop(key)
        event['_id'] = str(coll.save(event.copy()))
        try:
            stories = log_story(event, _mongo_conn=conn)
        except Exception as exc:
            log.error("failed to log story: %s %s %s %s %s Error %r",
                      email, event_type, error, action, kwargs, exc)
            stories = []
    except Exception as exc:
        log.error("failed to log event: %s %s %s %s %s Error %r",
                  email, event_type, error, action, kwargs, exc)
        return
    finally:
        if not _mongo_conn:
            conn.close()

    # broadcast events to rabbitmq 'events' exchange
    keys = [str(event[key]).lower().replace('.', '^')
            for key in ('email', 'type', 'action')]
    keys.append('true' if event['error'] else 'false')
    routing_key = '.'.join(keys)
    _event = event.copy()
    _event['_stories'] = stories
    amqp_publish('events', routing_key, _event, ex_type='topic',
                 ex_declare=True)
    event.pop('extra')
    event.update(kwargs)
    return event


def log_story(event, _mongo_conn=None):
    fields = ('email', 'cloud_id', 'machine_id', 'script_id', 'rule_id',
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
    if event.get('email') and eaction in closes_inc:
        log.error('event will close incident(s): %s', event)
        incident_stories = []
        # find all open incidents matching this event
        query = {'email': event['email'], 'type': 'incident', 'finished_at': 0}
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
    conn = MongoClient(config.MONGO_URI)
    conn['mist'].stories.remove({'story_id': story_id})
    conn.close()


def get_stories(story_type='', email='', cloud_id='', machine_id='',
                script_id='', rule_id='',
                error=False, pending=None, sort='started_at', sort_order=-1,
                limit=0, **kwargs):
    query = kwargs
    if story_type:
        query['type'] = story_type
    if email:
        query['email'] = email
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

    conn = MongoClient(config.MONGO_URI)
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
    amqp_subscribe('events', callback, ex_type='topic',
                   routing_keys=routing_keys)


def subscribe_log_events(callback=None, email='*', event_type='*', action='*',
                         error='*'):
    keys = [str(var).lower().replace('.', '^')
            for var in (email, event_type, action, error)]
    routing_key = '.'.join(keys)
    subscribe_log_events_raw(callback, [routing_key])


def get_log_events(email='', event_type='', action='', error=None,
                   start=0, stop=0, limit=0, newest=True, **kwargs):
    """Get logging events"""

    connection = MongoClient(config.MONGO_URI)
    logging = connection['mist'].logging
    query = kwargs
    if email:
        query['email'] = email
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
    message = "%s\r\n\r\n%s" % ("\r\n".join(headers), body)
    mail_settings = config.MAILER_SETTINGS
    host = mail_settings.get('mail.host')
    port = mail_settings.get('mail.port', '5555')
    username = mail_settings.get('mail.username')
    password = mail_settings.get('mail.password')
    tls = mail_settings.get('mail.tls')

    # try 3 times to circumvent network issues
    for attempt in range(attempts):
        try:
            server = smtplib.SMTP(host, port)
            if tls:
                server.starttls()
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


def curr_plan_as_dict(user):
    """Returns the current user plan as a dict to be sent to javascript.

    If no plan exists, it returns an empty dict.
    If a plan is expired, the has_expired flag is set.

    """
    if not user.plans:
        return {}
    plan = user.plans[-1]
    return {
        'title': plan.title,
        'started': plan.started,
        'expiration': plan.expiration,
        'promo_code': plan.promo_code,
        'has_expired': plan.has_expired(),
        'isTrial': plan.isTrial,
        'machine_limit': plan.machine_limit,
    }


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


def get_subscription_history(user):
    """Return the subscription history of the user.

    Returns a list of the subscription events for a user. The list contains
    dict with 'title', 'action' and 'time' fields. It is used to display
    a user's subscription history in the account page.

    """
    history = []
    for plan in user.plans:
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


def get_rand_token(bits=256):
    """Generate a random number of specified length and return its hex string.

    Default is to generate 256 bits = 32 bytes, resulting in a 64 characters
    token to be generated (since a byte needs 2 hex chars).

    """
    return hex(getrandbits(bits))[2:-1]


def has_beta_access(user):
    """Returns flag defining whether the frontend will display beta features"""
    if user.role == 'Admin':
        return True
    if user.email in config.BETA_ACCESS_USERS:
        return True
    return False


def ts_to_str(timestamp):
    """Return a timestamp as a nicely formated datetime string."""
    date = datetime.datetime.fromtimestamp(timestamp)
    date_string = date.strftime("%d/%m/%Y %H:%M %Z")
    return date_string


def mac_sign(kwargs=None, expires=None, key='', mac_len=0, mac_format='hex'):
    key = key or config.SIGN_KEY
    if not key:
        log.error('no key configured for signing!!!')
        return False
    if not kwargs:
        return False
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
    return True


def mac_verify(kwargs=None, key='', mac_len=0, mac_format='hex'):
    if not kwargs:
        log.warning("mac_verify: no kwargs")
        return False
    expiration = kwargs.get('_expires', 0)
    mac = kwargs.pop('_mac', '')
    if not mac_sign(kwargs=kwargs, key=key,
                    mac_len=mac_len, mac_format=mac_format):
        log.warning("mac_verify: error generating mac")
        return False
    fresh_mac = kwargs.get('_mac', '')
    if not fresh_mac or fresh_mac != mac:
        log.warning("mac_verify: bad mac")
        return False
    if expiration and expiration < time():
        log.warning("mac_verify: expired mac")
        return False
    for kw in ('_expires', '_mac'):
        if kw in kwargs:
            del kwargs[kw]
    return True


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
