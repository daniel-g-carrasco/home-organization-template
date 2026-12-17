"""Integration checks with an isolated home, policy and notification sink."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class Daily(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.scripts = self.home / 'dev/project/scripts'
        source = Path(__file__).resolve().parents[1] / 'scripts'
        for name in ('home-check', 'layout_common.py', 'media/medianame.py', 'media/reorder_roll.py'):
            (self.scripts / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, self.scripts / name)
        self.roll = self.home / 'data/media/photos/camera-roll'
        self.roll.mkdir(parents=True)
        fake = self.scripts / 'notify-send'
        fake.write_text('#!/bin/sh\necho "$@" >> "$HOME/.alerts"\nexit "${FAIL:-0}"\n')
        fake.chmod(0o700)
        self.alerts = self.home / '.alerts'
        self.env = dict(os.environ, HOME=str(self.home), TZ='UTC', PATH=f"{self.scripts}:{os.environ['PATH']}")
        self.check = ('home-check', '--notify')
        self.plan = ('media/reorder_roll.py',)
        self.apply = (*self.plan, '--automatic', '--apply')

    def cmd(self, name, *args, success=True):
        result = subprocess.run([sys.executable, '-IB', self.scripts / name, *args],
                                env=self.env, capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode == 0, success, result)
        return result.stdout

    def test_scratch(self):
        root = self.home / 'scratch'
        for name in ('work/job', 'tests/bench', 'tools/tool', 'desktop', 'downloads'):
            (root / name).mkdir(parents=True)
        for name in ('stray', 'work/stray', 'downloads/old', 'desktop/new', 'tests/bench/new'):
            (root / name).touch()
        (root / 'tools/link').symlink_to(self.home)
        for name in ('downloads/old', 'tools/tool', 'tests/bench'):
            os.utime(root / name, (1, 1))
        self.assertIn('5 findings, 0 new', self.cmd(*self.check))
        report = self.cmd('home-check', '--quiet', success=False)
        self.assertIn('unexpected entries in ~/scratch: 3', report)
        self.assertIn('scratch items idle for more than 30 days: 2', report)
        self.assertNotIn('tests/bench', report)
        (root / 'work/new').touch()
        self.assertIn('6 findings, 1 new', self.cmd(*self.check))

    def test_baseline_all_items_age_same_count_and_reappearance(self):
        for i in range(15):
            (self.home / 'dev' / str(i)).touch()
        inbox = self.home / 'data/inbox'
        inbox.mkdir()
        old = inbox / 'old'
        old.touch()
        os.utime(old, (1, 1))
        self.assertIn('16 findings, 0 new', self.cmd(*self.check))
        os.utime(old, (86401, 86401))
        self.cmd(*self.check)
        self.assertFalse(self.alerts.exists())
        path = self.home / 'dev/14'
        path.rename(self.home / 'dev/replacement')
        self.assertIn('16 findings, 1 new', self.cmd(*self.check))
        self.assertNotIn('replacement', self.alerts.read_text())
        self.assertIn('0 new', self.cmd(*self.check))
        (self.home / 'dev/replacement').unlink()
        self.assertIn('0 new', self.cmd(*self.check))
        path.touch()
        self.assertIn('1 new', self.cmd(*self.check))
        self.assertEqual(self.alerts.read_text().count('home-check (+1)'), 2)

    def test_assistant_state_preserves_attachments(self):
        names = ('.agents', '.claude', '.codex-remote-attachments', '.kimi-code', '.orca', '.paseo')
        for name in names:
            folder = self.home / 'data/work' / name
            folder.mkdir(parents=True)
            (folder / 'attachment').write_text('keep')
        self.assertIn(f'{len(names)} findings', self.cmd(*self.check))
        for name in names:
            self.assertEqual((self.home / 'data/work' / name / 'attachment').read_text(), 'keep')

    def test_failed_notification_retries(self):
        self.cmd(*self.check)
        (self.home / 'loose').touch()
        self.env['FAIL'] = '1'
        self.cmd(*self.check, success=False)
        self.env['FAIL'] = '0'
        self.assertIn('1 new', self.cmd(*self.check))

    def populate(self, n=10):
        year = self.roll / '2020'
        year.mkdir()
        for i in range(n):
            (year / f'2020-01-01_00-00-00_{i}.jpg').write_text(str(i))

    def photo(self, name='PXL_20201212_123456.jpg', data='image'):
        path = self.roll / name
        path.write_text(data)
        os.utime(path, (1, 1))
        return path

    def test_dry_apply_collision_idempotent(self):
        self.populate()
        original = self.photo()
        taken = self.photo('2020/2020-12-12_12-34-56.jpg', 'taken')
        self.cmd(*self.plan)
        self.assertTrue(original.exists())
        self.assertIn('Renamed 1', self.cmd(*self.apply))
        self.assertEqual(taken.read_text(), 'taken')
        self.assertEqual(taken.with_name(taken.stem + '_2.jpg').read_text(), 'image')
        self.assertIn('Renamed 0', self.cmd(*self.apply))

    def test_block_whole_batch(self):
        self.populate()
        valid = self.photo()
        for name, value in [('PXL_20201213_123456.jpg', 'image'), ('PXL_20991213_123456.jpg', 'future'),
                            ('unknown.jpg', 'undated'), ('PXL_19991213_123456.jpg', 'old')]:
            with self.subTest(name=name):
                other = self.photo(name, value)
                self.cmd(*self.apply)
                self.assertTrue(other.exists() and valid.exists())
                other.unlink()
        self.assertEqual(self.alerts.read_text().count('Stopped'), 4)

    def test_limits(self):
        self.populate(2000)
        for i in range(201):
            self.photo(f'PXL_20201212_123456{i}.jpg', f'photo{i}')
        self.assertIn('Renamed 200', self.cmd(*self.apply))
        self.assertEqual(len(list(self.roll.glob('PXL*'))), 1)

    def test_small_roll_and_recent_download(self):
        self.populate()
        self.photo()
        second = self.photo('PXL_20201213_123456.jpg', 'second')
        second.touch()
        self.assertIn('deferring', self.cmd(*self.apply))
        os.utime(second, (1, 1))
        self.assertIn('Renamed 1', self.cmd(*self.apply))
        self.assertTrue(second.exists())

    def test_symlink(self):
        self.populate()
        original = self.photo()
        (self.roll / 'link').symlink_to(self.home)
        self.cmd(*self.apply, success=False)
        self.assertTrue(original.exists())


if __name__ == '__main__':
    unittest.main()
