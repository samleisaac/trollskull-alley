"""Build a self-contained copy of Trollskull Alley with the Python standard library."""
from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zlib

from tools import pack_manor

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'assets'
DIST = ROOT / 'dist'


def verify(scene, shops):
    def unpack(s):
        return zlib.decompress(base64.b64decode(s, validate=True))
    assert len(unpack(scene['data'])) == 48 * sum(r[1] for r in scene['ranges'].values())
    assert len(unpack(scene['wet'])) == 768 * 512 * 3
    assert len(unpack(scene['surface'])) == 11 * 512 * 512 * 2 + 768 * 512 * 3
    assert len(scene['pins']) == 8
    assert len(shops) == 7
    floors = [level for shop in shops.values() for level in shop['levels']]
    assert len(floors) == 15
    for level in floors:
        assert len(unpack(level['data'])) % 48 == 0
        assert len(unpack(level['floor'])) == 160 * 160 * 3


def js(text):
    return json.dumps(text, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


def pack(assets, output):
    def read(file):
        return (ROOT / 'viewer' / file).read_text(encoding='utf-8')
    scene = json.loads((assets / 'alley.json').read_text(encoding='utf-8'))
    shops = json.loads((assets / 'shops.json').read_text(encoding='utf-8'))
    verify(scene, shops)
    embedded = {
        'model.js': 'window.ALLEY=' + js(scene) + ';',
        'shops.js': 'window.SHOPS=' + js(shops) + ';',
        'manor-embed.js': 'window.MANOR_DOCUMENT=' + js(pack_manor.html()) + ';',
    }
    html = read('index.html')
    notice = (ROOT / 'LICENSE').read_text(encoding='utf-8').strip()
    html = html.replace('<!doctype html>', '<!doctype html>\n<!--\n' + notice +
        '\n\nOriginal artwork by samleisaac: CC BY-NC 4.0, noncommercial use only.\n'
        'https://creativecommons.org/licenses/by-nc/4.0/\n'
        'https://github.com/samleisaac/trollskull-alley\n'
        'Unofficial fan project. Third-party rights are not included.\n-->')
    for f in ['alley.css', 'interior.css', 'weather.css']:
        tag = f'<link rel="stylesheet" href="{f}">'
        assert html.count(tag) == 1
        html = html.replace(tag, '<style>' + read(f) + '</style>')
    for f in [*embedded, 'atmosphere.js', 'viewer.js']:
        tag = f'<script src="{f}"></script>'
        assert html.count(tag) == 1
        body = embedded[f] if f in embedded else read(f)
        assert '</script' not in body.lower()
        html = html.replace(tag, '<script>' + body + '</script>')
    output.parent.mkdir(exist_ok=True, parents=True)
    output.write_text(html, encoding='utf-8', newline='\n')
    print(f'Built {output.name} ({output.stat().st_size:,} bytes)')


def rebuild(binary, target):
    blender = shutil.which(binary)
    if not blender:
        raise SystemExit('Pass --blender with the path to your Blender executable.')
    target.mkdir(exist_ok=True, parents=True)
    # Build in an isolated tree to keep hand-edited assets and checkouts untouched.
    with tempfile.TemporaryDirectory(prefix='trollskull-alley-') as tmp:
        work = Path(tmp)
        shutil.copytree(ROOT / 'src', work, dirs_exist_ok=True)
        ext, rooms, weather = (work / s for s in ('exterior', 'rooms', 'weather'))
        for stage in (ext, rooms, weather):
            for sub in ('web', 'checks', 'renders'):
                (stage / sub).mkdir(exist_ok=True)

        def run(script, source=None, *args):
            command = [blender, '--background', '--factory-startup']
            if source:
                command.append(str(source))
            command.extend(['--python-exit-code', '1', '--python', str(script), '--', *args])
            subprocess.run(command, cwd=work, check=True)

        run(ext / 'scripts/exteriors.py', None, 'web')
        run(rooms / 'scripts/build_interiors.py')
        run(rooms / 'scripts/night.py', rooms / 'shops.blend')
        run(weather / 'scripts/weather.py', rooms / 'district.blend', 'web')
        model = target / 'trollskull-alley.blend'
        run(ROOT / 'tools/portable_blend.py', weather / 'trollskull-alley.blend', str(model))
        run(ROOT / 'tools/portable_blend.py', model, 'check')
        run(weather / 'scripts/verify.py', model)
        for source, filename in [(weather / 'web/model.js', 'alley.json'), (rooms / 'web/shops.js', 'shops.json')]:
            value = json.loads(source.read_text(encoding='utf-8').split('=', 1)[1].strip().rstrip(';'))
            (target / filename).write_text(js(value) + '\n', encoding='utf-8', newline='\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rebuild', action='store_true', help='Rebuild geometry and the editable scene from source.')
    parser.add_argument('--blender', default='blender')
    parser.add_argument('--output-dir', type=Path, default=DIST)
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit('Run without -O so that asset checks are enabled.')
    out = args.output_dir.resolve()
    assets = ASSETS
    if args.rebuild:
        assets = out / 'assets'
        rebuild(args.blender, assets)
    pack(assets, out / 'trollskull-alley.html')


if __name__ == '__main__':
    main()
