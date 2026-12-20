import hashlib
import io
import json
import sys
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import update_game_microsoft as sync


def suffix(host):
    return ('DOMAIN-SUFFIX', host)


class GameSyncTest(unittest.TestCase):
    def setUp(self):
        self.cfg = json.loads((ROOT / 'config/game-update.json').read_text())
        self.old = {suffix('existing.example'), ('DOMAIN', 'play.publisher.example')}
        self.protected = {suffix('direct.example'), suffix('office.example')}

    def select(self, rows, other=None):
        return sync.select_game(self.old, rows, rows if other is None else other,
                                self.protected, self.cfg)

    def test_consensus_and_deduplication(self):
        candidate = suffix('newgame.example')
        rows = {candidate, suffix('store.newgame.example'), suffix('new.existing.example')}
        self.assertEqual(self.select(rows), {candidate})
        self.assertFalse(self.select(rows, {('DOMAIN', candidate[1])}))
        self.assertFalse(self.select(rows, set()))

    def test_protected_and_widening(self):
        blocked = ['publisher.example', 'play.publisher.example', 'x.direct.example',
                   'x.office.example', 'steamcontent.com', 'cdn.cloudflare.com', 'office.com',
                   'qq.com', 'live.com', 'login.live.com', 'game.cn', 'github.com',
                   self.cfg['initial_exclusions'][0]]
        self.assertFalse(self.select(set(map(suffix, blocked))))

    def test_limit_and_invalid_archive(self):
        with self.assertRaises(ValueError):
            self.select({suffix(f'game{i}.example') for i in range(26)})
        with self.assertRaises(zipfile.BadZipFile):
            sync.game_sources(b'<html>', b'', ['steam'])

    def test_report_consistency(self):
        report = json.loads((ROOT / 'docs/game-sync.json').read_text())
        game = (ROOT / 'rules/Game.list').read_bytes()
        self.assertEqual(report['sha256'], hashlib.sha256(game).hexdigest())
        self.assertEqual(report['rule_count'], len(sync.entries(game.decode())))
        self.assertEqual(report['v2fly']['lists'], len(self.cfg['lists']))

    def test_full_build_and_repeated_update(self):
        import tempfile
        archive = io.BytesIO()
        hosts = [f'game{i}.example' for i in range(501)]
        with zipfile.ZipFile(archive, 'w') as z:
            z.writestr('domain-list-community-master/data/test',
                       '\n'.join(hosts + ['domestic.example @cn', 'login.live.com',
                                         'download.nvidia.com', 'steamcontent.com', 'bad.example @ads']))
        common = [hosts[0], 'domestic.example', 'login.live.com', 'download.nvidia.com',
                  'steamcontent.com', 'bad.example']
        rows = common + [f'other{i}.example' for i in range(300)]
        game = f'# NAME: Game\n# TOTAL: {len(rows)}\n' + ''.join(
            'DOMAIN-SUFFIX,' + host + '\n' for host in rows)
        with tempfile.TemporaryDirectory() as tmp:
            temp = Path(tmp)
            for folder in ['rules', 'config']:
                (temp / folder).mkdir()
            for name in (*sync.DIRECT, 'Game', 'Microsoft'):
                path = f'rules/{name}.list'
                (temp / path).write_bytes((ROOT / path).read_bytes())
            self.cfg['lists'] = ['test']
            (temp / 'config/game-update.json').write_text(json.dumps(self.cfg))
            sources = {'Microsoft': (temp / 'rules/Microsoft.list').read_bytes(),
                       'Game': game.encode(), 'v2fly': archive.getvalue()}
            outputs = sync.build(temp, sources)
            report = json.loads(outputs['docs/game-sync.json'])
            self.assertEqual(report['matching_source_rules'], 4)
            self.assertEqual(sum(report['counts'].values()), report['rule_count'])
            previous = (temp / 'rules/Game.list').read_text()
            self.assertEqual(set(sync.entries(outputs['rules/Game.list'])) - set(sync.entries(previous)),
                             {'DOMAIN-SUFFIX,game0.example'})
            self.assertIn('game0.example,"🎮 UDP",extended-matching', outputs['snippets/Games.txt'])
            (temp / 'rules/Game.list').write_text(outputs['rules/Game.list'])
            self.assertEqual(outputs, sync.build(temp, sources))


class MicrosoftSyncTest(unittest.TestCase):
    def setUp(self):
        self.source = (ROOT / 'rules/Microsoft.list').read_text()

    def test_upstream_timestamp(self):
        self.assertEqual(sync.upstream_date('# UPDATED: 2026-12-20 06:23:00\n'), '2026-12-20 06:23:00')
        self.assertIsNone(sync.upstream_date('# UPDATED: invalid'))

    def test_exact_sync_and_added_domain(self):
        import re
        def increment(m):
            return m[1] + str(int(m[2]) + 1)
        text = re.sub(r'(# (?:DOMAIN-SUFFIX|TOTAL): )(\d+)', increment, self.source)
        text = text.rstrip() + '\nDOMAIN-SUFFIX,newservice.example\n'
        updated, snippet, report = sync.microsoft(text.encode(), self.source)
        self.assertEqual(updated, text)
        self.assertIn('DOMAIN-SUFFIX,newservice.example,Microsoft\n', snippet)
        self.assertEqual(report['sha256'], hashlib.sha256(text.encode()).hexdigest())

    def test_reject_unexpected_content(self):
        for change in ['DOMAIN-KEYWORD,foo', 'PROCESS-NAME,AnotherApp', 'USER-AGENT,*',
                       'DOMAIN-SUFFIX,service.example,DIRECT', 'DOMAIN-SUFFIX,com',
                       'DOMAIN-SUFFIX,*.example', 'DOMAIN-SUFFIX,invalid host']:
            with self.subTest(change=change), self.assertRaises(ValueError):
                sync.microsoft(self.source.replace('DOMAIN-KEYWORD,microsoft', change).encode(),
                               self.source)
        with self.assertRaises(ValueError):
            sync.microsoft(self.source[:800].encode(), self.source)

    def test_upstream_error_does_not_publish(self):
        with patch.object(sync, 'fetch', side_effect=[b'first', OSError('unavailable')]), \
             patch.object(Path, 'write_bytes') as write, self.assertRaises(OSError):
            sync.main()
        write.assert_not_called()
