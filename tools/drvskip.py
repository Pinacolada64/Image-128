#!/usr/bin/env python3
"""drvskip.py: write tests/standin/drvskip.bas's t.skip onto a disk image.

    tools/drvskip.py disk.d64|.d71|.d81 [...]

t.skip: 100000 bytes, byte i = 7*i + int(i/251), mod 256 (a SEQ file).
Writing it from BASIC stalled a 1541 in x128, so make it here for the
drives attached besides device 8.
"""
import os, subprocess, sys, tempfile
if len(sys.argv) < 2:
    print(__doc__.split('\n\n')[1]); sys.exit(2)
data = bytes((7 * i + i // 251) % 256 for i in range(100000))
with tempfile.TemporaryDirectory() as d:
    f = os.path.join(d, 't.skip')
    open(f, 'wb').write(data)
    for img in sys.argv[1:]:
        subprocess.run(['c1541', img, '-delete', 't.skip', '-write', f, 't.skip,s'],
                       check=True, stdout=subprocess.DEVNULL)
        print(img)
