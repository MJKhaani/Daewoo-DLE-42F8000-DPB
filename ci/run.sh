#!/bin/bash
set -euo pipefail
root=$PWD
mkdir -p "$RUNNER_TEMP/ccache"
# Keep the checkout reusable for incremental Linux builds. Restore both
# generated-rule edits even if make fails.
gyp="$AOSP/external/chromium_org/android_webview/libwebviewchromium.target.linux-arm.mk"
main="$AOSP/build/core/main.mk"
cp -p "$gyp" "$RUNNER_TEMP/mjk-gyp.mk"
cp -p "$main" "$RUNNER_TEMP/mjk-main.mk"
restore_rules() {
  cp -p "$RUNNER_TEMP/mjk-gyp.mk" "$gyp"
  cp -p "$RUNNER_TEMP/mjk-main.mk" "$main"
}
trap restore_rules EXIT
python3 ci/native_cache.py prepare "${1:?expected cache key}"
cd "$AOSP"
docker run --rm --network none --user "$(id -u):$(id -g)" \
  -v "$RUNNER_TEMP/ccache:/ccache" -v "$RUNNER_TEMP/webview:/reuse:ro" \
  -v "$AOSP:/src" -v "$root/ci:/ci:ro" mjk-kitkat bash /ci/build.sh

# Catch unexpected dependencies that silently reintroduce an excluded app.
python3 - "$root" <<'PY'
import sys
from pathlib import Path
trim = (Path(sys.argv[1])/'device/daewoo/sky6369/trim.mk').read_text()
omit = set(trim.split(':=', 1)[1].split('product_MODULES', 1)[0].replace(chr(92), '').split())
installed = {p.stem for p in Path('out/target/product/sky6369/system').rglob('*.apk')}
if not installed or installed & omit:
    raise SystemExit(f'Check system app selection: {sorted(installed & omit)}')
print(f'Checked {len(installed)} APK names, {len(omit)} exclusions')
PY
