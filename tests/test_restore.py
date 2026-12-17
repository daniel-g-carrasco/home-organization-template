"""Simulated volume. Optional integration uses a disposable, local restic repository."""
import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import shutil
import signal
import subprocess as sp
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/backup-restore'
loader = importlib.machinery.SourceFileLoader('restore', str(SCRIPT))
restore = importlib.util.module_from_spec(importlib.util.spec_from_loader('restore', loader))
loader.exec_module(restore)
disk = restore.disk


class VolumeTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name).resolve()
        self.home = base / 'home'
        self.home.mkdir()
        self.dev = base / 'device'
        self.dev.touch()
        self.root = base / 'volume'
        self.repo = self.root / 'restic'
        self.repo.mkdir(parents=True)
        self.state = self.home / '.local/state/backup-disk'
        self.config = self.home / '.config/backup-disk'
        self.config.mkdir(parents=True)
        self.calls = []
        self.clear = self.mounted = False
        self.enterContext(patch.multiple(
            disk, HOME=self.home, STATE=self.state, CONF=self.config,
            instance=lambda: ('test', self.dev), disk=self.action,
            clear_device=lambda _: 'clear' if self.clear else None,
            mountpoint=lambda _: self.root if self.mounted else None,
        ))
        self.output = self.enterContext(contextlib.redirect_stdout(io.StringIO()))

    def action(self, action, device, *options):
        self.calls.append(action)
        if action == 'unlock':
            self.assertIn('--read-only', options)
            self.assertIn(str(self.config / 'luks.key'), options)
            self.clear = True
        elif action == 'mount':
            self.assertEqual(options, ('--options', 'ro'))
            self.mounted = True
        elif action == 'unmount':
            self.mounted = False
        elif action == 'lock':
            self.assertFalse(self.mounted)
            self.clear = False
        else:
            self.fail(action)


class Safety(VolumeTest):
    def setUp(self):
        super().setUp()
        (self.repo / 'config').touch()
        self.reader = self.enterContext(patch.object(disk.Interruptible, 'run_restic'))

    def test_plans_do_not_touch_disk_or_create_files(self):
        restore.main([])
        restore.main(['data/folder'])
        self.assertIn('Dry run', self.output.getvalue())
        self.assertFalse((self.home / 'scratch').exists())
        self.assertFalse(self.state.exists())
        self.assertEqual(self.calls, [])

    def test_paths_and_options(self):
        (self.home / 'link').symlink_to(self.root)
        for args in [['../escape'], ['/'], ['data', '--dest', str(self.home)],
                     ['data', '--dest', str(self.home / 'link/dir')],
                     ['data', '--dest', str(self.home / 'data/new')],
                     ['data', '--replace-original'], ['data', '--snapshot', 'latest:/'],
                     ['--list', '--apply'], ['--apply'], ['data', '--app']]:
            with self.subTest(args=args), contextlib.redirect_stderr(io.StringIO()), \
                    self.assertRaises((ValueError, SystemExit, FileNotFoundError)):
                restore.main(args)
        self.assertEqual(self.calls, [])

    def test_missing_disk_and_busy(self):
        with disk.lock(), self.assertRaises(BlockingIOError):
            restore.main(['--list'])
        self.dev.unlink()
        with self.assertRaises(RuntimeError):
            restore.main(['--list'])
        self.assertFalse(self.calls)

    def test_lifecycle_and_read_failure(self):
        self.reader.side_effect = RuntimeError('failed')
        for initial, expected in [((False, False), ['unlock', 'mount', 'unmount', 'lock']),
                                  ((True, False), ['mount', 'unmount']), ((True, True), [])]:
            self.calls.clear()
            self.clear, self.mounted = initial
            with self.assertRaises(RuntimeError):
                restore.main(['--list'])
            self.assertEqual(self.calls, expected)
            self.assertEqual((self.clear, self.mounted), initial)
        self.assertFalse((self.state / 'state.json').exists())

    def test_signal_and_failed_unmount(self):
        self.reader.side_effect = lambda *_, **kw: signal.raise_signal(signal.SIGTERM)
        with self.assertRaises(disk.Cancelled):
            restore.main(['--list'])
        self.assertEqual(self.calls, ['unlock', 'mount', 'unmount', 'lock'])
        self.calls.clear()

        def fail(action, *args):
            if action == 'unmount':
                raise RuntimeError('busy')
            self.action(action, *args)

        self.reader.side_effect = None
        with patch.object(disk, 'disk', fail), self.assertRaises(RuntimeError):
            restore.main(['--list'])
        self.assertEqual(self.calls, ['unlock', 'mount'])

    def test_refuse_volume_destination_and_missing_repository(self):
        with self.assertRaises(ValueError):
            restore.main(['data/file', '--dest', str(self.root / 'copy'), '--apply'])
        self.assertFalse((self.root / 'copy').exists())
        (self.repo / 'config').unlink()
        with self.assertRaises(RuntimeError):
            restore.main(['--list'])
        self.assertEqual(self.calls[-2:], ['unmount', 'lock'])
        self.reader.assert_not_called()

    def test_file_edited_during_confirmation(self):
        path = self.config.parent / 'example'
        copy = self.root / 'copy'
        path.write_text('current')
        copy.write_text('old')

        def edit(_):
            path.write_text('changed')
            return 'REPLACE'

        with patch('builtins.input', edit), self.assertRaises(RuntimeError):
            restore.compare_and_exchange(path, copy)
        self.assertEqual(path.read_text(), 'changed')
        self.assertEqual(copy.read_text(), 'old')

    def test_comparison_and_protection(self):
        path = self.config.parent / 'example'
        copy = self.root / 'copy'
        path.write_text('current')
        copy.write_text('current')
        with patch('builtins.input') as prompt:
            restore.compare_and_exchange(path, copy)
            prompt.assert_not_called()
        copy.write_text('old')
        with patch('builtins.input', return_value='no'):
            restore.compare_and_exchange(path, copy)
        self.assertEqual(path.read_text(), 'current')
        with patch.object(sp, 'run', return_value=sp.CompletedProcess([], 2)), \
                patch('builtins.input') as prompt, self.assertRaises(sp.CalledProcessError):
            restore.compare_and_exchange(path, copy)
        prompt.assert_not_called()
        link = path.with_suffix('.link')
        link.symlink_to(path)
        with self.assertRaises(ValueError):
            restore.compare_and_exchange(link, copy)
        self.assertEqual(path.read_text(), 'current')


@unittest.skipUnless(shutil.which('restic'), 'restic is optional for the isolated integration test')
class Integration(VolumeTest):
    def test_disposable_repository(self):
        # No inherited repository, credentials, or cache. No block device access.
        self.enterContext(patch.dict(os.environ, {'HOME': str(self.home), 'PATH': os.environ['PATH']},
                                     clear=True))
        (self.config / 'restic-password').write_text(os.urandom(24).hex())
        os.environ['RESTIC_PASSWORD_FILE'] = str(self.config / 'restic-password')

        def client(*args):
            return sp.check_output(['restic', '--no-cache', '-r', self.repo, *args], text=True)

        client('init')
        folder = self.home / 'data/dir sample'
        folder.mkdir(parents=True)
        item = folder / 'a[1].txt'
        item.write_text('first')
        (folder / 'a1.txt').write_text('other')
        client('backup', '-q', folder)
        first = json.loads(client('snapshots', '--json'))[0]['id']
        item.write_text('second version')
        client('backup', '-q', folder)
        restore.main(['--list'])
        self.assertEqual(self.calls, ['unlock', 'mount', 'unmount', 'lock'])
        restore.main([str(item.relative_to(self.home)), '--apply'])
        dest = next((self.home / 'scratch/tests').iterdir())
        self.assertEqual(list(dest.iterdir()), [dest / item.name])
        self.assertEqual((dest / item.name).read_text(), 'second version')
        custom = self.home / 'copy'
        restore.main([str(folder), '--apply', '--snapshot', first[:8], '--dest', str(custom)])
        self.assertEqual((custom / folder.name / item.name).read_text(), 'first')
        self.assertEqual((custom / folder.name / 'a1.txt').read_text(), 'other')
        self.assertEqual(item.read_text(), 'second version')
        with self.assertRaises(ValueError):
            restore.main([str(item), '--apply', '--dest', str(custom)])
        with self.assertRaises(RuntimeError):
            restore.main([str(folder / 'missing'), '--apply'])
        self.assertEqual(self.calls[-2:], ['unmount', 'lock'])
        if '--exchange' in sp.check_output(['mv', '--help'], text=True):
            with patch('builtins.input', return_value='REPLACE'):
                restore.main([str(item), '--apply', '--snapshot', first, '--replace-original'])
            self.assertEqual(item.read_text(), 'first')
            old = next((self.state / 'originals').iterdir()) / item.name
            self.assertEqual(old.read_text(), 'second version')
        self.assertFalse((self.state / 'state.json').exists())
        self.assertFalse(self.clear or self.mounted)


if __name__ == '__main__':
    unittest.main()
