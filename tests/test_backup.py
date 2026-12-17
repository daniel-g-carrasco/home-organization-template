"""Fake tools only. Never invoke restic, systemd or a real block device."""
import importlib.machinery
import importlib.util
import json
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/backup-disk'
loader = importlib.machinery.SourceFileLoader('backup', str(SCRIPT))
module = importlib.util.module_from_spec(importlib.util.spec_from_loader('backup', loader))
loader.exec_module(module)


class Backup(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = self.home = Path(tmp.name)
        self.dev = home / 'fake'
        self.dev.touch()
        self.state = home / '.local/state/backup-disk'
        self.state.mkdir(parents=True)
        self.conf = home / '.config/backup-disk'
        self.conf.mkdir(parents=True)
        for name in ('luks.key', 'restic-password', 'exclude.txt'):
            (self.conf / name).touch()
        (home / 'restic/config').parent.mkdir()
        (home / 'restic/config').touch()
        self.bin = home / 'bin'
        self.bin.mkdir()
        self.env = {'HOME': str(home), 'PATH': str(self.bin), 'PYTHONDONTWRITEBYTECODE': '1'}
        for tool in ('restic', 'findmnt', 'lsblk', 'udisksctl', 'notify-send', 'systemctl', 'xdg-open',
                     'systemd-inhibit', 'systemd-escape'):
            exe = self.bin / tool
            exe.write_text('''#!/bin/bash
name=${0##*/}
echo "$name $1 ${3:-}" >> "$HOME/actions"
case "$name" in
systemd-inhibit) if [ "$FAIL" = inhibit ]; then exit 1; fi; echo ready; /usr/bin/cat >/dev/null;;
lsblk) echo "/fake/clear crypt";;
findmnt) echo '{"filesystems":[{"target":"'"$HOME"'"}]}';;
udisksctl) if [ "$1" = "$FAIL" ]; then exit 6; fi;;
restic)
 if [ "$3" = backup ]; then
   echo '{"message_type":"status","files_done":11,"total_files":22,"percent_done":0.5,"bytes_done":512,"total_bytes":1024,"seconds_remaining":9}'
   if [ "$WAIT" ]; then
     trap 'echo interrupted >> "$HOME/actions"; exit 130' INT
     echo waiting >> "$HOME/actions"
     while :; do /usr/bin/sleep .1; done
   fi
   echo '{"message_type":"summary","total_files_processed":22,"total_bytes_processed":1024,"data_added":1000}'
   exit "${RC:-0}"
 fi
 if [ "$3" = "$FAIL" ]; then exit 6; fi;;
esac
exit 0
''')
            exe.chmod(0o700)

    def launch(self, arg=None, **extra):
        # Replace instance discovery only. No fallback to the host's PATH.
        code = '''import runpy,os,sys,pathlib
m=runpy.run_path(sys.argv[1])
m['main'].__globals__['instance']=lambda: ('fake.service',pathlib.Path.home()/'fake')
sys.exit(m['main'](sys.argv[2]))'''
        return subprocess.Popen([sys.executable, '-IBc', code, str(SCRIPT), str(arg or self.dev)],
                                env=self.env | extra, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def run_job(self, arg=None, expected=0, **extra):
        with self.launch(arg, **extra) as p:
            out, err = p.communicate(timeout=10)
        self.assertEqual(p.returncode, expected, err)
        return out

    def status(self):
        return json.loads((self.state / 'state.json').read_text())

    def actions(self):
        return (self.home / 'actions').read_text()

    def test_success_and_monthly(self):
        self.run_job()
        s = self.status()
        self.assertEqual((s['result'], s['percent'], s['bytes_done'], s['files_done']), ('ok', 100, 1024, 22))
        self.assertTrue((self.state / 'last.log').is_file())
        self.assertIn('prune', self.actions())
        self.run_job()
        self.assertEqual(self.actions().count('prune'), 1)
        self.assertEqual(self.actions().count('power-off'), 2)
        self.assertFalse(json.loads(self.run_job('--status'))['overdue'])

    def test_summary_survives_monthly_maintenance_and_new_readers(self):
        self.run_job()
        actions = self.actions()
        self.assertLess(actions.index('prune'), actions.index('restic -r check'))
        state = self.status()
        self.assertTrue(state['verified_month'])
        self.assertEqual(state['finished'], state['last_success'])
        self.assertGreaterEqual(state['finished'], state['started'])
        self.assertEqual((state['added'], state['result']), (1000, 'ok'))
        # A restarted panel obtains a fresh view from a new --status process.
        for _ in range(2):
            view = json.loads(self.run_job('--status'))
            for field in ('started', 'finished', 'added', 'last_success', 'result', 'verified_month'):
                self.assertEqual(view[field], state[field])
        self.assertEqual(self.status(), state)
        self.assertEqual(self.actions(), actions)

    def test_recovery_guide(self):
        target = self.home / 'RESTORE-README.txt'
        self.run_job()
        self.assertEqual(target.read_bytes(), module.GUIDE.read_bytes())
        before = target.stat()
        self.run_job()
        self.assertEqual(target.stat().st_ino, before.st_ino)
        self.assertEqual(target.stat().st_mtime_ns, before.st_mtime_ns)
        target.write_text('old')
        self.run_job()
        self.assertEqual(target.read_bytes(), module.GUIDE.read_bytes())
        target.unlink()
        target.symlink_to(self.dev)
        self.run_job(expected=1)
        self.assertEqual(self.dev.stat().st_size, 0)
        self.assertEqual(self.status()['result'], 'error')
        self.assertEqual(self.actions().count('power-off'), 4)
        self.assertEqual(self.actions().count('restic -r backup'), 4)

    def test_inhibitor_failure(self):
        self.run_job(FAIL='inhibit', expected=1)
        self.assertEqual(self.status()['result'], 'error')
        self.assertIn('notify-send', self.actions())
        self.assertNotIn('udisksctl', self.actions())

    def test_installed_names_and_status(self):
        # Exercise the real instance lookup and the installed command via a link.
        unit = 'backup-disk@fake.service'
        wants = self.conf.parent / 'systemd/user/default.target.wants'
        wants.mkdir(parents=True)
        (wants / unit).touch()
        (self.bin / 'systemd-escape').write_text(
            '#!/bin/bash\necho /dev/disk/by-uuid/00000000-0000-0000-0000-000000000000\n')
        tool = self.bin / 'backup-disk'
        tool.symlink_to(SCRIPT)
        stored = self.state / 'state.json'
        now = int(time.time())
        record = {'phase': 'done', 'running': False, 'result': 'ok',
                  'last_success': now, 'verified_month': '2000-01', 'added': 512}
        stored.write_text(json.dumps(record))
        (self.conf / 'keep-powered-on').touch()
        view = json.loads(subprocess.check_output([tool, '--status'], env=self.env))
        self.assertTrue(view['keep'])
        self.assertFalse(view['overdue'])
        self.assertEqual(view['max_age_seconds'], module.MAX_AGE)
        self.assertEqual({k: view[k] for k in record}, record)
        self.assertEqual(self.status(), record)
        self.assertFalse((self.home / 'actions').exists())

    def test_age_and_disconnection(self):
        self.run_job('--init')
        initial = self.status()
        self.assertTrue(initial['connected'] and initial['overdue'])
        self.dev.unlink()
        with patch.object(module.time, 'time', return_value=module.MAX_AGE + 1):
            initial['last_success'] = 1
            s = module.view(initial, self.dev)
            self.assertTrue(s['overdue'])
            self.assertFalse(s['connected'])
            initial['last_success'] += 1
            self.assertFalse(module.view(initial, self.dev)['overdue'])

    def test_stale_running_state(self):
        self.run_job('--init')
        state = self.status()
        state.update(running=True, phase='backup')
        (self.state / 'state.json').write_text(json.dumps(state))
        status = json.loads(self.run_job('--status'))
        self.assertFalse(status['running'])
        self.assertEqual(status['phase'], 'error')

    def test_partial(self):
        self.run_job(RC='3', expected=1)
        self.assertEqual(self.status()['result'], 'partial')
        self.assertEqual(self.status()['last_success'], 0)
        self.assertNotIn('forget', self.actions())

    def test_stop_waits_for_child_then_closes(self):
        with self.launch(WAIT='1') as p:
            try:
                for _ in range(100):
                    if (self.home / 'actions').exists() and 'waiting' in self.actions():
                        break
                    time.sleep(.04)
                s = self.status()
                self.assertEqual((s['eta'], s['percent'], s['running']), (9, 50, True))
            finally:
                p.send_signal(signal.SIGTERM)
                p.communicate(timeout=8)
        self.assertEqual(self.status()['result'], 'stopped')
        a = self.actions()
        self.assertLess(a.index('interrupted'), a.index('unmount'))
        self.assertLess(a.index('unmount'), a.index('udisksctl lock'))
        self.assertLess(a.index('udisksctl lock'), a.index('power-off'))
        self.assertNotIn('forget', a)

    def test_failed_check_preserves_success(self):
        (self.state / 'last-success').write_text('2020-01-02 12:00:00')
        self.run_job('--init')
        last = self.status()['last_success']
        self.assertTrue(last and self.status()['overdue'])
        self.run_job(FAIL='check', expected=1)
        self.assertEqual(self.status()['last_success'], last)
        self.assertIn('power-off', self.actions())

    def test_unmount_failure(self):
        self.run_job(FAIL='unmount', expected=1)
        self.assertNotIn('power-off', self.actions())
        self.assertNotIn('udisksctl lock', self.actions())
        self.assertEqual(self.status()['phase'], 'error')

    def test_controls(self):
        self.run_job('--keep')
        self.run_job()
        self.assertNotIn('power-off', self.actions())
        self.run_job('--eject')
        self.assertIn('power-off', self.actions())
        self.run_job('--keep')
        self.assertFalse((self.conf / 'keep-powered-on').exists())
        self.run_job('--log')
        self.run_job('--start')
        self.run_job('--stop')
        self.assertIn('xdg-open', self.actions())
        self.assertIn('start', self.actions())
        self.assertIn('stop', self.actions())

    def test_exclusive(self):
        with patch.object(sys.modules['backup_disk'], 'STATE', self.state), module.lock():
            self.assertTrue(module.busy())
            self.run_job('--eject', expected=1)
            self.assertFalse((self.home / 'actions').exists())


if __name__ == '__main__':
    unittest.main()
