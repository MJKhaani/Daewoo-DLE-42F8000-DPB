#!/bin/bash
set -euo pipefail
root=$PWD
mkdir -p "$AOSP" "$RUNNER_TEMP/results"
docker build -t mjk-kitkat ci
cd "$AOSP"
export GIT_CONFIG_GLOBAL="$RUNNER_TEMP/gitconfig"
git config --global user.name 'MJK-OS CI'
git config --global user.email 'mjk-os-ci@users.noreply.github.com'
repo init --repo-rev=v2.54 -u https://android.googlesource.com/platform/manifest \
  -b "refs/tags/$ANDROID_TAG" --depth=1 --no-clone-bundle
repo sync -c -j4 --no-tags --no-clone-bundle --retry-fetches=3
repo manifest -r -o "$RUNNER_TEMP/results/manifest.xml"
mkdir -p device/daewoo/sky6369
rsync -a --checksum "$root/device/daewoo/sky6369/" device/daewoo/sky6369/
df -h .
