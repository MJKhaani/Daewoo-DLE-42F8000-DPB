"""Assemble a new offline KitKat test image. Never mount or write a device."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import urllib.request
import zipfile

APPS = [
    ('Home', 'LauncherTV', 'alescdb/LauncherTV/v2.0.2',
     'https://github.com/alescdb/LauncherTV/releases/download/v2.0.2/LauncherTV-2.0.2.apk',
     '663bd8990ee1b700df4e21c56173d9c43e492295f0425ac341a8b1a9bc2f49c4'),
    ('Files', 'Amaze', 'TeamAmaze/AmazeFileManager/v3.10',
     'https://github.com/TeamAmaze/AmazeFileManager/releases/download/v3.10/app-fdroid-release.apk',
     'aa8512fc3e02f0585dc435628e3d5fdc7af306adae4130155c801fcba4f07639'),
    ('Media', 'VLC', 'videolan/vlc-android/3.7.0',
     'https://download.videolan.org/pub/videolan/vlc-android/3.7.0/VLC-Android-3.7.0-armeabi-v7a.apk',
     '68c4af175db2895b6045209ae01853c28b0fbb230c363bafc358c18de0cc88be'),
    ('Keyboard', 'LeanKeyboardF', 'LeanKeyboardF/LeanKeyboardF/v1.0.0',
     'https://github.com/LeanKeyboardF/LeanKeyboardF/releases/download/v1.0.0/LeanKeyboardF_EN%2BFA_v1.0.0_r.apk',
     '9ff4b8ae8bb7df419ae29946dc382a64849ea732ecb69ec003f5b70ac7b44313'),
]
LICENSES = {
    'alescdb/LauncherTV/v2.0.2/LICENSE': 'b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1',
    'alescdb/LauncherTV/v2.0.2/NOTICE': '3ed041331b956ca96c3fd3f88d0ffca057536f635ec2da9d4bd33fb3bd882d35',
    'LeanKeyboardF/LeanKeyboardF/v1.0.0/LICENSE': '88520d4409db00e834b38e7a95e51024b7883883926dee692463f68cadbfcc59',
    'TeamAmaze/AmazeFileManager/v3.10/LICENSE.txt': 'c53a65c2fd561c87eaabf1072ef5dcab8653042bc15308465f52413585eb6271',
    'videolan/vlc-android/3.7.0/COPYING': '0d8fa19bd4147073a3924f230f68345c21651400d620d63234ad3bcb7eb2f688',
    'videolan/vlc/3.0.x/COPYING.LIB': 'dc626520dcd53a22f727af3ee42c770e56c97a64fe3adb063799d8ab032fe551',
}
STOCK = ('Skyworth', 'SkySetting', 'StandardServices', 'TvProvider')


def fetch(path, url, expected):
    if path.is_file():
        data = path.read_bytes()
    else:
        for attempt in range(3):
            try:
                with urllib.request.urlopen(url, timeout=120) as response:
                    data = response.read()
                break
            except OSError:
                if attempt == 2:
                    raise
                time.sleep(3)
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f'Unexpected bytes for {path.name}')
    if not path.exists():
        path.write_bytes(data)
    return data


def public_files(cache):
    cache.mkdir(parents=True, exist_ok=True)
    items = {}
    notices = ['TV test apps. Unmodified upstream APKs. Source and build instructions:']
    for role, name, project, url, digest in APPS:
        path = cache / (role + '.apk')
        items['app/' + name + '.apk'] = fetch(path, url, digest)
        repo, tag = project.rsplit('/', 1)
        notices.append(f'{name}: https://github.com/{repo}/tree/{tag}\n{url}\nSHA256 {digest}')
        with zipfile.ZipFile(path) as apk:
            for entry in apk.namelist():
                if entry.startswith('lib/armeabi-v7a/') and entry.endswith('.so'):
                    target = 'lib/' + entry.split('/')[-1]
                    if target in items:
                        raise ValueError('Duplicate native library')
                    items[target] = apk.read(entry)
    for part, digest in LICENSES.items():
        data = fetch(cache / part.replace('/', '_'), 'https://raw.githubusercontent.com/' + part, digest)
        notices.extend((part, data.decode()))
    items['etc/TV-APPS.txt'] = '\n\n'.join(notices).encode()
    return items


def stock_files():
    from compare_stock import BASE, member
    image = BASE / 'system.img'
    items = {'app/' + name + '.apk': member(image, 'app/' + name + '.apk') for name in STOCK}
    for path in ('framework/com.mstar.android.jar', 'bin/tvosAddition',
                 'lib/modules/rc-keymap-tv.ko', 'lib/modules/mdrv-ir.ko'):
        items[path] = member(image, path)
    # Include TV-specific clients only. Never overwrite KitKat core libraries.
    for stem in ('tv', 'audio', 'cec', 'channel', 'database', 'epg', 'picture', 'timer',
                 'parentalcontrol', 'subtitle', 'pip', 'mhl', 'threedimension', 'ci', 'ca'):
        for suffix in ('', '_jni'):
            path = 'lib/lib' + stem + 'manager' + suffix + '.so'
            items[path] = member(image, path)
    for lib in ('resmanager', 'scanmanagerimpl', 'scanmanagerimpl_jni'):
        path = 'lib/lib' + lib + '.so'
        items[path] = member(image, path)
    return items


def assemble(source, dest, items):
    if not source.is_file() or source.stat().st_size != 600 * 1024**2:
        raise ValueError('Expected a regular 600 MiB KitKat system image')
    if dest.exists() or dest.is_symlink():
        raise FileExistsError(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        work = Path(tmp)
        image = work / 'test.img'
        shutil.copyfile(source, image)
        commands = []
        if 'lib/modules/mdrv-ir.ko' in items:
            commands.extend(['cd /lib', 'mkdir modules', 'set_inode_field modules mode 040755',
                             'set_inode_field modules uid 0', 'set_inode_field modules gid 0'])
        for i, (name, data) in enumerate(items.items()):
            (work / f'in{i}').write_bytes(data)
            directory, filename = name.rsplit('/', 1)
            mode = '0100755' if directory == 'bin' else '0100644'
            commands += [f'cd /{directory}', f'write in{i} {filename}', f'set_inode_field /{name} mode {mode}',
                         f'set_inode_field /{name} uid 0', f'set_inode_field /{name} gid 0',
                         f'dump /{name} out{i}']
        (work / 'commands').write_bytes(('\n'.join(commands)+'\n').encode())
        subprocess.run(['debugfs', '-w', '-f', 'commands', 'test.img'], cwd=work, check=True,
                       stdout=subprocess.DEVNULL)
        for i, (name, data) in enumerate(items.items()):
            if (work / f'out{i}').read_bytes() != data:
                raise ValueError('Conflict or incomplete write: ' + name)
        subprocess.run(['e2fsck', '-fn', 'test.img'], cwd=work, check=True)
        image.rename(dest)
        print(f'Verified {len(items)} files in {dest}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--cache', type=Path, default=Path('backups/tv-apps'))
    parser.add_argument('--stock-only', action='store_true', help='Add private stock files to an app-enabled image')
    args = parser.parse_args()
    if args.stock_only:
        if os.environ.get('GITHUB_ACTIONS') or Path('backups').resolve() not in args.output.resolve().parents:
            parser.error('Private profile requires local output under backups/')
        items = stock_files()
    else:
        items = public_files(args.cache)
    assemble(args.source, args.output, items)


if __name__ == '__main__':
    main()
