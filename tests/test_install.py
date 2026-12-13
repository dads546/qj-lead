"""Installer filesystem invariants; no network, credentials or model calls."""

from contextlib import redirect_stdout
import importlib.util
import io
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('qj_install', ROOT / 'scripts/install.py')
installer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(installer)


class InstallTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.target = self.root / 'project with spaces'
        self.target.mkdir()
        self.source = ROOT / '.opencode'

    def run_install(self, apply=True):
        with redirect_stdout(io.StringIO()):
            return installer.install(self.source, self.target, apply)

    def test_preview_writes_nothing(self):
        self.run_install(False)
        self.assertEqual(list(self.target.iterdir()), [])

    def test_install_is_complete_and_repeatable(self):
        first, _ = self.run_install()
        expected = [self.source / item for item in installer.BUNDLE_FILES]
        self.assertEqual(first, len(expected))
        for src in expected:
            self.assertEqual(src.read_bytes(),
                             (self.target / '.opencode' / src.relative_to(self.source)).read_bytes())
        self.assertEqual(self.run_install(), (0, len(expected)))

    def test_existing_configuration_and_agents_survive(self):
        config = self.target / 'opencode.json'
        config.write_text('{"model":"custom/model"}')
        agents = self.target / 'AGENTS.md'
        agents.write_text('Existing project instructions')
        custom = self.target / '.opencode/agents/custom.md'
        custom.parent.mkdir(parents=True)
        custom.write_text('custom agent')
        self.run_install()
        self.assertEqual(config.read_text(), '{"model":"custom/model"}')
        self.assertEqual(agents.read_text(), 'Existing project instructions')
        self.assertEqual(custom.read_text(), 'custom agent')

    def test_conflict_fails_before_any_write(self):
        conflict = self.target / '.opencode/agents/qj-qa.md'
        conflict.parent.mkdir(parents=True)
        conflict.write_text('Keep this customized QA')
        before = sorted(str(p.relative_to(self.target)) for p in self.target.rglob('*'))
        with self.assertRaises(installer.InstallError):
            self.run_install()
        after = sorted(str(p.relative_to(self.target)) for p in self.target.rglob('*'))
        self.assertEqual(before, after)
        self.assertEqual(conflict.read_text(), 'Keep this customized QA')

    def test_symlink_directory_cannot_escape_project(self):
        outside = self.root / 'outside'
        outside.mkdir()
        (self.target / '.opencode').symlink_to(outside, target_is_directory=True)
        with self.assertRaises(installer.InstallError):
            self.run_install()
        self.assertEqual(list(outside.iterdir()), [])

    def test_dangling_symlink_file_is_rejected(self):
        agents = self.target / '.opencode/agents'
        agents.mkdir(parents=True)
        missing = self.root / 'should-not-be-created'
        (agents / 'qj-qa.md').symlink_to(missing)
        with self.assertRaises(installer.InstallError):
            self.run_install()
        self.assertFalse(missing.exists())

    def test_missing_target_is_rejected(self):
        with self.assertRaises(installer.InstallError):
            installer.plan_install(self.source, self.root / 'missing')

    def test_local_configuration_and_cache_are_not_distributed(self):
        import shutil
        source = self.root / 'source'
        shutil.copytree(self.source, source)
        (source / 'qj-lead/PROJECT.md').write_text('private project setup')
        (source / 'auth.json').write_text('private local data')
        cache = source / 'node_modules/cache'
        cache.mkdir(parents=True)
        (cache / 'data.json').write_text('cache data')
        with redirect_stdout(io.StringIO()):
            installer.install(source, self.target, apply=True)
        self.assertFalse((self.target / '.opencode/qj-lead/PROJECT.md').exists())
        self.assertFalse((self.target / '.opencode/auth.json').exists())
        self.assertFalse((self.target / '.opencode/node_modules').exists())

    def test_incomplete_bundle_does_not_partially_install(self):
        source = self.root / 'incomplete'
        source.mkdir()
        with self.assertRaises(installer.InstallError):
            installer.install(source, self.target, apply=True)
        self.assertEqual(list(self.target.iterdir()), [])

    def test_file_in_place_of_directory_is_rejected(self):
        (self.target / '.opencode').write_text('not a directory')
        with self.assertRaises(installer.InstallError):
            self.run_install()
        self.assertEqual((self.target / '.opencode').read_text(), 'not a directory')


if __name__ == '__main__':
    unittest.main()
