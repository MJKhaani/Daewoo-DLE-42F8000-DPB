"""Offline checks for the initial MJK-OS KitKat system-only product."""
import argparse
import hashlib
import re
import struct
from pathlib import Path

from compare_stock import BASE, member, needed

DEVICE = Path('device/daewoo/sky6369')
MODULES = ['bin/tvosAddition', 'lib/libtvmanager.so', 'lib/libtvmanager_jni.so',
           'lib/hw/hwcomposer.edison.so', 'lib/hw/gralloc.edison.so',
           'lib/hw/audio.primary.edison.so']


def check(value, message):
    if not value:
        raise ValueError(message)


def imports(data):
    """Read strong undefined symbol names from a little-endian ARM ELF32."""
    check(data[:6] == b'\x7fELF\x01\x01' and data[18:20] == b'\x28\0', 'Expected ARM32')
    offset = struct.unpack_from('<I', data, 32)[0]
    step, count = struct.unpack_from('<HH', data, 46)
    sections = [struct.unpack_from('<10I', data, offset+i*step) for i in range(count)]
    table = next(s for s in sections if s[1] == 11)
    strings = sections[table[6]][4]
    for name, _, _, info, _, index in struct.iter_unpack('<IIIBBH', data[table[4]:table[4]+table[5]]):
        if index == 0 and info >> 4 == 1 and name:
            start = strings + name
            yield data[start:data.index(b'\0', start)].decode()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--system-image', type=Path, help='Check size of a future raw or sparse system.img')
    args = parser.parse_args()
    board = dict(re.findall(r'^(\w+) := (\S+)', (DEVICE/'BoardConfig.mk').read_text(), re.M))
    product = (DEVICE/'mjk_sky6369.mk').read_text()
    check('PRODUCT_DEVICE := sky6369' in product and 'ro.config.low_ram=true' in product, 'Product')
    check('mjk_sky6369-userdebug' in (DEVICE/'vendorsetup.sh').read_text(), 'Lunch target')
    check('$(LOCAL_DIR)/mjk_sky6369.mk' in (DEVICE/'AndroidProducts.mk').read_text(), 'Product registration')
    for flag in ['TARGET_NO_KERNEL', 'TARGET_NO_BOOTLOADER', 'TARGET_NO_RECOVERY']:
        check(board[flag] == 'true', flag)
    for partition in ['system', 'userdata', 'cache']:
        size = int(board['BOARD_' + partition.upper() + 'IMAGE_PARTITION_SIZE'])
        check((BASE/(partition+'.img')).stat().st_size == size, partition + ' size')
    for line in (BASE/'SHA256SUMS').read_text().splitlines():
        digest, name = line.split()
        if name in ('system.img', 'kernel.config'):
            with (BASE/name).open('rb') as f:
                check(hashlib.file_digest(f, 'sha256').hexdigest() == digest, name)
    system = BASE/'system.img'
    props = dict(line.split('=', 1) for line in member(system, 'build.prop').decode().splitlines()
                 if '=' in line and not line.startswith('#'))
    for key, prop in [('TARGET_CPU_ABI', 'ro.product.cpu.abi'), ('TARGET_CPU_ABI2', 'ro.product.cpu.abi2'),
                      ('TARGET_BOARD_PLATFORM', 'ro.board.platform')]:
        check(board[key] == props[prop], key)
    check('ro.sf.lcd_density=' + props['ro.sf.lcd_density'] in product, 'density')
    config = set((BASE/'kernel.config').read_text().splitlines())
    for name in ['CPU_V7', 'NEON', 'ANDROID_BINDER_IPC', 'ASHMEM']:
        check('CONFIG_' + name + '=y' in config, name)
    print('Product and backup checks passed')
    for name in ['SECURITY', 'SECURITY_SELINUX', 'EXT4_FS_SECURITY', 'AUDIT', 'ION']:
        if 'CONFIG_' + name + '=y' not in config:
            print('Review kernel support:', name)
    rows = []
    for path in MODULES:
        data = member(system, path)
        symbols = sorted(set(imports(data)))
        print(path, len(symbols), 'strong imports,', len(set(needed(data))), 'direct dependencies')
        rows.extend(path + '\t' + symbol for symbol in symbols)
    (BASE/'kitkat-imports.tsv').write_text('module\tsymbol\n' + '\n'.join(rows) + '\n')
    if args.system_image:
        image = args.system_image
        size = image.stat().st_size
        with image.open('rb') as f:
            header = f.read(28)
        check(len(header) == 28, 'Truncated image')
        if header[:4] == bytes.fromhex('3aff26ed'):
            block, count = struct.unpack_from('<II', header, 12)
            size = block * count
        check(0 < size <= int(board['BOARD_SYSTEMIMAGE_PARTITION_SIZE']), 'System image size')
        print('Expanded size within partition:', size, 'bytes. Size check only.')


if __name__ == '__main__':
    main()
