#!/bin/bash
# Build the Android TV firmware (rk3576_newbeepi_a7_tv) and copy a timestamped update image.
# Usage: scripts/build-tv.sh [AOSP_ROOT]      (JOBS=10 by default)
set -e
AOSP=${1:-${AOSP_ROOT:-$PWD}}
cd "$AOSP"
source build/envsetup.sh
lunch rk3576_newbeepi_a7_tv-bp4a-userdebug
./build.sh -A -u -J "${JOBS:-10}"
OUTDIR=rockdev/Image-rk3576_newbeepi_a7_tv
TS=$(date +%Y%m%d-%H%M%S)
OUT=$OUTDIR/update-newbeepi-a7-android16-tv-${TS}.img
cp -f "$OUTDIR/update.img" "$OUT"
ls -l "$OUT"
md5sum "$OUT"
