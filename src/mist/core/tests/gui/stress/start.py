#!/home/paul/mist/mist.core/bin/python

import sys
import argparse
import subprocess

from time import sleep
from threading import Thread

processes = list()
threads = list()


def print_output_to_log(proc, fp):
    fp.write("\n\n<<<+++++++++++++++++++++++++++++++++"
             "+++++++++++++++++++++++++++++++++>>>\n\n")
    while True:
        output = proc.stdout.readline()
        if output == '' and proc.poll() is not None:
            break
        if output:
            # print output
            if len(output) > 4 and ord(output[0]) == 27 \
                    and ord(output[1]) == 91 and ord(output[2]) == 50 \
                    and ord(output[3]) == 65:
                fp.write(output[4:])
            else:
                fp.write(output)
            fp.flush()
    proc.stdout.close()
    fp.close()


def start_docker_container(docker_image_name, user_email, user_pass1,
                           mist_url, log_dir, tags):

    dkr_com = 'docker run -v=/home/paul/mist/mist.core:/mnt/mist.core ' \
              '--net="bridge" ' \
              '-e="USER_EMAIL=%s" ' \
              '-e="USER_PASS_1=%s" ' \
              '-e="MIST_URL=%s" ' \
              '-e="MODE=--multi-run" -e="LOCAL=--no-local" ' \
              '-e="TAGS=%s"' \
              ' -it %s' % (user_email, user_pass1,
                           mist_url, tags,
                           docker_image_name)

    print "\nExecuting :\n%s" % dkr_com

    p = subprocess.Popen(dkr_com, shell=True, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, bufsize=1)

    fp = open('%s/docker_test_%s.log' % (log_dir, user_email), 'a')

    t = Thread(target=print_output_to_log, args=(p, fp))
    t.daemon = True
    t.start()
    processes.append(p)
    threads.append(t)

if __name__ == '__main__':

    parser = argparse.ArgumentParser(description="Start multiple docker "
                                                 "container tests")

    parser.add_argument('--user-pass1', dest='user_pass1')
    parser.add_argument('--mist-url', dest='mist_url')
    parser.add_argument('--log-dir', dest='log_dir')
    parser.add_argument('--tags', dest='tags')
    parser.add_argument('--timeout')
    parser.add_argument('--docker-img', dest='docker_img')
    parser.add_argument('--test-users', dest='test_users')

    args = parser.parse_known_args(sys.argv[1:])[0]

    for i in range(int(args.test_users)):
        start_docker_container(args.docker_img,
                               'pavlos-test-%d@mist.io' % i, args.user_pass1,
                               args.mist_url, args.log_dir, args.tags)
        if args.timeout:
            sleep(int(args.timeout))

    print "Waiting for test processes to finish"
    for process in processes:
        process.wait()

    print "Waiting for threads to join"
    for t in threads:
        t.join()

    sys.exit(0)
