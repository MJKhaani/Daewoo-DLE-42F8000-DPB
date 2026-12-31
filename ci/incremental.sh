#!/bin/bash
# Dedicated Linux workspace. Keep the checkout and make output across invocations.
set -euo pipefail
state=${MJK_STATE:?Set MJK_STATE to a dedicated absolute Linux directory}
[[ "$state" = /* && "$state" != / && "$state" != *" "* ]] || exit 2
export RUNNER_TEMP="$state" AOSP="$state/aosp" ANDROID_TAG=android-4.4.4_r1
mkdir -p "$state"
exec 9>"$state/build.lock"
flock -n 9 || { echo "Workspace busy" >&2; exit 1; }
export GIT_CONFIG_GLOBAL="$state/gitconfig"
bash ci/sync.sh
key=$(python3 ci/native_cache.py key)
if [[ -d "$AOSP/out" && "$(cat "$state/inputs" 2>/dev/null || true)" != "$key" ]]; then
  echo "Build inputs changed. Use a fresh MJK_STATE or move the previous aosp/out aside." >&2
  exit 1
fi
echo "$key" > "$state/inputs"
bash ci/run.sh "$key"
bash ci/check_ext4.sh
python3 ci/native_cache.py save "$key"
