#!/bin/bash
# Installs a built bpy (build/blender/bin/bpy/__init__.so) into app_packages, as the apps take it:
# the USD reference pointed at the wrapped framework, OIDN's tile limit set, signed ad hoc.
# The scripts and data under app_packages/site-packages/bpy/5.3 are left as they are.
set -euo pipefail
cd "$(dirname "$0")"
NEW=build/blender/bin/bpy/__init__.so
DEST=../app_packages/site-packages/bpy/__init__.so
TMP=build/__init__.new.so
cp "$NEW" "$TMP"
install_name_tool -change @rpath/libusd_ms.dylib @rpath/libusd_ms.framework/libusd_ms "$TMP" 2>/dev/null
# A module linked against an OIDN built from the edited header (512 px tiles, unet_filter.h)
# has no 2160 px constant left to patch.
python3 patch_oidn_tile.py "$TMP" 262144 || echo "  (OIDN tile constant not found: built with 512 px tiles already)"
codesign -f -s - "$TMP" 2>/dev/null
otool -L "$TMP" | grep -q "@rpath/libusd_ms.framework/libusd_ms" || { echo "USD reference not retargeted" >&2; exit 1; }
cp "$TMP" "$DEST"
ls -la "$DEST"
