#!/bin/bash
# Build the tablet firmware (rk3576_newbeepi_a7) and copy a timestamped update image.
# Usage: scripts/build-tablet.sh [AOSP_ROOT]   (JOBS=10 by default)
set -e
AOSP=${1:-${AOSP_ROOT:-$PWD}}
cd "$AOSP"
source build/envsetup.sh
lunch rk3576_newbeepi_a7-bp4a-userdebug
./build.sh -A -u -J "${JOBS:-10}"
OUTDIR=rockdev/Image-rk3576_newbeepi_a7
TS=$(date +%Y%m%d-%H%M%S)
OUT=$OUTDIR/update-newbeepi-a7-android16-lcd-${TS}.img
cp -f "$OUTDIR/update.img" "$OUT"
ls -l "$OUT"
md5sum "$OUT"
