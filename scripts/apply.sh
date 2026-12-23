#!/bin/bash
# Apply all NewBeePi A7 Android 16 changes on top of a Rockchip Android 16 (kernel 6.12) tree.
#
# Usage: scripts/apply.sh [AOSP_ROOT]
#   AOSP_ROOT defaults to $AOSP_ROOT or the current directory.
set -e

REPO=$(cd "$(dirname "$0")/.." && pwd)
AOSP=${1:-${AOSP_ROOT:-$PWD}}

if [ ! -d "$AOSP/device/rockchip" ] || [ ! -d "$AOSP/frameworks/base" ]; then
    echo "error: $AOSP does not look like the Rockchip Android 16 source tree" >&2
    exit 1
fi

echo "== copying overlay files into $AOSP"
cp -a "$REPO/overlay/." "$AOSP/"

echo "== applying patches"
while IFS=$'\t' read -r proj patch; do
    [ -z "$proj" ] && continue
    [ -f "$REPO/patches/$patch" ] || continue
    echo "--- $proj <- $patch"
    if git -C "$AOSP/$proj" apply --check "$REPO/patches/$patch" 2>/dev/null; then
        git -C "$AOSP/$proj" apply "$REPO/patches/$patch"
    elif git -C "$AOSP/$proj" apply --reverse --check "$REPO/patches/$patch" 2>/dev/null; then
        echo "    already applied, skipping"
    else
        echo "    FAILED: resolve manually (git -C $AOSP/$proj apply $REPO/patches/$patch)" >&2
        exit 1
    fi
done < "$REPO/patches/series"

echo
echo "All changes applied."
echo "Next steps:"
echo "  1. scripts/integrate-gapps.sh /path/to/MindTheGapps-16.0.0-arm64-ATV-full-*.zip   (TV product)"
echo "  2. scripts/build-tv.sh      or   scripts/build-tablet.sh"
