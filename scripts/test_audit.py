import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import audit


class LinkPolicy(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.target = self.root / 'lib.so.1'
        self.target.touch(mode=0o644)
        self.link = self.root / 'lib.so'
        self.link.symlink_to(self.target.name)

    def test_unknown(self):
        with self.assertRaisesRegex(SystemExit, 'Unreviewed'):
            audit.inspect(self.root)

    @patch.dict(audit.REVIEWED_LINKS, {'lib.so': 'lib.so.1'})
    def test_reviewed(self):
        self.assertEqual(audit.inspect(self.root), set())
        self.target.chmod(0o666)
        with self.assertRaisesRegex(SystemExit, 'permissions'):
            audit.inspect(self.root)

    @patch.dict(audit.REVIEWED_LINKS, {'lib.so': 'lib.so.2'})
    def test_changed(self):
        with self.assertRaisesRegex(SystemExit, 'Unreviewed'):
            audit.inspect(self.root)

    def test_invalid(self):
        for target in ('missing', '../outside', '/etc/passwd'):
            self.link.unlink()
            self.link.symlink_to(target)
            with patch.dict(audit.REVIEWED_LINKS, {'lib.so': target}):
                with self.assertRaisesRegex(SystemExit, 'target'):
                    audit.inspect(self.root)
