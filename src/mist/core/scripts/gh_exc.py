"""Parses mist.core's exception log files and posts them as issues to Github"""


import re
import signal
import logging
import difflib
import argparse
import multiprocessing

import watchdog.events
import watchdog.observers

import github


REPO = "mistio/tmp"
LABEL = "exception"
TOKEN = ""


log = logging.getLogger(__name__)


def small_diff(msg1, msg2):
    """Produce a minified diff, only +/- lines, no context"""
    lines = difflib.unified_diff(msg1.splitlines(), msg2.splitlines(), n=0)
    diff = "\n".join(line.rstrip("\n") for line in lines)
    # minimize diff
    diff = '\n'.join(re.findall('^[+-][^+-].*', diff, re.MULTILINE))
    return diff


class ParsingError(Exception):
    """Raised by ExceptionLogEventHandler in case of invalid exception log"""


class MistExceptionNotifier(object):
    """Post exceptions as issues in github"""

    def __init__(self, token, repo, label):
        """Initialize Github issue handler

        token: OAuth2 access token for github's API.
        repo: Github repo where issues will be posted (eg: mistio/mist.core
        label: Label to assign to tickets (eg: 'Exception'

        """
        self.github = github.Github(token)
        self.user = self.github.get_user()
        try:
            log.debug("Fetching repo info.")
            self.repo = self.github.get_repo(repo)
        except github.UnknownObjectException:
            raise Exception("Repo '%s' not found." % repo)
        try:
            self.label = self.repo.get_label(label)
            log.debug("Label '%s' already exists.", self.label.name)
        except github.UnknownObjectException:
            log.info("Label '%s' doesn't exist, creating...", label)
            self.label = self.repo.create_label(label, 'FF0000')
            log.info("Created label '%s'.", self.label.name)
        self.extras = {}

    def handle_exception(self, exc, traceback, extra=None):
        """Handle an exception and post as issue to Github

        exc: A string representation of the exception.
        traceback: The complete traceback of the exception.
        extra: String with extra info the exception.

        An exception is identified by its traceback. If an issue already exists
        with this traceback, any new occurences are posted as comments that
        only contain the 'extra' information. 'extra' is diffed with the
        previous comment's extra so that only changes are posted.

        """

        title = str(exc).strip(' \n')
        traceback = "```\n%s\n```" % str(traceback).strip(' \n')
        extra = str(extra).strip(' \n').replace('<', r'\<').replace('>', r'\>')
        if not exc:
            log.error("Exc empty")
            return
        if not traceback:
            log.error("Traceback empty")
            return
        if 'HTTPNotFound' in exc:
            return
        log.info("Handling exception '%s'.", title)
        log.debug("Finding issues.")
        issues = self.repo.get_issues(labels=[self.label], state="all")
        issues = [issue for issue in issues.reversed
                  if issue.user.id == self.user.id and
                  issue.title.startswith(title) and
                  issue.body.startswith(traceback)]
        if not issues:
            log.debug("Creating new issue.")
            body = "%s\n\n%s" % (traceback, extra) if extra else traceback
            issue = self.repo.create_issue(title, body=body,
                                           labels=[self.label])
            self.extras[issue.number] = extra
            log.info("Created issue #%d '%s'", issue.number, issue.title)
        else:
            issue = issues[0]
            log.debug("Updating issue #%d '%s'", issue.number, issue.title)
            if issue.state == 'closed':
                issue.edit(state="open")
                log.info("Reopened issue #%d '%s'", issue.number, issue.title)
            body = "Exception occured again."
            if issue.number in self.extras:
                diff = small_diff(self.extras[issue.number], extra)
                self.extras[issue.number] = extra
                extra_lines = []
                for line in diff.splitlines():
                    if line.startswith("+"):
                        line = "**%s**" % line[1:].strip()
                    elif line.startswith("-"):
                        line = "~~%s~~" % line[1:].strip()
                    extra_lines.append(line)
                extra = "\n".join(extra_lines)
            else:
                self.extras[issue.number] = extra
            body = "Exception occured again."
            if extra:
                body += "\n\n%s" % extra
            issue.create_comment(body)
            log.info("Added comment to #%d '%s'", issue.number, issue.title)
        return issue


class ExceptionLogEventHandler(watchdog.events.FileSystemEventHandler):
    """Parses exception log files when created or modified"""

    def __init__(self, pipe):
        super(ExceptionLogEventHandler, self).__init__()
        self.pipe = pipe
        self.known_files = {}

    def on_created(self, event):
        self.parse_exc_log_file(event.src_path)

    def on_modified(self, event):
        self.parse_exc_log_file(event.src_path)

    def parse_exc_log_file(self, path):
        """Parses the exception log from the modified file"""
        try:
            with open(path) as fileobj:
                pos = self.known_files.get(path, 0)
                fileobj.seek(pos)
                try:
                    while self._parse_exc_log_file(fileobj):
                        log.info("Parsed exception from file '%s'.", path)
                        self.known_files[path] = fileobj.tell()
                except ParsingError as exc:
                    log.error("Parsing error in file '%s' pos %d: %r",
                              path, pos, exc)
        except Exception as exc:
            # catch all exceptions so that the observer thread doesn't die
            log.error("Exception while parsing file: %r", exc)

    def _parse_exc_log_file(self, fileobj):
        """Reads one exception item from the provided file object

        Raises ParsingError if item has invalid format.
        Returns True upon succesfull parsing, False in EOF.

        """
        # read exception line
        while True:
            exc_line = fileobj.readline()
            if not exc_line:
                log.debug("No more lines")
                return
            if exc_line.strip(" \n"):
                break
        if not exc_line.startswith("Exception: "):
            raise ParsingError("Bad exc line: '%s'." % exc_line.rstrip("\n"))
        # read extra (request params etc)
        err = True
        extra = ""
        while True:
            line = fileobj.readline()
            if not line:
                raise ParsingError("No more lines while reading extra.")
            if line.startswith("-" * 10):
                err = False
                break
            extra += line
        if err:
            raise ParsingError("Separator not found while reading extra.")
        # read traceback
        err = True
        traceback = ""
        while True:
            line = fileobj.readline()
            if not line:
                raise ParsingError("No more lines while reading traceback.")
            if line.startswith("=" * 10):
                err = False
                break
            traceback += line
        if err:
            raise ParsingError("Separator not found while reading traceback.")
        # send to be processed
        self.pipe.send((exc_line, traceback, extra))
        return True


def main():
    """Start the file observer and github issue notifier"""

    token = TOKEN
    try:
        from mist.core.config import GITHUB_BOT_TOKEN
        if GITHUB_BOT_TOKEN:
            log.info("Found API token in mist.core.config.")
            token = GITHUB_BOT_TOKEN
    except ImportError:
        pass

    argparser = argparse.ArgumentParser()
    argparser.add_argument(
        "-r",
        "--repo",
        default=REPO,
        help="Repo where issues will be posted.",
    )
    argparser.add_argument(
        "-d",
        "--directory",
        default="/home/mist/mist.core/var/log/exceptions",
        help="Directory of exception log files.",
    )
    argparser.add_argument(
        "-l",
        "--label",
        default=LABEL,
        help="Label assigned to exception issues.",
    )
    argparser.add_argument(
        "-t",
        "--token",
        default=token,
        help="OAuth2 token for access to github's API.",
    )
    argparser.add_argument(
        "-v",
        "--verbose",
        help="Turn on debug logging.",
        action="store_true",
    )
    args = argparser.parse_args()

    if not args.token:
        #args.token = raw_input("Expecting token from stdin.")
        raise Exception("No API token configured, exiting!")

    logfmt = "%(asctime)s [%(levelname)s] %(module)s - %(message)s"
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter(logfmt))
    logging.root.addHandler(handler)
    log.setLevel(logging.DEBUG if args.verbose else logging.INFO)

    send, recv = multiprocessing.Pipe()

    file_event_handler = ExceptionLogEventHandler(send)
    observer = watchdog.observers.Observer()
    observer.schedule(file_event_handler, args.directory)
    observer.start()

    mist_exception_notifier = MistExceptionNotifier(
        args.token, args.repo, args.label
    )

    def sigterm_handler(signum, frame):
        """Handles a SIGTERM and sends None to pipe to stop main loop"""
        log.info("Received SIGTERM")
        send.send(None)

    signal.signal(signal.SIGTERM, sigterm_handler)

    while True:
        try:
            data = recv.recv()
        except IOError:
            continue
        if data is None:
            log.debug("Received None in pipe, exiting.")
            break
        mist_exception_notifier.handle_exception(*data)

    observer.stop()
    observer.join()


if __name__ == "__main__":
    main()
