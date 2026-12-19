"""Compare every staged ELF's direct dependencies with the reviewed SONAME list."""
from pathlib import Path
import os
import re
import subprocess
import sys

# Relative path -> literal target. Revision 237 installs no symlinks.
REVIEWED_LINKS = {}

def inspect(root):
    root = root.resolve(strict=True)
    deps = set()
    for path in sorted(root.rglob('*')):
        if path.is_symlink():
            target = os.readlink(path)
            if target != REVIEWED_LINKS.get(path.relative_to(root).as_posix()):
                raise SystemExit(f'Unreviewed symlink: {path}')
            # Accept only direct relative aliases to files audited in this tree.
            relative = Path(target)
            if relative.is_absolute() or '..' in relative.parts:
                raise SystemExit(f'Unsafe target: {path}')
            dest = path.parent / relative
            if dest.resolve() != dest or not dest.is_file():
                raise SystemExit(f'Invalid target: {path}')
            continue
        if path.stat().st_mode & 0o6022:
            raise SystemExit(f'Unsafe permissions: {path}')
        if not path.is_file():
            continue
        with path.open('rb') as f:
            if f.read(4) != b'\x7fELF':
                continue
        try:
            info = subprocess.check_output(
                ['readelf', '-dW', path], text=True, env=dict(os.environ, LC_ALL='C'))
        except OSError as exc:
            raise SystemExit(f'Cannot run readelf for {path}: {exc}') from None
        except subprocess.CalledProcessError as exc:
            raise SystemExit(f'readelf failed for {path} (exit {exc.returncode})') from None
        deps.update(re.findall(r'\(NEEDED\).*?\[(.*?)\]', info))
    return deps

if __name__ == '__main__':
    tree = Path(sys.argv[1])
    required = Path(__file__).with_name('required.txt').read_text().splitlines()
    if not required:
        raise SystemExit('Empty staged layout contract')
    for name in required:
        if not name or Path(name).is_absolute() or '..' in Path(name).parts:
            raise SystemExit(f'Invalid required path: {name}')
        if not (tree/name).is_file():
            raise SystemExit(f'Missing {name}')
    actual = inspect(tree)
    print(f'{sum(p.is_symlink() for p in tree.rglob("*"))} staged symlinks passed policy')
    if '--list' in sys.argv:
        print(*sorted(actual), sep='\n')
    else:
        known = set(Path(__file__).with_name('needed.txt').read_text().splitlines())
        if known != actual:
            raise SystemExit(f'Review changed ELF dependencies: added {actual-known}, removed {known-actual}')
        print(f'{len(actual)} reviewed direct ELF dependencies')
