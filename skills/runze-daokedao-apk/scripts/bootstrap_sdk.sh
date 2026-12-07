#!/usr/bin/env bash
# 一次性备齐出包工具链到固定位置（不用 sdkmanager：它要求 JDK 17，且易被代理变量噎住）。
# 目标目录换机会丢，故固定放 /home/user/apkbuild；/tmp 会被回收，别放那儿。
set -euo pipefail
DEST=${DEST:-/home/user/apkbuild}
mkdir -p "$DEST" && cd "$DEST"

need() { [ -e "$1" ] || return 0; }

curl -sSL -o clt.zip https://dl.google.com/android/repository/commandlinetools-linux-11076708_latest.zip
curl -sSL -o bt.zip  https://dl.google.com/android/repository/build-tools_r35_linux.zip
curl -sSL -o plat.zip https://dl.google.com/android/repository/platform-35_r02.zip
curl -sSL -o jdk17.tar.gz "https://api.adoptium.net/v3/binary/latest/17/ga/linux/x64/jdk/hotspot/normal/eclipse"

unzip -q -o clt.zip -d clt
unzip -q -o bt.zip -d sdk-tmp
unzip -q -o plat.zip -d sdk-tmp
mkdir -p sdk/build-tools sdk/platforms
mv sdk-tmp/android-15 sdk/build-tools/35.0.0
mv sdk-tmp/android-35 sdk/platforms/android-35
mkdir -p jdk17 && tar xzf jdk17.tar.gz -C jdk17 --strip-components=1

rm -rf sdk-tmp clt.zip bt.zip plat.zip jdk17.tar.gz

echo "SDK_ROOT=$DEST/sdk  JAVA_HOME=$DEST/jdk17"
"$DEST/jdk17/bin/java" -version 2>&1 | head -1
ls "$DEST/sdk/build-tools/35.0.0/aapt2" "$DEST/sdk/build-tools/35.0.0/d8" \
   "$DEST/sdk/build-tools/35.0.0/apksigner" "$DEST/sdk/platforms/android-35/android.jar"

# 字体（子集化用；Debian/Ubuntu）
sudo apt-get install -y -qq fonts-noto-cjk fonttools python3-brotli 2>/dev/null || \
  echo "若缺字体/工具：apt-get install -y fonts-noto-cjk fonttools python3-brotli"
