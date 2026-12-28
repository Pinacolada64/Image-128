#!/usr/bin/env python3
"""vdccursor.py: run tests/standin/vdccursor.bas in x128 (80 columns) and
print, at each stop, whether Image's VDC cursor is on (vdccur_on), where the
VDC has it (R14/R15), its mode (R10) and the color of the cell under it. Run
it on the ML before and after a change to compare.

    asm/build.sh; tools/standin.sh tests/standin/vdccursor.bas
    python3 tools/vdccursor.py [ml.sym]
"""
import os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vmon import X128

repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sym = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(repo, 'asm', 'ml.sym')).read()
cur_on = int(re.search(r'(?m)^vdccur_on\s+= \$([0-9a-f]{4})', sym).group(1), 16)
x = X128(['-drive8type', '1581', '-warp', '-autostart', os.path.join(repo, 'build', 'standin-vdccursor.d81') + ':boot 128'],
         cols=80, port=int(os.environ.get('VMON_PORT', '6591')))


def look(what):
    time.sleep(1)
    on = x.mem('ram', cur_on, 1)[0]
    io = x.cmd('bank io', 'io d600')
    regs = [int(w, 16) for m in re.finditer(r'(?m)^\s*(?:Regs?|[0-9a-f]{2}|\$?[0-9a-f]{2}:)?[: ]*((?:[0-9a-f]{2} +){7,}[0-9a-f]{2})', io) for w in m.group(1).split()]
    if len(regs) < 32:
        sys.exit('no VDC registers in:\n' + io)
    at = regs[14] * 256 + regs[15]
    attr = x.mem('vdc', 0x800 + at, 1)[0]
    print(f'{what:28} {"on " if on else "off"} row {at // 80:2} column {at % 80:2}  R10 ${regs[10]:02x}  color ${attr:02x}')


def stop(n):
    end = time.time() + 150
    while x.mem('ram', 250, 1) != bytes([n]):
        if time.time() > end:
            sys.exit(f'timed out at stop {n}:\n{x.screen()}')
        time.sleep(0.3)


try:
    for n, what in enumerate(('a short string', 'words wrapped', 'an empty string', 'ending in Return'), 1):
        stop(n)
        look(what)
        x.cmd('bank ram', '> 00fa 00')
    end = time.time() + 30
    while 'name' not in x.screen() and time.time() < end:
        time.sleep(0.5)
    look('&,1 waiting')
    x.type('abc\r')
    stop(6)
    look('&,4 polled')
    print('\n'.join(x.screen().split('\n')[:8]))
finally:
    x.stop()
