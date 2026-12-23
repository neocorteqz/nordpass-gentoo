"""Offline updater tests. No access to real package files."""
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import update

class Candidate(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.pkg = Path(temp.name)
        swap = patch.object(update, 'pkg', self.pkg)
        swap.start()
        self.addCleanup(swap.stop)
        self.prev = self.pkg/'nordpass-bin-1.0.0.ebuild'
        self.prev.write_text(f'{update.api}/api/v1/snaps/download/{update.snap_id}_1.snap -> nordpass-1.snap\nnordpass-1.snap')
        self.manifest = self.pkg/'Manifest'
        self.manifest.write_text('DIST nordpass-1.snap original\n')
        self.file = self.pkg/'sample'
        self.file.write_bytes(b'abc')
        self.entry = dict(version='1.0.1', revision=2, download={
            'size': 3, 'sha3-384': hashlib.sha3_384(b'abc').hexdigest()})

    def test_candidate(self):
        update.prepare(self.entry, self.prev, 1, self.file)
        self.assertEqual((self.pkg/'nordpass-bin-1.0.1.ebuild').read_text().count('nordpass-2.snap'), 2)
        self.assertIn(hashlib.sha512(b'abc').hexdigest(), self.manifest.read_text())
        self.assertIn('original', self.manifest.read_text())
        with self.assertRaises(ValueError):
            update.prepare(self.entry, self.prev, 1, self.file)

    def test_reject(self):
        for bad in [dict(version='0.9.0'), dict(revision=1), dict(version='1.0.0'),
                    dict(download={'size':3,'sha3-384':'wrong'}), dict(download={'size':4})]:
            with self.assertRaises(ValueError):
                update.prepare(dict(self.entry, **bad), self.prev, 1, self.file)
        self.assertEqual(list(self.pkg.glob('*.ebuild')), [self.prev])
        self.assertEqual(self.manifest.read_text(), 'DIST nordpass-1.snap original\n')

    def test_manifest_rollback(self):
        orig_write_text = Path.write_text
        def fail_manifest(path, *args, **kwargs):
            if path == self.manifest:
                raise OSError('disk full')
            return orig_write_text(path, *args, **kwargs)
        with patch.object(Path, 'write_text', new=fail_manifest):
            with self.assertRaises(OSError):
                update.prepare(self.entry, self.prev, 1, self.file)
        self.assertEqual(list(self.pkg.glob('*.ebuild')), [self.prev])
        self.assertEqual(self.manifest.read_text(), 'DIST nordpass-1.snap original\n')

    def test_check_prefers_highest_gentoo_revision(self):
        rev1 = self.pkg / 'nordpass-bin-1.0.0-r1.ebuild'
        rev1.write_text(self.prev.read_text())
        payload = {
            'snap-id': update.snap_id,
            'channel-map': [{
                'channel': {'name': 'stable', 'architecture': 'amd64'},
                'version': '1.0.0',
                'revision': 1,
                'download': self.entry['download'],
            }],
        }
        import json
        with patch.object(update.subprocess, 'check_output', return_value=json.dumps(payload).encode()):
            _, prev, old = update.check()
        self.assertEqual(old, 1)
        self.assertEqual(prev, rev1)

if __name__ == '__main__':
    unittest.main()
