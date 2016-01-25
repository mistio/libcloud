import os
import sys
import subprocess


DEFAULT_IP = '192.168.64.2'

OKGREEN = '\033[92mOK\033[0m'
WARNING = '\033[91mFailed\033[0m'
ATTENTION = '\033[93m'
END = '\033[0m'

HEADER = """
        .__          __     .__
  _____ |__| _______/  |_   |__| ____
 /     \|  |/  ___/\   __\  |  |/  _ \\
|  Y Y  \  |\___ \  |  |    |  (  <_> )
|__|_|  /__/____  > |__| /\ |__|\____/
      \/        \/       \/
 __        ___.                               __
|  | ____ _\_ |__   ___________  ____   _____/  |_  ____   ______
|  |/ /  |  \ __ \_/ __ \_  __ \/    \_/ __ \   __\/ __ \ /  ___/
|    <|  |  / \_\ \  ___/|  | \/   |  \  ___/|  | \  ___/ \___ \\
|__|_ \____/|___  /\___  >__|  |___|  /\___  >__|  \___  >____  >
     \/         \/     \/           \/     \/          \/     \/
"""

FOOTER = """
 __     ________          _    _  __                   __
 \ \   / /  ____|   /\   | |  | | \ \                 / /
  \ \_/ /| |__     /  \  | |__| |  \ \   _ __ ___    / /
   \   / |  __|   / /\ \ |  __  |   \ \ | '_ ` _ \  / /
    | |  | |____ / ____ \| |  | |    \ \| | | | | |/ /
    |_|  |______/_/    \_\_|  |_|     \_\_| |_| |_/_/

"""
OS_SYSTEM = 'linux' if 'linux' in sys.platform else sys.platform
K8S_VERSION = 'v1.1.2'

HOME = os.path.expanduser("~")


def get_ipaddr(env):
    if 'corectl' in env:
        query = os.popen("sudo corectl query mist-01 -a").read()
        try:
            ret = query.split('\n')[1].split(' ')[4]
        except:
            ret = False
    else:
        ret = DEFAULT_IP
    return ret


def yes_no_input(question):
    while True:
        sys.stdout.write(question + ' [y/n]:')
        choice = raw_input().lower()
        if choice.lower() not in ['y', 'yes', 'n', 'no']:
            sys.stdout.write("Please respond with 'yes' or 'no' "
                             "(or 'y' or 'n').\n")
        else:
            if choice in ['y', 'yes']:
                return True
            else:
                return False


def build_js(interactive=False, force=False):
    """
    Check Nodejs, bower, grunt and build js files
    """
    npm_exists = os.popen("which npm").read()
    if npm_exists:
        print "==> npm found", OKGREEN
    else:
        print "==> You have to install nodejs and npm", WARNING
        sys.exit(666)

    if force:
        print "==> Installing npm packages"
        subprocess.call("npm install .", shell=True)

        print "==> Bower installing"
        subprocess.call("./node_modules/bower/bin/bower install --config.interactive=false", shell=True)

        print "==> Grunt build"
        subprocess.call("./node_modules/grunt-cli/bin/grunt --force && ln -fs `pwd`/dist `pwd`/src/mist.io/src/mist/io/static/dist", shell=True)

        return

    dist_exists = os.path.isdir('dist')

    if interactive:
        if yes_no_input("==> Build js packages (%sif it is your first it is recommended%s)" % (ATTENTION, END)):
            print "==> Installing npm packages"
            subprocess.call("npm install .", shell=True)

            print "==> Bower installing"
            subprocess.call("./node_modules/bower/bin/bower install --config.interactive=false", shell=True)

            print "==> Grunt build"
            subprocess.call("./node_modules/grunt-cli/bin/grunt --force && ln -fs `pwd`/dist `pwd`/src/mist.io/src/mist/io/static/dist", shell=True)
    else:
        if not dist_exists:
            print "==> Installing npm packages"
            subprocess.call("npm install .", shell=True)

            print "==> Bower installing"
            subprocess.call("./node_modules/bower/bin/bower install --config.interactive=false", shell=True)

            print "==> Grunt build"
            subprocess.call("./node_modules/grunt-cli/bin/grunt --force && ln -fs `pwd`/dist `pwd`/src/mist.io/src/mist/io/static/dist", shell=True)
        else:
            print "==> Js build found", OKGREEN


def handle_settings(interactive=False):
    if os.path.exists('settings.py'):
        if interactive:
            override = yes_no_input("==> Override existing settings.py with kubernetes settings")
            if override:
                subprocess.call("cp settings.kubernetes settings.py", shell=True)
        else:
            with open('settings.py') as f:
                settings = f.read()
                if 'KUBERNETES_SETTINGS' not in settings:
                    subprocess.call("cp settings.kubernetes settings.py", shell=True)
                    print "==> Settings.py successfully updated", OKGREEN
                elif 'COLLECTD_PORT' not in settings:
                    subprocess.call("cp settings.kubernetes settings.py", shell=True)
                    print "==> Settings.py successfully updated", OKGREEN
                else:
                    print "==> Settings.py checked and ok", OKGREEN
    else:
        subprocess.call("cp settings.kubernetes settings.py", shell=True)
        print "==> Settings.py successfully updated", OKGREEN


def dbinit(uwsgi_id):
    subprocess.call('./kubectl exec -it %s dbinit' % uwsgi_id, shell=True)


def open_ui(env):
    url = "http://%s:8080/api/v1/proxy/namespaces/kube-system/services/kube-ui" % get_ipaddr(env)
    if sys.platform == 'darwin':
        subprocess.call("open %s" % url, shell=True)
    else:
        subprocess.call("xdg-open %s" % url, shell=True)


def ssh(env):
    if 'corectl' in env:
        subprocess.call("corectl ssh mist-01", shell=True)
    else:
        subprocess.call("ssh -i ~/.vagrant.d/insecure_private_key core@%s" % get_ipaddr(env), shell=True)


def which(program):
    def is_exe(fpath):
        return os.path.isfile(fpath) and os.access(fpath, os.X_OK)

    fpath, fname = os.path.split(program)
    if fpath:
        if is_exe(program):
            return program
    else:
        for path in os.environ["PATH"].split(os.pathsep):
            path = path.strip('"')
            exe_file = os.path.join(path, program)
            if is_exe(exe_file):
                return exe_file

    return None
