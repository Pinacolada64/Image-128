#!/usr/bin/env python3
"""splitscroll.py: run tests/standin/splitscroll.bas in x128 (80 columns) and
save the VDC's screen, attributes and hidden rows ($0000-$1a7f) at each of its
stops, 12 of them; or compare two runs, e.g. the ML before and after a change.

    asm/build.sh; tools/standin.sh tests/standin/splitscroll.bas
    python3 tools/splitscroll.py run before.bin
    python3 tools/splitscroll.py compare before.bin after.bin

compare leaves out rows 16-24 while the mask is on (the clock, the trace).
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vmon import X128

N, STOPS = 0x1a80, 12
repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(out):
    x = X128(['-drive8type', '1581', '-warp', '-autostart',
              os.path.join(repo, 'build', 'standin-splitscroll.d81') + ':boot 128'],
             cols=80, port=int(os.environ.get('VMON_PORT', '6588')))
    try:
        got = b''
        for stop in range(STOPS):
            end = time.time() + 180
            while x.mem('ram', 250, 1) != b'\x01':
                if time.time() > end:
                    sys.exit(f'timed out at stop {stop}:\n{x.screen()}')
                time.sleep(0.5)
            d = x.mem('vdc', 0, N)
            assert len(d) == N, len(d)
            got += d
            if stop in (0, 1, 2, 3, 6, 7):
                print(f'--- stop {stop}\n{x.screen()}')
            x.cmd('bank ram', '> 00fa 00')
        open(out, 'wb').write(got)
    finally:
        x.stop()


def compare(a, b):
    a, b = open(a, 'rb').read(), open(b, 'rb').read()
    assert len(a) == len(b) == N * STOPS
    bad = 0
    for stop in range(STOPS):
        # m 0, 1 at the first stop of each pair, the other at the second; &,18,0 = mask off
        mask = (stop // 6) ^ (stop & 1)
        rows = range(16 if mask else 24)
        areas = [('text', 0, rows), ('color', 0x800, rows)]
        if mask:
            areas += [('hidden text', 0x1000, range(8)), ('hidden color', 0x1800, range(8))]
        for name, base, rs in areas:
            for r in rs:
                o = stop * N + base + r * 80
                if a[o:o+80] != b[o:o+80]:
                    bad += 1
                    print(f'stop {stop}, {name} row {r} differs')
    print(f'{STOPS} stops: ' + ('the same' if not bad else f'{bad} rows differ'))
    return bad


if sys.argv[1:2] == ['run'] and len(sys.argv) == 3:
    run(sys.argv[2])
elif sys.argv[1:2] == ['compare'] and len(sys.argv) == 4:
    sys.exit(1 if compare(*sys.argv[2:]) else 0)
else:
    sys.exit(__doc__)
