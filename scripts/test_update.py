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

if __name__ == '__main__':
    unittest.main()
