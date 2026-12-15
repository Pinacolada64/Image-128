#!/usr/bin/env python3
"""dskinn.py: run tests/standin/dskinn.bas in x128 (80 columns) and show its
lines: each &,2,2 or &,2,2,n read with len(a$), st and a$, * where it isn't
what asm/dskio.asm does. Exits 0 on "done 0 differ".

    asm/build.sh; tools/standin.sh tests/standin/dskinn.bas; tools/dskinn.py

x128 is killed at the end, so the stand-in writes nothing to its disk: VICE
doesn't write a file's directory entry back before that.
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vmon import X128

repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
disk = os.path.join(repo, 'build', 'standin-dskinn.d81')
port = int(os.environ.get('VMON_PORT', '6591'))
if not os.path.exists(disk):
    sys.exit(f'{disk}: run tools/standin.sh tests/standin/dskinn.bas first')

x = X128(['-drive8type', '1581', '-warp', '-autostart', disk + ':boot 128'], cols=80, port=port)
try:
    s = ''
    for _ in range(90):
        time.sleep(2)
        s = x.screen()
        if 'differ' in s:
            break
finally:
    x.stop()

lines = s.split('\n')
start = next((i for i, l in enumerate(lines) if l.startswith('dskinn')), None)
end = next((i for i, l in enumerate(lines) if l.startswith('done')), None)
if start is None or end is None:
    print(s)
    sys.exit('dskinn.bas didn\'t finish')
for line in lines[start + 1:end + 1]:
    print(line.rstrip())
sys.exit(0 if lines[end].split() == ['done', '0', 'differ'] else 1)
