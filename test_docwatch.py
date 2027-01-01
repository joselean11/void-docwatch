from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from docwatch import audit


class DocTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / 'docs').mkdir()
        (self.root / 'docs/My Guide.md').touch()

    def scan(self, text):
        (self.root / 'README.md').write_text(text)
        return list(audit(self.root))

    def test_move(self):
        self.assertEqual(self.scan('Title\n[go](old/My%20Guide.md#intro)'),
                         [dict(file='README.md', line=2, missing='old/My Guide.md',
                               suggestion='docs/My Guide.md')])

    def test_valid(self):
        self.assertFalse(self.scan('[go](<docs/My Guide.md>) [dir](docs/) [top](#a)'))

    def test_skip(self):
        self.assertFalse(self.scan('[x](https://example.org) `[a](b)`\n~~~\n[x](y)\n~~~'))

    def test_ambiguous(self):
        (self.root / 'My Guide.md').touch()
        self.assertIsNone(self.scan('![x](<old/My Guide.md>)')[0]['suggestion'])

    def test_nested(self):
        (self.root / 'docs/index.md').write_text('[home](../README.md) ![logo](logo.png)')
        self.assertEqual([p['missing'] for p in self.scan('')], ['logo.png'])

    def test_symlink(self):
        (self.root / 'mirror').symlink_to(self.root / 'docs')
        self.assertEqual(len(self.scan('[link](mirror/)')), 1)
