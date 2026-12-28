"""Materialize the two user-supplied GLBs as local, lazily fetched chunks for Vite."""
from hashlib import sha256
from pathlib import Path
import argparse

def prepare(kit, web):
    folder = web / 'src/assets-local'
    folder.mkdir(exist_ok=True)
    for name, stem, expected in (
        ('student-fp', 'student', '2fae62224b401826b0a25392b10450b7baa665f0ed8faa0cbbd692f01bf450be'),
        ('umbrella', 'umbrella', '016a506f9586658095c6f44ccb71c3cc286064ce5e2c889085750e569d8cffe2'),
    ):
        data = (kit / 'assets/player' / (name + '.glb')).read_bytes()
        if sha256(data).hexdigest() != expected:
            raise ValueError(f'Unexpected {name} version')
        block = 5 * 1024**2
        files = []
        for i in range(0, len(data), block):
            part = folder / (stem + (f'-{i // block}' if len(data) > block else '') + '.bin')
            chunk = data[i:i + block]
            if not part.exists():
                with part.open('xb') as fp:
                    fp.write(chunk)
            if part.read_bytes() != chunk:
                raise ValueError(f'Existing chunk differs: {part}')
            files.append(part.name)
        print(name, len(data), files)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('kit', type=Path, nargs='?', default=Path(__file__).resolve().parents[2])
    prepare(parser.parse_args().kit, Path(__file__).resolve().parents[2] / 'web')
