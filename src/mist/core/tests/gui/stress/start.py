#!/home/paul/mist/mist.core/bin/python

import os
import sys
import json
import argparse
import subprocess

from time import sleep, time
from shlex import split
from threading import Thread

processes = list()
threads = list()


def print_output_to_log(proc, fp, close_stream=True):
    fp.write("\n\n<<<+++++++++++++++++++++++++++++++++"
             "+++++++++++++++++++++++++++++++++>>>\n\n")
    while True:
        output = proc.stdout.readline()
        if output == '' and proc.poll() is not None:
            break
        if output:
            if len(output) > 4 and ord(output[0]) == 27 \
                    and ord(output[1]) == 91 and ord(output[2]) == 50 \
                    and ord(output[3]) == 65:
                fp.write(output[4:])
            else:
                fp.write(output)
            fp.flush()
    proc.stdout.close()
    if close_stream:
        fp.close()


def start_docker_container(docker_image_name, user_email, user_pass1,
                           mist_url, tags, mount_dir, outfile=None):

    dkr_com = 'docker run -v=%s:/mnt/mist.core ' \
              '--net="bridge" ' \
              '-e="USER_EMAIL=%s" ' \
              '-e="USER_PASS_1=%s" ' \
              '-e="MIST_URL=%s" ' \
              '-e="MODE=--multi-run" ' \
              '-e="LOCAL=--no-local" ' \
              '-e="TAGS=%s" ' % (mount_dir, user_email, user_pass1,
                                 mist_url, tags)
    if outfile:
        dkr_com += '-e="OUTFILE=--outfile=%s" ' % outfile

    dkr_com += '-it %s' % docker_image_name

    print "\nExecuting :\n%s" % dkr_com

    p = subprocess.Popen(split(dkr_com),
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

    if outfile:
        fp = open(outfile, 'a')
    else:
        fp = sys.stdout

    thr = Thread(target=print_output_to_log, args=(p, fp, user_email))
    thr.daemon = True
    thr.start()
    processes.append(p)
    threads.append(thr)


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
        if time() + 1 > timeout and return_code is None:
            print("Waited for too long(%s) for command %s to finish. "
                  "Exiting\n" % (command, timeout))
            sys.exit(1)
    return return_code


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

    parser.add_argument('--user-pass1',
                        help="The user password")
    parser.add_argument('--mist-url',
                        default="http://localhost:8000",
                        help="The url to the mist instance to be tested")
    parser.add_argument('--log-dir', default='var/log',
                        help="Path to the directory where the "
                             "logs will be stored")
    parser.add_argument('--tags',
                        help="Scenario and feature tags that will be executed. "
                             "If it is empty then all the tests in the "
                             "directory will be executed")
    parser.add_argument('--timeout', default=0,
                        help="Time between executions of tests for users")
    parser.add_argument('--docker-img',
                        default='docker-behave',
                        help="Tag of the docker image to be executed")
    parser.add_argument('--test-users', default=1,
                        type=int, help="Number of test users. Defaults to 1.")
    parser.add_argument('--mount-dir', dest='mount_dir', default=os.getcwd(),
                        help="The directory with the mist.core code that will "
                             "be mounted to the docker container. If not "
                             "provided it defaults to the current working "
                             "directory")
    parser.add_argument('--force-bld-img',
                        action='store_true', default=False, required=False,
                        help="If set, the program will try to build the docker "
                             "image even if it already exists")
    parser.add_argument('--dkr-img-path', dest='docker_image_path',
                        default='src/mist/core/tests/gui/stress/',
                        help="Path to the Dockerfile")
    parser.add_argument('--user-json-path', required=False,
                        help="Path to a json file with users that will be used "
                             "to extract emails and credentials")
    parser.add_argument('--emails', required=False,
                        help="Coma separated list of emails to be used as test"
                             " user emails. If you pass this argument then you"
                             " don't need to pass explicitly the number of "
                             "users")

    params = parser.parse_known_args(sys.argv[1:])[0]

    if not params.user_pass1:
        raise ValueError('No password given')

    if int(params.timeout) < 0:
        raise ValueError('Timeout must be an integer with value greater or'
                         ' equal to zero')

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
        poll_until_timeout(dkr_com, build_process)

        dkr_images = subprocess_pipeline(['docker images',
                                          'grep "%s"' % params.docker_img,
                                          "awk '{print $1}'"]).strip()

        if not dkr_images.strip():
            print "Failed to build Docker image. Exiting"
            sys.exit(-1)

    print "\nDocker image %s is ready!" % params.docker_img

    if params.user_json_path:
        user_json = check_user_file(params.user_json_path, params.test_users)

    for i in range(params.test_users):
        user_email = 'pavlos-test-%d@mist.io' % i
        start_docker_container(params.docker_img,
                               user_email,
                               params.user_pass1,
                               params.mist_url,
                               params.tags,
                               params.mount_dir,
                               outfile=os.path.join(params.log_dir, 'docker_test_%s.log' % user_email))
        if params.timeout:
            sleep(int(params.timeout))

    print "Waiting for test processes to finish"
    for process in processes:
        process.wait()

    print "Waiting for threads to join"
    for t in threads:
        t.join()

    sys.exit(0)
