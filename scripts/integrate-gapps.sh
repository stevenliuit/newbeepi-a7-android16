#!/bin/bash
# Integrate MindTheGapps (Android TV full) into the NewBeePi A7 TV product.
#
# Usage:
#   scripts/integrate-gapps.sh /path/to/MindTheGapps-16.0.0-arm64-ATV-full-*.zip [AOSP_ROOT]
#
# The MindTheGapps zip is not redistributed in this repository (it contains proprietary
# Google APKs). Download it separately, then run this script in the AOSP tree after
# scripts/apply.sh.
set -e

REPO=$(cd "$(dirname "$0")/.." && pwd)
ZIP=$1
AOSP=${2:-${AOSP_ROOT:-$PWD}}
if [ -z "$ZIP" ] || [ ! -f "$ZIP" ]; then
    echo "usage: $0 <MindTheGapps-16.0.0-arm64-ATV-full-*.zip> [AOSP_ROOT]" >&2
    exit 1
fi

EXTRACT=${GAPPS_EXTRACT:-$AOSP/out/gapps_extract}
DST="$AOSP/device/rockchip/rk3576/rk3576_newbeepi_a7_tv/gapps"
[ -d "$DST" ] || { echo "error: $DST not found (run scripts/apply.sh first)" >&2; exit 1; }

rm -rf "$EXTRACT"
mkdir -p "$EXTRACT"
unzip -q "$ZIP" -d "$EXTRACT"

python3 "$REPO/scripts/gen_gapps_bp.py" --src "$EXTRACT" --dst "$DST"

cat <<'EOF'

MindTheGapps integrated.
  * APKs  -> Soong android_app_import modules in gapps/Android.bp (presigned, preprocessed)
  * XMLs / rc / addon.d -> PRODUCT_COPY_FILES in gapps/gapps.mk
  * ATVOverlay.apk is replaced by the source-built RRO in gapps/atv_overlay/
EOF
