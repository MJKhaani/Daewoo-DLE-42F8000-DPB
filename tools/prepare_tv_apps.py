"""Build a local test bundle of separately licensed apps. No network or device access."""
import argparse
import hashlib
import re
import shutil
import subprocess
from pathlib import Path
from zipfile import ZipFile

# Filename, package ID, allowed version names, required manifest token.
# The LeanKeyboardF v1.0.0 source uses 6.1.35 unless the build overrides it.
APPS = {
    'Home': ('org.cosinus.launchertv', ('2.0.2',), 'android.intent.category.HOME'),
    'Files': ('com.amaze.filemanager', ('3.10',), 'android.intent.category.LEANBACK_LAUNCHER'),
    'Media': ('org.videolan.vlc', ('3.7.0',), 'android.intent.category.LEANBACK_LAUNCHER'),
    'Keyboard': ('com.EdS.LeanKeyboardF', ('1.0.0', '6.1.35'), 'android.view.InputMethod'),
}


def validate(role, badging, manifest, abis):
    package, versions, token = APPS[role]
    if f"package: name='{package}'" not in badging or not any(
            f"versionName='{version}'" in badging for version in versions):
        raise ValueError(f'{role}: unexpected package or version')
    sdk = re.search(r"sdkVersion:'(\d+)'", badging)
    if not sdk or int(sdk[1]) > 19 or token not in manifest:
        raise ValueError(f'{role}: check API 19 and manifest support')
    if abis and not abis.intersection({'armeabi', 'armeabi-v7a'}):
        raise ValueError(f'{role}: no ARM32 libraries')
    if role == 'Media' and 'armeabi-v7a' not in abis:
        raise ValueError('Media: choose the ARMv7 TV build')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('roles', nargs='*', help='Home Files Media Keyboard (default all)')
    roles = parser.parse_args().roles or list(APPS)
    if len(set(roles)) != len(roles) or not set(roles) <= APPS.keys():
        parser.error('Choose distinct roles from ' + ', '.join(APPS))
    folder = Path('backups/tv-apps')
    output = folder / 'checked'
    if output.exists():
        parser.error('Move the existing checked directory aside before rebuilding')
    files = []
    for role in roles:
        src = folder / (role + '.apk')
        subprocess.run(['apksigner', 'verify', '--min-sdk-version', '19', '--max-sdk-version',
                        '19', '--print-certs', str(src)], check=True)
        def dump(*args):
            return subprocess.check_output(['aapt', 'dump', *args], encoding='utf8')
        with ZipFile(src) as apk:
            if 'classes.dex' not in apk.namelist():
                raise ValueError(f'{role}: expected standalone APK')
            abis = {n.split('/')[1] for n in apk.namelist() if n.startswith('lib/') and n.endswith('.so')}
        validate(role, dump('badging', str(src)), dump('xmltree', str(src), 'AndroidManifest.xml'), abis)
        files.append(src)
    output.mkdir()
    with (output/'SHA256SUMS').open('w') as sums:
        for src in files:
            dest = output/src.name
            shutil.copyfile(src, dest)
            with dest.open('rb') as apk:
                print(hashlib.file_digest(apk, 'sha256').hexdigest(), dest.name, sep='  ', file=sums)
    print('Local app bundle:', output, 'Check signer identities before emulator testing.')


if __name__ == '__main__':
    main()
