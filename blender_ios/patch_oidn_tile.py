"""Set OIDN's default largest tile (UNetFilter::defaultMaxTileSize, 2160*2160 px)
in a built bpy: the two instructions `mov w24,#0x3100; movk w24,#0x47,lsl#16`
in oidn::UNetFilter::init. Usage: oidn_tile_patch.py <bpy binary> <pixels, a multiple of 65536> [--check]"""
import struct, sys, subprocess
path, pixels = sys.argv[1], int(sys.argv[2])
assert pixels % 65536 == 0 and pixels < (1 << 31)
OLD = struct.pack('<II', 0x52862018, 0x72a008f8)
data = bytearray(open(path, 'rb').read())
hi = pixels >> 16
NEW = struct.pack('<II', 0x52800018, 0x72a00018 | (hi << 5))
n_old, n_new = data.count(OLD), data.count(NEW)
if '--check' in sys.argv:
    print(f'{path}: original constant x{n_old}, {pixels} px x{n_new}'); sys.exit(0)
if n_new == 1 and n_old == 0:
    print('already patched'); sys.exit(0)
assert n_old == 1, f'expected the constant once, found {n_old}'
data[data.index(OLD):data.index(OLD) + 8] = NEW
open(path, 'wb').write(data)
print(f'patched: OIDN tiles up to {pixels} px')
