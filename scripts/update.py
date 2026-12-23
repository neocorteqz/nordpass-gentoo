"""Check the stable amd64 channel. Stage reviewed candidates only with --prepare."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parents[1]
pkg = root / 'app-admin/nordpass-bin'
snap_id = '00CQ2MvSr0Ex7zwdGhCYTa0ZLMw3H6hf'
api = 'https://api.snapcraft.io'
curl = ['curl', '-fsSL', '--proto', '=https', '--max-time', '300', '--retry', '2']

def _pkg_key(path):
    ver_rev = path.stem.removeprefix('nordpass-bin-')
    ver, _, rev = ver_rev.partition('-r')
    return tuple(map(int, ver.split('.'))), int(rev) if rev else 0

def check():
    raw = subprocess.check_output(curl + ['-H', 'Snap-Device-Series: 16',
        '-H', 'Snap-Device-Architecture: amd64', api + '/v2/snaps/info/nordpass'])
    obj = json.loads(raw)
    if obj.get('snap-id') != snap_id:
        raise ValueError('Unexpected store identity')
    entry, = [r for r in obj['channel-map'] if r['channel']['name'] == 'stable'
              and r['channel']['architecture'] == 'amd64']
    ver, rev = entry['version'], entry['revision']
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', ver) or type(rev) != int:
        raise ValueError('Review version format manually')
    current = {}
    for path in pkg.glob('*.ebuild'):
        match = re.search(r'nordpass-([0-9]+)\.snap', path.read_text())
        if not match:
            raise ValueError(f'No snap revision found in {path.name}')
        number = int(match[1])
        if number not in current or _pkg_key(path) > _pkg_key(current[number]):
            current[number] = path
    old = max(current)
    prev = current[old]
    available = rev > old
    print(f'Local {prev.stem} revision {old}, upstream {ver} revision {rev}')
    if rev < old:
        raise ValueError('Store revision decreased. Check upstream manually.')
    if os.getenv('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a') as out:
            print(f'available={str(available).lower()}\nversion={ver}\nrevision={rev}', file=out)
    return entry, prev, old

def prepare(entry, prev, old, local=None):
    rev, ver = entry['revision'], entry['version']
    filename = f'nordpass-{rev}.snap'
    dest = pkg / f'nordpass-bin-{ver}.ebuild'
    if dest.exists() or rev <= old:
        raise ValueError('Same-version repack or existing revision. Review manually.')
    if tuple(map(int, ver.split('.'))) <= _pkg_key(prev)[0]:
        raise ValueError('Refusing downgrade')
    url = f'{api}/api/v1/snaps/download/{snap_id}_{rev}.snap'
    data = local.read_bytes() if local else subprocess.check_output(curl + [url])
    if len(data) != entry['download']['size'] or hashlib.sha3_384(data).hexdigest() != entry['download']['sha3-384']:
        raise ValueError('Size or SHA3-384 mismatch')
    recipe = prev.read_text().replace(f'_{old}.snap', f'_{rev}.snap').replace(f'nordpass-{old}.snap',filename)
    if url not in recipe or recipe.count(filename) != 2:
        raise ValueError('Unexpected recipe layout')
    line = f'DIST {filename} {len(data)} BLAKE2B {hashlib.blake2b(data).hexdigest()} SHA512 {hashlib.sha512(data).hexdigest()}'
    manifest = pkg / 'Manifest'
    rows = manifest.read_text().splitlines()
    if any(filename in row for row in rows):
        raise ValueError('Manifest already references candidate')
    with dest.open('x') as f:
        f.write(recipe)
    try:
        manifest.write_text('\n'.join(sorted(rows + [line])) + '\n')
    except Exception:
        dest.unlink(missing_ok=True)
        raise
    print('Candidate created. Review and test before committing.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--prepare', action='store_true')
    args = parser.parse_args()
    entry, prev, old = check()
    if args.prepare and entry['revision'] > old:
        prepare(entry, prev, old)
