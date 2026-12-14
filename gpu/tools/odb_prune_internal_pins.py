#!/usr/bin/env python3
"""Prune the OpenRAM macros' *internal* met3 pin shapes from an ODB.

The rebuilt OpenRAM LEFs carry, for every signal pin, the original internal pin shape (met3,
inside the macro's met3 obstruction) plus two boundary tabs added by
promote_macro_pins_spread.py (met3, in the 0..0.62 / h-0.38..h strips outside the obstruction).
Detailed route accesses the internal shapes, has to escape through the met2/met3 obstruction,
and leaves the 5 met2 shorts seen in the LR block (bbox height == the OBS met2 height).

Removing the internal shapes leaves only the legal boundary tabs, so the router can only enter
the macro on the strips.  Pin count/connectivity is unchanged: the boundary tabs are pin shapes
of the same mterm.

usage: odb_prune_internal_pins.py <in.odb> <out.odb> [--dry-run]
"""
import sys

import odb

MACROS = {'vortex_dp_80x64_w4', 'vortex_sp_32x256_w1', 'vortex_sp_32x512_w4',
          'vortex_sp_32x1024_w4', 'vortex_sp_64x128_w8', 'vortex_sp_128x128_w16'}
EDGE = 0.62  # obstruction starts at 0.62 um on every side


def main():
    src, dst = sys.argv[1], sys.argv[2]
    dry = '--dry-run' in sys.argv[3:]
    db = odb.dbDatabase.create()
    odb.read_db(db, src)
    dbu = db.getTech().getDbUnitsPerMicron()
    lo = int(round(EDGE * dbu))
    total_removed = total_kept = 0
    for lib in db.getLibs():
        for master in lib.getMasters():
            if master.getName() not in MACROS:
                continue
            h = master.getHeight()
            hi = h - lo
            removed = kept = empty = 0
            for mterm in master.getMTerms():
                for mpin in mterm.getMPins():
                    boxes = list(mpin.getGeometry())
                    for box in boxes:
                        if lo <= box.yMin() and box.yMax() <= hi:
                            odb.dbBox.destroy(box)
                            removed += 1
                        else:
                            kept += 1
                    if boxes and not list(mpin.getGeometry()):
                        empty += 1
                        print(f'  WARN {master.getName()} {mterm.getName()}: no pin shape left')
            master.clearPinAccess() if False else None
            if not dry:
                for idx in range(8):
                    try:
                        master.clearPinAccess(idx)
                    except Exception:
                        break
            print(f'{lib.getName():22s} {master.getName():22s} h={h/dbu:8.2f} removed={removed:4d} kept={kept:4d} empty={empty}')
            total_removed += removed
            total_kept += kept
    print(f'TOTAL removed={total_removed} kept={total_kept} dry_run={dry}')
    if not dry:
        odb.write_db(db, dst)
        print('wrote', dst)


if __name__ == '__main__':
    main()
