"""Exercise the fallback paths without downloading a ROM."""
import tempfile
import unittest
from pathlib import Path

from native_cache import DEVICE, GYP, LIB, configure, key, store


class NativeCache(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.src = Path(tmp.name)
        self.cache = self.src / 'cache'
        self.main = self.src / 'build/core/main.mk'
        for path in (self.main, self.src/GYP, self.src/LIB):
            path.parent.mkdir(parents=True)
        self.main.write_text('  product_MODULES := $(PRODUCTS.$(INTERNAL_PRODUCT).PRODUCT_PACKAGES)\n')
        (self.src/GYP).write_text('LOCAL_MODULE := libwebviewchromium\ngyp_intermediate_dir := x\n'
                                  'LOCAL_SHARED_LIBRARIES := liblog\n\ninclude $(BUILD_SHARED_LIBRARY)\n')
        data = bytearray(52)
        data[:6] = b'\x7fELF\x01\x01'
        data[16:20] = b'\x03\0\x28\0'
        (self.src/LIB).write_bytes(data)

    def test_cold_then_warm(self):
        self.assertFalse(configure(self.src, self.cache, 'abc'))
        store(self.src, self.cache, 'abc')
        self.assertTrue(configure(self.src, self.cache, 'abc'))
        recipe = (self.src/GYP).read_text()
        self.assertIn('BUILD_PREBUILT', recipe)
        self.assertIn('liblog', recipe)
        self.assertNotIn('BUILD_SHARED_LIBRARY', recipe)
        self.assertEqual(self.main.read_text().count('trim.mk'), 1)

    def test_reject_mismatch(self):
        store(self.src, self.cache, 'abc')
        self.assertFalse(configure(self.src, self.cache, 'other'))
        with (self.cache/LIB.name).open('ab') as f:
            f.write(b'corrupt')
        self.assertFalse(configure(self.src, self.cache, 'abc'))
        self.assertIn('BUILD_SHARED_LIBRARY', (self.src/GYP).read_text())
        (self.src/LIB).write_bytes(bytes(52))
        with self.assertRaises(ValueError):
            store(self.src, self.cache, 'abc')

    def test_key(self):
        before = key(self.src, b'manifest', b'tools')
        self.assertNotEqual(before, key(self.src, b'new', b'tools'))
        self.assertNotEqual(before, key(self.src, b'manifest', b'new'))
        (self.src/DEVICE).mkdir(parents=True)
        (self.src/DEVICE/'BoardConfig.mk').write_text('new')
        self.assertNotEqual(before, key(self.src, b'manifest', b'tools'))


if __name__ == '__main__':
    unittest.main()
