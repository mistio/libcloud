import re
import os
import sys
import json
import shutil
import argparse
import subprocess

from time import sleep, time
from shlex import split
from threading import Thread, Lock


def get_result_dict():
    return {
        'return_value': 0,
        'features': {
            'passed': 0,
            'failed': 0,
            'skipped': 0
        },
        'scenarios': {
            'passed': 0,
            'failed': 0,
            'skipped': 0
        },
        'steps': {
            'passed': 0,
            'failed': 0,
            'skipped': 0,
            'undefined': 0
        }
    }


def handle_proc_output(proc, syncing_stuff, fps=list(), close_stream=True,
                       tail_output=False, identifier=None):
    process_result = get_result_dict()
    while True:
        output = proc.stdout.readline()
        if output:
            match = re.search("(?P<passed>\d+) features? passed, "
                              "(?P<failed>\d+) failed, "
                              "(?P<skipped>\d+) skipped", output)
            if match:
                process_result['features']['passed'] += int(match.group('passed'))
                process_result['features']['failed'] += int(match.group('failed'))
                process_result['features']['skipped'] += int(match.group('skipped'))
            match = re.search("(?P<passed>\d+) scenarios? passed, "
                              "(?P<failed>\d+) failed, "
                              "(?P<skipped>\d+) skipped", output)
            if match:
                process_result['scenarios']['passed'] += int(match.group('passed'))
                process_result['scenarios']['failed'] += int(match.group('failed'))
                process_result['scenarios']['skipped'] += int(match.group('skipped'))
            match = re.search("(?P<passed>\d+) steps? passed, "
                              "(?P<failed>\d+) failed, "
                              "(?P<skipped>\d+) skipped, "
                              "(?P<undefined>\d+) undefined", output)
            if match:
                process_result['steps']['passed'] += int(match.group('passed'))
                process_result['steps']['failed'] += int(match.group('failed'))
                process_result['steps']['skipped'] += int(match.group('skipped'))
                process_result['steps']['undefined'] += int(match.group('undefined'))
            if tail_output:
                syncing_stuff['lock'].acquire()
                if syncing_stuff['last_thread_print'] != identifier:
                    syncing_stuff['last_thread_print'] = identifier
                    sys.stdout.write('\n\nOutput from %s container:\n' % identifier)
                    # Strip the Cursor Up characters to fix file printing
                    sys.stdout.write(re.sub("\\x1b\[\d*A", "", output))
                else:
                    # sys.stdout.write(re.sub("\\x1b\[\d*A", "\x1b[1A", output))
                    sys.stdout.write(output)
                sys.stdout.flush()
                syncing_stuff['lock'].release()
            for fp in fps:
                fp.write(output)
                fp.flush()
        process_result['return_value'] = proc.poll()
        if process_result['return_value'] is not None:
            syncing_stuff['lock'].acquire()
            process_result['return_value'] = proc.poll()
            print("Return code of container %s is %s" % (identifier, process_result['return_value']))
            syncing_stuff['lock'].release()
            break
    proc.stdout.close()
    if close_stream:
        for fp in fps:
            fp.close()
    syncing_stuff['lock'].acquire()
    syncing_stuff['results'].append(process_result)
    syncing_stuff['active_threads'] -= 1
    syncing_stuff['lock'].release()


def prepare_docker_command(docker_image_name, mist_dir,
                           network_type='bridge', tags=None, email=None,
                           user_password1=None, user_password2=None,
                           name=None, mist_url=None, js_console_log=None,
                           webdriver_log=None, test_output_log=None,
                           screenshot_path=None, browser_flavor=None,
                           test_type='pr', xvfb=1, local=False):
    command = 'docker run -v=%s:/mnt/mist.core ' \
              '--net="%s" ' % (mist_dir, network_type)

    if tags:
        command += '-e TAGS=\"--tags=%s\" ' % tags

    sed_dir = mist_dir.replace('/', '\/').replace('.', '\.').replace(' ', '\ ')
    command += "-e SED_REGEX=\"%s\" " % sed_dir
    prepare_environment = ''

    if local is not None:
        prepare_environment += '--local %s ' % local

    if email:
        prepare_environment += '--email %s ' % email

    if name:
        prepare_environment += '--name %s ' % name

    if user_password1:
        prepare_environment += '--user-password1 %s ' % user_password1

    if user_password2:
        prepare_environment += '--user-password2 %s ' % user_password2

    if mist_url:
        prepare_environment += '--mist-url %s ' % mist_url

    if js_console_log:
        prepare_environment += '--js-console-log %s ' % os.path.join('/mnt/mist.core', js_console_log)

    if webdriver_log:
        prepare_environment += '--webdriver-log %s ' % os.path.join('/mnt/mist.core', webdriver_log)

    if screenshot_path:
        prepare_environment += '--screenshot-path %s ' % os.path.join('/mnt/mist.core', screenshot_path)

    if browser_flavor:
        prepare_environment += '--browser-flavor %s ' % browser_flavor

    if xvfb:
        prepare_environment += '--xvfb-display %s ' % xvfb
        command += '-e XVFB_NUM=%s ' % xvfb

    if test_output_log:
        command += '-e OUTFILE=\"-o %s\" ' % os.path.join('/mnt/mist.core', test_output_log)

    command += '-e TEST_TYPE=\"%s\" ' % test_type

    if prepare_environment:
        command += '-e PREP_ENV="%s" ' % prepare_environment

    command += '-t %s' % docker_image_name

    return command


def execute_command(command, syncing_stuff, fps=list(), tail_output=False,
                    identifier=None):
    syncing_stuff['lock'].acquire()
    syncing_stuff['last_thread_print'] = identifier
    print "\nExecuting :\n%s" % command
    syncing_stuff['lock'].release()

    proc = subprocess.Popen(split(command),
                            stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT,
                            bufsize=0)

    syncing_stuff['lock'].acquire()
    syncing_stuff['processes'].append(proc)
    syncing_stuff['lock'].release()

    if len(fps) != 0 or tail_output:
        syncing_stuff['lock'].acquire()
        syncing_stuff['active_threads'] += 1
        syncing_stuff['lock'].release()
        thr = Thread(target=handle_proc_output,
                     args=[proc, syncing_stuff],
                     kwargs={'fps': fps, 'tail_output': tail_output,
                             'identifier': identifier})
        thr.daemon = True
        thr.start()
        syncing_stuff['lock'].acquire()
        syncing_stuff['threads'].append(thr)
        syncing_stuff['lock'].release()


def check_user_file(path_to_json, min_num_of_users):
    fp = open(path_to_json, 'r')
    user_json = json.load(fp)
    users = 0
    for user in user_json:
        if not user.get('password'):
            fp.close()
            raise ValueError('User %s has no password' % user)
        users += 1
    if users < min_num_of_users:
        raise ValueError('Too few users to run %s tests' % min_num_of_users)
    return user_json


def poll_until_timeout(command, proc, timeout=10):
    return_code = proc.poll()
    timeout = time() + 10
    while return_code is None and time() < timeout:
        sleep(1)
        return_code = proc.poll()
    if return_code is None:
        print("Waited for too long(%s) for command %s to finish\n. "
              "Exiting\n" % (command, timeout))
        sys.exit(1)
    return return_code


def fix_dir(d):
    return d.replace('.', '\.').replace(' ', '\ ')


def subprocess_pipeline(commands, print_pipeline_steps=False):
    output = None
    prev_input = None

    for command in commands:
        kwargs = {
            'stdout': subprocess.PIPE,
            'stderr': subprocess.STDOUT
        }
        if prev_input:
            kwargs.update({'stdin': subprocess.PIPE})
        proc = subprocess.Popen(split(command), **kwargs)
        if prev_input:
            output, _ = proc.communicate(prev_input)
            return_code = proc.poll()
        else:
            output = proc.stdout.read()
            return_code = poll_until_timeout(command, proc)
        if return_code != 0:
            if prev_input:
                print('return code of %s was %s and '
                      'output:\n %s\nfor input:\n %s' % (command,
                                                         return_code,
                                                         output,
                                                         prev_input))
            else:
                print('return code of %s was %s '
                      'and output:\n %s' % (command,
                                            return_code,
                                            output))
            sys.exit(return_code)
        if print_pipeline_steps:
            print("For command %s input is:\n%s\noutput is:\n %s" % (command,
                                                                     prev_input,
                                                                     output))
        prev_input = output

    return output

if __name__ == '__main__':

    parser = argparse.ArgumentParser(description="Start multiple containerized"
                                                 " behave tests")

    parser.add_argument('--mist-url', default=None, required=False,
                        help="The url to the mist instance to be tested")
    parser.add_argument('--log-dir', default='var/log',
                        help="Path to the directory where the logs will be "
                             "stored")
    parser.add_argument('--tags', required=False, default=None,
                        help="Scenario and feature tags that will be executed. "
                             "If it is empty then all the tests in the "
                             "directory will be executed")
    parser.add_argument('--run-tags-in-parallel', required=False,
                        default=True, action='store_true',
                        help="Run each tag in it's own container")
    parser.add_argument('--run-users-in-parallel', required=False,
                        default=False,
                        help="For each user create a container and run all the"
                             " tags")
    parser.add_argument('--docker-img', default='docker-behave', required=False,
                        help="Tag of the docker image to be executed")
    parser.add_argument('--mount-dir', default=os.getcwd(), required=False,
                        help="The directory with the mist.core code that will "
                             "be mounted to the docker container. If not "
                             "provided it defaults to the current working "
                             "directory")
    parser.add_argument('--force-bld-img',
                        action='store_true', default=False, required=False,
                        help="If set, the program will try to build the docker "
                             "image even if it already exists")
    parser.add_argument('--dkr-img-path', dest='docker_image_path',
                        default='src/mist/core/tests/gui/',
                        help="Path to the Dockerfile")
    parser.add_argument('--user-json-path', required=False,
                        help="Path to a json file with users that will be used "
                             "to extract emails and credentials")
    parser.add_argument('--users', required=False, nargs='+',
                        help="Coma separated list of emails to be used as test"
                             " user emails. If you pass this argument then you"
                             " don't need to pass explicitly the number of "
                             "users")
    parser.add_argument('--user', required=False,
                        help="User that will be used for running tags in "
                             "parallel. Only one user can be supplied and "
                             "should be given in the form email:password1:"
                             "password2:name. Any of the fields"
                             "can be missing except the email")
    parser.add_argument('--tail-output', required=False, default=False,
                        action='store_true')
    parser.add_argument('--executors', required=False, default=-1,
                        help="Max number of containers that will be running"
                             " in parallel")
    parser.add_argument('--clean-dir', required=False, default=[],
                        help="Clean some directory because containers can't "
                             "do that", nargs='*')

    params = parser.parse_known_args(sys.argv[1:])[0]

    for folder in params.clean_dir:
        shutil.rmtree(folder, ignore_errors=True)

    dkr_images = subprocess_pipeline(['docker images',
                                      'grep "%s"' % params.docker_img,
                                      "awk '{print $1}'"]).strip()
    if not dkr_images.strip() or params.force_bld_img:
        dkr_com = "docker build -t %s %s" % (params.docker_img,
                                                 params.docker_image_path)
        print "Building Docker image with command:\n %s" % dkr_com

        build_process = subprocess.Popen(split(dkr_com),
                                         stdout=sys.stdout,
                                         stderr=subprocess.STDOUT)
        poll_until_timeout(dkr_com, build_process, 200)

        dkr_images = subprocess_pipeline(['docker images',
                                          'grep "%s"' % params.docker_img,
                                          "awk '{print $1}'"]).strip()

        if not dkr_images.strip():
            print "Failed to build Docker image. Exiting"
            sys.exit(-1)

    print "\nDocker image %s is ready!" % params.docker_img

    syncing_stuff = {
        'results': list(),
        'processes': list(),
        'threads': list(),
        'last_thread_print': '',
        'lock': Lock(),
        'active_threads': 0
    }

    if params.run_tags_in_parallel:
        if params.users or params.run_users_in_parallel:
            print "You cannot run tags in parallel for more than one users!"
            sys.exit(1)
        if params.user:
            email, password1, password2, name = params.user.split(':')
        else:
            email, password1, password2, name = [''] * 4
        tags = params.tags.split(',')
        xvfb = 1
        identifiers = tags

    if params.run_users_in_parallel:
        users = {}
        if params.users:
            for user in params.users:
                email, password1, password2, first_name, last_name = user.split(':')
                users[email]['password1'] = password1
                users[email]['password2'] = password2
                users[email]['first_name'] = first_name
                users[email]['last_name'] = last_name
        if params.user_json_path:
            users = check_user_file(params.user_json_path, params.test_users)
        identifiers = users.keys()
        xvfb = None

    if params.executors:
        executors = int(params.executors)
    else:
        executors = -1

    for identifier in identifiers:
        if params.run_users_in_parallel:
            email = users[identifier]['email']
            password1 = users[identifier]['password1']
            password2 = users[identifier]['password2']
            name = users[identifier]['name']

        test_output_log = os.path.join(params.log_dir,
                                       'docker_test_%s.log' % identifier)
        kwargs = {
            'network_type': 'host' if params.run_tags_in_parallel else 'bridge',
            'tags': identifier if params.run_tags_in_parallel else params.tags,
            'email': email,
            'user_password1': password1,
            'user_password2': password2,
            'name': name,
            'mist_url': params.mist_url,
            'js_console_log': os.path.join(params.log_dir,
                                           'js.console.%s.log' % identifier),
            'webdriver_log': os.path.join(params.log_dir,
                                          'webdriver.%s.log' % identifier),
            'screenshot_path': os.path.join(params.log_dir,
                                            'test.%s.png' % identifier),
            'browser_flavor': '',
            'xvfb': xvfb,
            'test_type': 'pr' if params.run_tags_in_parallel else 'stress'
        }
        command = prepare_docker_command(params.docker_img,
                                         params.mount_dir,
                                         **kwargs)
        fps = list()
        fps.append(open(test_output_log, 'a'))
        if params.run_tags_in_parallel:
            xvfb += 1
        execute_command(command,
                        syncing_stuff,
                        fps,
                        tail_output=params.tail_output,
                        identifier=identifier)
        if executors > 0:
            while True:
                syncing_stuff['lock'].acquire()
                check = syncing_stuff['active_threads'] >= executors
                syncing_stuff['lock'].release()
                if check:
                    sleep(1)
                else:
                    break

    print "Waiting for processes to exit"
    for p in syncing_stuff['processes']:
        p.wait()

    print "Waiting for threads to join"
    for t in syncing_stuff['threads']:
        t.join()

    final_results = get_result_dict()
    categories = ['passed', 'skipped', 'failed']
    for thingie1 in ['features', 'scenarios', 'steps']:
        if thingie1 == 'steps':
            categories.append('undefined')
        for thingie2 in categories:
            final_results[thingie1][thingie2] = reduce(lambda x, y: x + y.get(thingie1, {}).get(thingie2, 0),
                                                       syncing_stuff['results'], 0)
    final_results['return_value'] = reduce(lambda x, y: x + y.get('return_value', 0),
                                           syncing_stuff['results'], 0)

    print """Final results are:
    {0} features passed, {1} failed, {2} skipped
    {3} scenarios passed, {4} failed, {5} skipped
    {6} steps passed, {7} failed, {8} skipped, {9} undefined
    {10} containers failed
    """.format(final_results['features']['passed'],
               final_results['features']['failed'],
               final_results['features']['skipped'],
               final_results['scenarios']['passed'],
               final_results['scenarios']['failed'],
               final_results['scenarios']['skipped'],
               final_results['steps']['passed'],
               final_results['steps']['failed'],
               final_results['steps']['skipped'],
               final_results['steps']['undefined'],
               len(filter(lambda x: x['return_value'] != 0 and
                                    x['features']['passed'] == 0 and
                                    x['features']['failed'] == 0 and
                                    x['features']['skipped'] == 0,
                          syncing_stuff['results'])))

    print "Exit codes of the containers are: %s" % str(map(lambda x: x['return_value'], syncing_stuff['results']))

    if final_results['return_value'] != 0:
        sys.exit(final_results['return_value'])

    sys.exit(final_results['features']['failed'] +
             final_results['scenarios']['failed'] +
             final_results['steps']['failed'] +
             final_results['steps']['undefined'])
