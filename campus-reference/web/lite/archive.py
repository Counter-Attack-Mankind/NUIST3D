"""Pack the allowlisted local website and compare every archived byte to its input."""
from pathlib import Path
from hashlib import sha256
import argparse
import gzip
import json
import re
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

root = Path(__file__).resolve().parents[2]
work = root / '.work' / 'evening'
site = work / 'lite' / 'site'
package = work / 'NUIST3D-lite.zip'


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def files():
    # Read the build's own list of independent scene pieces. Never take the
    # entire working directory as ZIP input, even if an extra file is present.
    build = json.loads((site.parent / 'build.json').read_bytes())
    manifest = (site / 'campus.bin').read_bytes()
    require(sha256(manifest).hexdigest() == build['manifest'], 'campus.bin checksum')
    doc = json.loads(gzip.decompress(manifest))
    require(doc['parts'] == build['parts'], 'scene chunk list')
    require(doc['index']['source'] == build['source'], 'scene revision')
    expected = {'campus.bin', 'dusk.mp3', '.nojekyll', 'index.html', 'README.md',
                'CREDITS.md', 'flag-icons-LICENSE.txt', 'three-LICENSE.txt',
                'three-mesh-bvh-LICENSE.txt', 'meshoptimizer-LICENSE.txt'}
    for name, length, digest in build['parts']:
        require(re.fullmatch(r'(atlas|xyz|faces|vectors|shade|uv)-[a-f0-9]{14}\.bin', name), name)
        data = (site / name).read_bytes()
        require(len(data) == length and sha256(data).hexdigest() == digest, name)
        expected.add(name)
    generated = re.compile(r'assets/(?:(?:a|w|track|views|index)-[\w-]+\.(?:js|css)|'
                           r'(?:dual-sky\.png|west-verge\.png|west-visibility\.png|west-grain|'
                           r'leafy_grass\.jpg|pebbles\.jpg)-[\w-]+\.webp)')
    names = set()
    for entry in site.rglob('*'):
        name = entry.relative_to(site).as_posix()
        require(not entry.is_symlink() and entry.resolve().is_relative_to(site.resolve()), name)
        if entry.is_dir():
            require(name == 'assets', name)
            continue
        require(name in expected or generated.fullmatch(name), name)
        names.add(name)
    require(expected <= names, sorted(expected - names))
    require(any(name.startswith('assets/index-') and name.endswith('.js') for name in names), 'entry script')
    return {name:(site / name).read_bytes() for name in sorted(names)}


def verify(path, inputs):
    with ZipFile(path) as z:
        require(len(z.namelist()) == len(inputs) and set(z.namelist()) == set(inputs), 'archive entries')
        for name, data in inputs.items():
            require(z.read(name) == data, name)
    print(len(inputs), 'files', sum(map(len,inputs.values())), 'bytes before ZIP')
    print(path.name, path.stat().st_size, 'bytes', sha256(path.read_bytes()).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='compare the current ZIP with the site')
    args = parser.parse_args()
    inputs = files()
    if args.check:
        verify(package, inputs)
        return
    # Create an independent archive for subsequent releases. Keep existing ZIPs.
    if package.exists():
        with ZipFile(package) as z:
            if sorted(z.namelist()) == list(inputs) and all(z.read(k)==v for k,v in inputs.items()):
                verify(package, inputs)
                return
        version = sha256(json.dumps({k:sha256(v).hexdigest() for k,v in inputs.items()}).encode()).hexdigest()
        dest = package.with_name('NUIST3D-lite-' + version[:12] + '.zip')
    else:
        dest = package
    if not dest.exists():
        with ZipFile(dest, 'x') as z:
            for name, data in inputs.items():
                z.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED, compresslevel=9)
    verify(dest, inputs)


if __name__ == '__main__':
    main()
