import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import sync


class SyncTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.rows = []
        for n, m in sync.SOURCES.items():
            self.rows.append(dict(name=n, marketplaceName=m, version='1.0.0', enabled=True,
                                  marketplaceSource=dict(sourceType='git', source=sync.url(m))))
            market = self.home / '.tmp/marketplaces' / m
            market.mkdir(parents=True, exist_ok=True)
            (market / 'head').write_text('old')
            root = self.home / 'plugins/cache' / m / n / '1.0.0'
            root.mkdir(parents=True)
            (root / 'plugin.json').write_text(json.dumps(dict(name=n, version='1.0.0')))
            (root / 'SKILL.md').write_text('old')
        fake = patch.object(sync, 'cli', side_effect=self.cli)
        self.mock = fake.start()
        self.addCleanup(fake.stop)
        self.before = sync.snapshot(self.home)

    def cli(self, home, *args):
        if args[0] == 'list':
            return json.dumps(dict(installed=self.rows))
        if args[0] == 'marketplace':
            if args[-1] == sync.MARKETS[1]:
                raise RuntimeError('network failure')
            (home / '.tmp/marketplaces' / args[-1] / 'head').write_text('new')
            for p in (home / 'plugins/cache' / args[-1]).rglob('SKILL.md'):
                p.write_text('new')

    def test_rollback_after_partial_upgrade(self):
        with self.assertRaisesRegex(RuntimeError, 'network failure'):
            sync.apply(self.home, self.before, self.before, list(sync.SOURCES))
        self.assertEqual(sync.snapshot(self.home), self.before)
        for p in self.home.rglob('head'):
            self.assertEqual(p.read_text(), 'old')

    def test_rollback_on_mismatch(self):
        with self.assertRaisesRegex(RuntimeError, 'verification'):
            sync.apply(self.home, self.before, self.before, ['agent-coordinator'])
        self.assertEqual(sync.snapshot(self.home), self.before)

    def test_noop_and_same_version(self):
        self.assertEqual(sync.plan(self.before, self.before), [])
        next(self.home.rglob('SKILL.md')).write_text('new')
        self.assertEqual(len(sync.plan(self.before, sync.snapshot(self.home))), 1)

    def test_downgrade(self):
        with self.assertRaisesRegex(RuntimeError, 'downgrade'):
            sync.plan(self.before, dict.fromkeys(sync.SOURCES, ('0.9.9', {})))

    def test_wrong_market(self):
        self.rows.append(dict(self.rows[-1], marketplaceName='agents-skills-schema'))
        with self.assertRaisesRegex(RuntimeError, 'duplicate'):
            sync.installed(self.home)

    def test_disabled(self):
        self.rows[0]['enabled'] = False
        with self.assertRaisesRegex(RuntimeError, 'Disabled'):
            sync.installed(self.home)


if __name__ == '__main__':
    unittest.main()
