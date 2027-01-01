"""Synthetic packaging tests. No firmware or private backups required."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from package_image import package


class Packaging(unittest.TestCase):
    def test_image_checks(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'manifest.xml').write_text('<manifest/>')
            src = root/'source.img'
            src.write_bytes(bytes(4096))
            with self.assertRaises(ValueError):
                package(src, root, 'test', 'test')
            with src.open('r+b') as f:
                f.seek(1080)
                f.write(b'\x53\xef')
            package(src, root, 'test', 'test')
            self.assertEqual((root/'system.img').read_bytes(), src.read_bytes())
            self.assertEqual(len((root/'SHA256SUMS').read_text().splitlines()), 4)
            (root/'TV-APPS.txt').write_text('Example app licenses')
            package(src, root, 'test', 'test')
            self.assertIn('  TV-APPS.txt', (root/'SHA256SUMS').read_text())
            with src.open('r+b') as f:
                f.truncate(629145601)
            with self.assertRaises(ValueError):
                package(src, root, 'test', 'test')


if __name__ == '__main__':
    unittest.main()
