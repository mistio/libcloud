import time


import mist.core
import mist.io.hub.shell
import mist.core.cloud.models
import mist.core.user.models
import mist.core.helpers


class ShellHubWorker(mist.io.hub.shell.ShellHubWorker):
    def __init__(self, *args, **kwargs):
        super(ShellHubWorker, self).__init__(*args, **kwargs)
        self.capture = []
        self.capture_started_at = 0
        self.stopped = False


    def on_ready(self, msg=''):
        super(ShellHubWorker, self).on_ready(msg)
        mist.core.helpers.log_event(action='open', event_type='shell',
                                    shell_id=self.uuid, **self.params)

    def emit_shell_data(self, data):
        self.capture.append((time.time(), 'data', data))
        super(ShellHubWorker, self).emit_shell_data(data)

    def on_resize(self, msg):
        res = super(ShellHubWorker, self).on_resize(msg)
        if res:
            self.capture.append((time.time(), 'resize', res))

    def stop(self):
        if self.shell and not self.stopped:
            # if not self.shell then namespace initialized
            # but shell_open has happened
            if self.capture:
                # save captured data
                capture = mist.core.cloud.models.ShellCapture()
                capture.owner = mist.core.user.models.Owner(
                    id=self.params['owner_id']
                )
                capture.capture_id = self.uuid
                capture.cloud_id = self.params['cloud_id']
                capture.machine_id = self.params['machine_id']
                capture.key_id = self.params.get('key_id')
                capture.host = self.params['host']
                capture.ssh_user = self.params.get('ssh_user')
                capture.started_at = self.capture_started_at
                capture.finished_at = time.time()
                capture.columns = self.params['columns']
                capture.rows = self.params['rows']
                capture.capture = [(tstamp - self.capture[0][0], event, data)
                                   for tstamp, event, data in self.capture]
                capture.save()
            mist.core.helpers.log_event(action='close', event_type='shell',
                                        shell_id=self.uuid, **self.params)
            self.stopped = True
        super(ShellHubWorker, self).stop()


if __name__ == "__main__":
    mist.io.hub.main.main(workers={'shell': ShellHubWorker})
