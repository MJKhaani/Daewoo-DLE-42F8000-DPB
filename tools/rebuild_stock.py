"""Reconstruct the two stock V01.07.14 partitions offline, requiring exact equality."""
import argparse
import ctypes
import gzip
import hashlib
from pathlib import Path
import struct
import zlib

from compare_stock import BASE, ramdisk


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rebuild_newc(data):
    """Serialize newc records in original order without creating filesystem entries."""
    out = bytearray()
    pos = 0
    while True:
        require(data[pos:pos+6] == b'070701', 'Expected newc record')
        fields = [int(data[i:i+8], 16) for i in range(pos+6, pos+110, 8)]
        pos += 110
        name = data[pos:pos+fields[11]]
        require(name.endswith(b'\0'), 'Invalid name')
        pos = (pos + len(name) + 3) & ~3
        body = data[pos:pos+fields[6]]
        pos = (pos + len(body) + 3) & ~3
        fields[6], fields[11] = len(body), len(name)
        out.extend(b'070701' + b''.join(b'%08x' % value for value in fields))
        for item in (name, body):
            out.extend(item)
            out.extend(bytes(-len(out) % 4))
        if name == b'TRAILER!!!\0':
            break
    out.extend(bytes(-len(out) % 256))
    require(out == data, 'CPIO round trip failed')
    return bytes(out)


def compress(data, library):
    if library is None:
        stream = zlib.compress(data, 6)
    else:
        # Use only a trusted local classic zlib, never a library from firmware.
        lib = ctypes.CDLL(str(library.resolve(strict=True)))
        size = ctypes.c_ulong(len(data) * 2)
        buf = ctypes.create_string_buffer(size.value)
        fn = lib.compress2
        fn.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong),
                       ctypes.c_char_p, ctypes.c_ulong, ctypes.c_int]
        require(fn(buf, ctypes.byref(size), data, len(data), 6) == 0, 'compress2 failed')
        stream = buf.raw[:size.value]
    # Strip the zlib wrapper and emit the observed zero-time Unix gzip framing.
    return (bytes.fromhex('1f8b0800000000000003') + stream[2:-4]
            + struct.pack('<II', zlib.crc32(data), len(data)))


def reconstruct(original, library):
    kernel, _ = ramdisk(original)  # validate stock CRCs and multi-image layout
    _, _, timestamp, size, load, entry, _, flags, name = struct.unpack_from('>8I32s', original)
    start = 76 + ((len(kernel) + 3) & ~3)
    end = 64 + size
    archive = rebuild_newc(gzip.decompress(original[start:end]))
    compressed = compress(archive, library)
    require(compressed == original[start:end],
            'Compression differs. Use --zlib with a trusted classic zlib library.')
    payload = (struct.pack('>3I', len(kernel), len(compressed), 0) + kernel
               + bytes(-len(kernel) % 4) + compressed)
    header = bytearray(struct.pack('>8I32s', 0x27051956, 0, timestamp, len(payload),
                                   load, entry, zlib.crc32(payload), flags, name))
    struct.pack_into('>I', header, 4, zlib.crc32(header))
    result = bytes(header) + payload + original[end:]
    require(result == original, 'Partition mismatch')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--zlib', type=Path, help='Trusted classic zlib shared library')
    parser.add_argument('--save', action='store_true', help='Create new verified copies under backups/')
    args = parser.parse_args()
    hashes = {name: digest for digest, name in
              (line.split() for line in (BASE/'SHA256SUMS').read_text().splitlines())}
    images = {}
    for name in ('boot.img', 'recovery.img'):
        stock = (BASE/name).read_bytes()
        require(hashlib.sha256(stock).hexdigest() == hashes[name], 'Backup hash mismatch')
        images[name] = reconstruct(stock, args.zlib)
        print(name, len(stock), 'bytes identical', hashes[name])
    if args.save:
        folder = Path('backups/stock-roundtrip')
        folder.mkdir(exist_ok=False)
        for name, image in images.items():
            with (folder/name).open('xb') as output:
                output.write(image)


if __name__ == '__main__':
    main()
