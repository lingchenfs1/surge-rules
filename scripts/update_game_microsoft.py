#!/usr/bin/env python3
"""Build Game and Microsoft from fixed upstreams. Validate both before writing."""
import hashlib
import io
import json
import re
import subprocess
import zipfile
from collections import Counter
from pathlib import Path

from check_privacy import check_text
from update_meta import DOMAIN_RE, covered, dedupe, parse

ROOT = Path(__file__).resolve().parents[1]
BM = 'https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Surge/'
URLS = {
    'Microsoft': BM + 'Microsoft/Microsoft.list',
    'Game': BM + 'Game/Game.list',
    'v2fly': 'https://codeload.github.com/v2fly/domain-list-community/zip/refs/heads/master',
}
DIRECT = ('GameDirect', 'SteamDownload', 'NintendoDownload')


def fetch(url):
    return subprocess.run([
        'curl', '-qfsS', '--proto', '=https', '--max-time', '45', '--retry', '2',
        '--max-filesize', '5000000', url,
    ], check=True, stdout=subprocess.PIPE).stdout


def entries(text):
    return [line for line in text.splitlines() if line and not line.startswith('#')]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def validate_surge(text, name):
    if check_text(text) or not text.startswith('# NAME: ' + name + '\n'):
        raise ValueError(f'Invalid {name} upstream')
    rows = entries(text)
    if not rows or len(rows) != len(set(rows)) or f'# TOTAL: {len(rows)}' not in text.splitlines():
        raise ValueError(f'{name} count or uniqueness check failed')
    return rows


def upstream_date(text):
    # Report the upstream's own timestamp, never the time of the workflow run.
    match = re.search(r'^# UPDATED: (\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})$', text, re.M)
    return match[1] if match else None


def microsoft(data, previous):
    text = data.decode('utf-8')
    rows = validate_surge(text, 'Microsoft')
    old = set(entries(previous))
    changes = old.symmetric_difference(rows)
    if len(changes) > 25 or len(rows) < 600:
        raise ValueError('Microsoft list size or change limit exceeded')
    for line in changes:
        kind, _, host = line.partition(',')
        if kind not in ('DOMAIN', 'DOMAIN-SUFFIX') or not DOMAIN_RE.fullmatch(host):
            raise ValueError('Review non-domain or unusual Microsoft rule changes')
    header = [line for line in text.splitlines() if line.startswith('#')]
    for line in header:
        if line not in previous.splitlines() and not re.fullmatch(
                r'# (?:UPDATED: [0-9: -]+|(?:DOMAIN|DOMAIN-SUFFIX|TOTAL): [0-9]+)', line):
            raise ValueError('Review new Microsoft header')
    counts = Counter(row.split(',')[0] for row in rows)
    for kind, count in counts.items():
        if f'# {kind}: {count}' not in header:
            raise ValueError('Incorrect Microsoft rule counts')
    snippet = ('# Adapted from blackmatrix7 Microsoft.list. Added Microsoft policy.\n'
               '# GPL v2 | See docs/Microsoft.md and licenses/blackmatrix7-GPL-2.0.txt\n'
               + ''.join(row + ',Microsoft\n' for row in rows))
    report = {'source': URLS['Microsoft'], 'sha256': sha(data), 'rule_count': len(rows),
              'counts': dict(sorted(counts.items())), 'upstream_updated': upstream_date(text)}
    return text, snippet, report


def game_sources(archive, surge, names):
    # Read only the selected text members. Do not extract files or follow includes.
    accepted, domestic = set(), set()
    digest = hashlib.sha256()
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        for name in names:
            member = z.getinfo('domain-list-community-master/data/' + name)
            if member.file_size > 200_000:
                raise ValueError('Unexpected Game source size')
            data = z.read(member)
            digest.update(name.encode() + b'\0' + data + b'\0')
            rows = set()
            for line in data.decode('utf-8').splitlines():
                line = line.partition('#')[0].strip()
                if not line or line.startswith('include:'):
                    continue
                if '@cn' in line.split():
                    domestic.update(parse(line))
                elif not {'@ads', '@telemetry'}.intersection(line.split()):
                    rows.update(parse(line))
            # Some collections only include other lists. Track their named children explicitly.
            if not rows:
                raise ValueError('Empty Game source: ' + name)
            accepted.update(rows)
    text = surge.decode('utf-8-sig')
    validate_surge(text, 'Game')
    other = parse(text)
    if len(accepted) < 500 or len(other) < 300:
        raise ValueError('Truncated Game upstream')
    report = {
        'v2fly': {'source': URLS['v2fly'], 'lists': len(names),
                  'selected_files_sha256': digest.hexdigest(), 'domains': len(accepted)},
        'blackmatrix7': {'source': URLS['Game'], 'sha256': sha(surge),
                         'upstream_updated': upstream_date(text), 'domains': len(other)},
    }
    return accepted, other, domestic, report


def select_game(existing, first, second, protected, config):
    blocked = {('DOMAIN-SUFFIX', name) for name in config['blocked_suffixes']}
    blocked.update(protected)
    excluded = set(config['initial_exclusions'])
    additions = set()
    for rule in first & second:
        kind, host = rule
        if host in excluded or covered(rule, existing) or covered(rule, blocked):
            continue
        if kind == 'DOMAIN-SUFFIX' and any(
                name == host or name.endswith('.' + host) for _, name in existing | blocked):
            continue  # never widen an exact host, a direct exception or a protected domain
        additions.add(rule)
    additions = dedupe(additions)
    if len(additions) > config['max_additions']:
        raise ValueError('Too many Game additions')
    return additions


def build(root, sources):
    def read(name):
        return (root / f'rules/{name}.list').read_text()

    config = json.loads((root / 'config/game-update.json').read_text())
    ms, snippet, ms_report = microsoft(sources['Microsoft'], read('Microsoft'))
    first, second, domestic, game_report = game_sources(
        sources['v2fly'], sources['Game'], config['lists'])
    direct = {name: read(name) for name in DIRECT}
    protected = domestic | parse(ms) | parse('\n'.join(direct.values()))
    game = read('Game')
    existing = parse(game)
    if not existing or len(existing) != len(entries(game)):
        raise ValueError('Invalid local Game list')
    added = select_game(existing, first, second, protected, config)
    if added:
        if '# Automated additions' not in game.splitlines():
            game = game.rstrip() + '\n\n# Automated additions\n'
        game = game.rstrip() + '\n' + ''.join(','.join(r) + '\n' for r in sorted(added))
    game_report['matching_source_rules'] = len(first & second)
    game_report['rule_count'] = len(entries(game))
    game_report['counts'] = dict(sorted(Counter(row.split(',')[0] for row in entries(game)).items()))
    game_report['sha256'] = sha(game.encode())
    rendered = []
    for name, text in {**direct, 'Game': game}.items():
        policy = '"🎮 UDP"' if name == 'Game' else 'DIRECT'
        rendered.append('# ' + name + '\n' + '\n'.join(
            f'{line},{policy},extended-matching' for line in entries(text)))
    outputs = {
        'rules/Game.list': game, 'snippets/Games.txt': '\n\n'.join(rendered) + '\n',
        'rules/Microsoft.list': ms, 'snippets/Microsoft.txt': snippet,
        'docs/game-sync.json': json.dumps(game_report, indent=2) + '\n',
        'docs/microsoft-sync.json': json.dumps(ms_report, indent=2) + '\n',
    }
    for path, data in outputs.items():
        if check_text(data):
            raise ValueError('Privacy check failed for ' + path)
    return outputs


def main():
    sources = {key: fetch(url) for key, url in URLS.items()}
    outputs = build(ROOT, sources)
    for path, text in outputs.items():
        (ROOT / path).write_bytes(text.encode())
    for name in ('Game', 'Microsoft'):
        print(name, len(entries(outputs[f'rules/{name}.list'])), 'rules')


if __name__ == '__main__':
    main()
