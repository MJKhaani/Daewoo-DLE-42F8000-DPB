"""Check a raw KitKat system image and create the public CI artifact bundle."""
import hashlib
import json
import os
import re
import shutil
from pathlib import Path


def package(image, output, sha, tag):
    board = Path('device/daewoo/sky6369/BoardConfig.mk').read_text()
    limit = int(re.search(r'^BOARD_SYSTEMIMAGE_PARTITION_SIZE := (\d+)$', board, re.M)[1])
    size = image.stat().st_size
    with image.open('rb') as src:
        src.seek(1080)
        if src.read(2) != b'\x53\xef' or not 0 < size <= limit:
            raise ValueError('Expected a raw ext4 image within the system partition')
    shutil.copyfile(image, output/'system.img')
    info = dict(commit=sha, aosp=tag, product='mjk_sky6369-userdebug', size=size, partition=limit)
    (output/'build-info.json').write_text(json.dumps(info, indent=2) + '\n')
    (output/'compatibility-report.txt').write_text(
        f'Raw ext4 signature present. Size {size} of {limit} bytes.\n'
        'Engineering build only. Vendor ABI, boot and TV functions untested. Do not flash.\n')
    with (output/'SHA256SUMS').open('w') as out:
        files = ['system.img', 'manifest.xml', 'build-info.json', 'compatibility-report.txt']
        if (output/'TV-APPS.txt').is_file():
            files.append('TV-APPS.txt')
        for name in files:
            with (output/name).open('rb') as f:
                print(hashlib.file_digest(f, 'sha256').hexdigest(), name, sep='  ', file=out)


if __name__ == '__main__':
    package(Path(os.environ['RUNNER_TEMP'])/'with-apps.img',
            Path(os.environ['RUNNER_TEMP'])/'results', os.environ['GITHUB_SHA'], os.environ['ANDROID_TAG'])
