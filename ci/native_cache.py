"""Select an exact-input KitKat WebView native library on the Linux build host."""
import hashlib
import os
import subprocess
import sys
from pathlib import Path

DEVICE = Path('device/daewoo/sky6369')
GYP = Path('external/chromium_org/android_webview/libwebviewchromium.target.linux-arm.mk')
LIB = Path('out/target/product/sky6369/system/lib/libwebviewchromium.so')


def key(root, manifest, packages):
    digest = hashlib.sha256()
    for data in (manifest, packages):
        digest.update(hashlib.sha256(data).digest())
    for folder in (root / DEVICE, root / 'ci'):
        for path in sorted(folder.rglob('*')):
            if path.is_file() and '__pycache__' not in path.parts:
                digest.update(path.relative_to(root).as_posix().encode() + b'\0')
                digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def is_arm_so(data):
    # ELF32 little-endian, ET_DYN, EM_ARM.
    return len(data) >= 52 and data[:6] == b'\x7fELF\x01\x01' and data[16:20] == b'\x03\0\x28\0'


def configure(src, cache, fingerprint):
    main = src / 'build/core/main.mk'
    marker = '  product_MODULES := $(PRODUCTS.$(INTERNAL_PRODUCT).PRODUCT_PACKAGES)'
    hook = '  include device/daewoo/sky6369/trim.mk'
    text = main.read_text()
    if text.count(marker) != 1:
        raise ValueError('Unexpected KitKat package selection')
    if hook not in text:
        main.write_text(text.replace(marker, marker + '\n' + hook))
    lib = cache / LIB.name
    stamp = cache / 'webview.sha256'
    if not lib.is_file() or not stamp.is_file():
        return False
    data = lib.read_bytes()
    if not is_arm_so(data) or stamp.read_bytes().split() != [fingerprint.encode(), hashlib.sha256(data).hexdigest().encode()]:
        return False
    recipe = src / GYP
    original = recipe.read_text()
    if not all(token in original for token in ('LOCAL_MODULE := libwebviewchromium\n',
                                               'gyp_intermediate_dir :=', 'LOCAL_SHARED_LIBRARIES :=')):
        raise ValueError('Unexpected Chromium target')
    # Retain the declared Android library dependencies. Java, locales and pak
    # files continue to use their original rules from the pinned source tree.
    shared = original.split('LOCAL_SHARED_LIBRARIES :=', 1)[1].split('\n\n', 1)[0]
    recipe.write_text(original.split('gyp_intermediate_dir :=', 1)[0] +
                      'LOCAL_SHARED_LIBRARIES :=' + shared +
                      '\nLOCAL_PREBUILT_MODULE_FILE := /reuse/libwebviewchromium.so\n'
                      'include $(BUILD_PREBUILT)\n')
    return True


def store(src, cache, fingerprint):
    data = (src / LIB).read_bytes()
    if not is_arm_so(data):
        raise ValueError('Expected ARM WebView shared library')
    cache.mkdir(exist_ok=True, parents=True)
    (cache / LIB.name).write_bytes(data)
    (cache / 'webview.sha256').write_text(fingerprint + ' ' + hashlib.sha256(data).hexdigest() + '\n')


if __name__ == '__main__':
    src = Path(os.environ['AOSP'])
    work = Path(os.environ['RUNNER_TEMP'])
    cache = work / 'webview'
    if sys.argv[1] == 'key':
        packages = subprocess.check_output(['docker', 'run', '--rm', '--network', 'none',
                                            'mjk-kitkat', 'dpkg-query', '-W'])
        print(key(Path.cwd(), (work/'results/manifest.xml').read_bytes(), packages))
    elif sys.argv[1] == 'prepare':
        cache.mkdir(exist_ok=True)
        hit = configure(src, cache, sys.argv[2])
        print('WebView native library:', 'reusing verified prebuilt' if hit else 'building from source')
    elif sys.argv[1] == 'save':
        store(src, cache, sys.argv[2])
    else:
        raise SystemExit('Expected key, prepare or save')
