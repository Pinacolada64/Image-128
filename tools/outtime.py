#!/usr/bin/env python3
"""outtime.py: how long & output takes. Runs tests/standin/outtime.bas in
x128 and prints its table (jiffies for the same 800 characters each way, at
1 and 2 MHz), then profiles its endless & of 40-character lines with VICE's
profiler: the ML routines by their own share of the cycles and with what they
call.

    asm/build.sh; tools/standin.sh tests/standin/outtime.bas
    python3 tools/outtime.py [40|80] [seconds to profile] [routine ...]

Each routine named is shown with what calls it and what it calls.
"""
import os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vmon import X128

repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cols = int(sys.argv[1]) if len(sys.argv) > 1 else 80
secs = float(sys.argv[2]) if len(sys.argv) > 2 else 5
WHAT = dict(a="BASIC's print, 20 lines of 40", b='& of 40', c='& of 40, not scrolling', d='& of 2',
            e='& of 40, word wrap', f='& of 40, mci off', g='& of 40, mask on',
            h='200 & of nothing', i='the columns list, 40 items',
            j='100 scrolls, mask off', k='100 scrolls, mask on')
x = X128(['-drive8type', '1581', '-warp', '-autostart', os.path.join(repo, 'build', 'standin-outtime.d81') + ':boot 128'],
         cols=cols, port=int(os.environ.get('VMON_PORT', '6586')))
try:
    end = time.time() + 240
    while '\ndone' not in (s := x.screen()):
        if time.time() > end:
            sys.exit('timed out:\n' + s)
        time.sleep(2)
    print(f'{cols} columns, jiffies:      1 MHz  2 MHz')
    for k, slow, fast in re.findall(r'(?m)^([a-k]) +(\d+) +(\d+)', s):
        print(f'  {k} {WHAT[k]:30}{slow:>5}  {fast:>5}')
    x.type(' ')    # now the endless loop
    # the labels, so the profile has names; code addresses only
    labels = [f'al C:{a} .{n}' for n, a in re.findall(r'(?m)^(\w+)\s+= \$([0-9a-f]{4})\s*$', open(os.path.join(repo, 'asm', 'ml.sym')).read())
              if int(a, 16) >= 0x1300]
    lab = os.path.join(repo, 'build', 'outtime.lab')
    open(lab, 'w').write('\n'.join(labels) + '\n')
    x.cmd(f'll "{lab}"', 'prof on')
    time.sleep(secs)
    print(x.cmd('prof flat 45', *(f'prof func .{n}' for n in sys.argv[3:])))
finally:
    x.stop()
