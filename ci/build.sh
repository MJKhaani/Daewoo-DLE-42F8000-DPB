#!/bin/bash
set -eo pipefail
export HOME=/tmp USER=builder BUILD_USERNAME=builder BUILD_HOSTNAME=mjk
java -version
javac -version
make --version
java -version 2>&1 | grep '1\.6\.'
# KitKat rejects OpenJDK by vendor. Keep the Java 6 version requirement.
sed -i '/^ifneq (.*java -version.*grep -i openjdk/,/^endif$/d; /^java_version :=/s/\^java /^(java|openjdk) /; /^java_version :=/s/grep /grep -E /' build/core/main.mk
source build/envsetup.sh || exit 1
lunch mjk_sky6369-userdebug || exit 1
test "$TARGET_PRODUCT" = mjk_sky6369
export USE_CCACHE=1 CCACHE_DIR=/ccache CCACHE_COMPRESS=1
cc=prebuilts/misc/linux-x86/ccache/ccache
"$cc" -M 3G
"$cc" -z
trap '"$cc" -s' EXIT
make -j4 systemimage
