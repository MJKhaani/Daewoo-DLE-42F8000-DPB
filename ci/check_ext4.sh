#!/bin/bash
set -euo pipefail
image="${AOSP:?}/out/target/product/sky6369/system.img"
[[ -f "$image" && ! -L "$image" ]] || exit 1

# Only preen the fresh build output. KitKat may leave bitmap padding unset.
status=0
e2fsck -fp "$image" || status=$?
case "$status" in
  0) ;;
  1) echo "e2fsck corrected filesystem errors" ;;
  *) echo "e2fsck repair failed (status $status)" >&2; exit "$status" ;;
esac
# Require a clean, independent read-only pass before computing checksums.
e2fsck -fn "$image"
