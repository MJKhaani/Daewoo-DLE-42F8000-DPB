"""Read-only comparison for the V01.07.14 backup and matching MStar package.
Run from repository root with Python 3.11+ and 7-Zip on PATH.
"""
import io
import zipfile
import gzip
import hashlib
import struct
import subprocess
import tempfile
import zlib
from pathlib import Path

BASE = Path("backups/V01.07.14")
PACKAGE = "809ab8683caed8bbdedaae76045ab18b9f4a7e79cd833f6e911c8f7aee3c0e4d"


def ramdisk(image):
    magic, header, _, size, _, _, crc = struct.unpack_from(">7I", image)
    payload = image[64:64 + size]
    if (magic != 0x27051956 or len(payload) != size or zlib.crc32(payload) != crc
            or zlib.crc32(image[:4] + bytes(4) + image[8:64]) != header):
        raise ValueError("Invalid uImage")
    k, r, end = struct.unpack_from(">3I", payload)
    start = 12 + ((k + 3) & ~3)
    if end or start + r != size:
        raise ValueError("Unexpected multi-image layout")
    data = gzip.decompress(payload[start:])
    files = {}
    pos = 0
    while data[pos:pos + 6] == b"070701":
        fields = [int(data[i:i+8], 16) for i in range(pos+6, pos+110, 8)]
        _, mode, uid, gid, _, _, length, *rest = fields
        pos += 110
        name = data[pos:pos + rest[-2] - 1].decode()
        if name == "TRAILER!!!":
            return payload[12:12+k], files
        pos = (pos + rest[-2] + 3) & ~3
        files[name] = (mode, uid, gid, data[pos:pos+length])
        pos = (pos + length + 3) & ~3
    raise ValueError("Incomplete newc archive")


def member(image, path):
    data = subprocess.check_output(["7z", "x", "-so", str(image), path])
    if not data:
        raise ValueError(f"Missing or empty {path}")
    return data


def needed(elf):
    # Section links identify the dynamic string table on these ARM ELF32 files.
    if elf[:6] != b"\x7fELF\x01\x01":
        raise ValueError("Expected little-endian ELF32")
    offset = struct.unpack_from("<I", elf, 32)[0]
    step, count = struct.unpack_from("<HH", elf, 46)
    sections = [struct.unpack_from("<10I", elf, offset+i*step) for i in range(count)]
    dynamic = next(s for s in sections if s[1] == 6)
    strings = sections[dynamic[6]][4]
    for tag, value in struct.iter_unpack("<II", elf[dynamic[4]:dynamic[4]+dynamic[5]]):
        if tag == 1:
            yield elf[strings+value:elf.index(b"\0", strings+value)].decode()


def describe(a, b):
    if a == b:
        return 'same'
    if a.startswith(b'\x7fELF') and b.startswith(b'\x7fELF'):
        def sections(data):
            offset = struct.unpack_from("<I", data, 32)[0]
            step, count, index = struct.unpack_from("<HHH", data, 46)
            headers = [struct.unpack_from("<10I", data, offset+i*step) for i in range(count)]
            names = headers[index][4]
            return {data[names+s[0]:data.index(b"\0", names+s[0])].decode(): data[s[4]:s[4]+s[5]]
                    for s in headers if s[1] != 8}
        x, y = sections(a), sections(b)
        diff = sorted(k for k in x.keys() | y.keys() if x.get(k) != y.get(k))
        return f'ELF sections differing: {diff}'
    if a.startswith(b'PK') and b.startswith(b'PK'):
        with zipfile.ZipFile(io.BytesIO(a)) as x, zipfile.ZipFile(io.BytesIO(b)) as y:
            return 'classes.dex same: ' + str(x.read('classes.dex') == y.read('classes.dex'))
    if b'ro.build.' in a:
        keys = (b'ro.build.skyversion=', b'ro.build.Softnumber=', b'ro.build.version.skysvn=', b'ro.build.date=')
        return 'backup then package: ' + str([[v for v in data.splitlines() if v.startswith(keys)]
                                            for data in (a, b)])
    return 'different'


def embedded_config(kernel):
    start = kernel.index(b"\x1f\x8b\x08")
    raw = zlib.decompress(kernel[start:], 31)
    config = raw.index(b"IKCFG_ST") + 8
    return zlib.decompress(raw[config:], 31)


def compare(f, tmp):
    for line in (BASE / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split()
        if name in {"boot.img", "recovery.img", "system.img", "tvservice.img", "kernel.config",
                    "boot0.img", "boot1.img", "prefix.img"}:
            with (BASE / name).open("rb") as image:
                if hashlib.file_digest(image, "sha256").hexdigest() != expected:
                    raise ValueError(f"Checksum mismatch: {name}")
    first = (BASE / "boot0.img").read_bytes()
    print("boot0 == boot1 == prefix start:", first == (BASE / "boot1.img").read_bytes()
          == (BASE / "prefix.img").read_bytes()[:len(first)])
    config = (BASE / "kernel.config").read_bytes()
    for name, offset, size in [('boot', 0x804000, 0x39e1d2), ('recovery', 0x4000, 0x62d37a)]:
        f.seek(offset)
        kernel, vendor = ramdisk(f.read(size))
        live_kernel, live = ramdisk((BASE / (name + '.img')).read_bytes())
        print(name, "both embedded configs match:", embedded_config(kernel) == config == embedded_config(live_kernel))
        changed = sorted(p for p in live.keys() | vendor.keys() if live.get(p) != vendor.get(p))
        print(name, "same kernel:", kernel == live_kernel, "entries:", len(live), len(vendor),
              "different paths/content/mode/uid/gid:", changed)
        for path in changed:
            if path in live and path in vendor:
                print(path, describe(live[path][-1], vendor[path][-1]))
    for name, offset, mib, paths in [
        ('system', 0xc04000, 600, ['build.prop', 'bin/tvosAddition', 'lib/libtvmanager.so',
                                 'lib/libtvmanager_jni.so', 'lib/hw/hwcomposer.edison.so',
                                 'lib/hw/gralloc.edison.so', 'lib/hw/audio.primary.edison.so',
                                 'lib/modules/mali.ko', 'framework/framework.jar']),
        ('tvservice', 0x26e24000, 60, ['applications/bin/tvos', 'config/sys.ini',
             'config/model/Customer_1.ini', 'config/board.ini',
             'config/panel/FullHD_CMO216_H1L01.ini', 'mslib/preloadable_libiconv.so'])]:
        f.seek(offset)
        image = tmp / (name + '.img')
        with image.open('wb') as out:
            for _ in range(mib):
                out.write(f.read(1 << 20))
        for path in paths:
            live = member(BASE / image.name, path)
            print(name, path, describe(live, member(image, path)))
            if live.startswith(b'\x7fELF') and not path.endswith('.ko'):
                print('  NEEDED', *needed(live))


if __name__ == "__main__":
    package, = Path("backups").rglob("MstarUpgrade.bin")
    with package.open('rb') as src, tempfile.TemporaryDirectory(dir="backups") as folder:
        if hashlib.file_digest(src, "sha256").hexdigest() != PACKAGE:
            raise ValueError("Unknown package, offsets may differ")
        compare(src, Path(folder))
