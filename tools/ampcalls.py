#!/usr/bin/env python3
"""ampcalls.py: run tests/standin/ampcalls.bas in x128 (80 columns): type
the two inputs &,1 and &,63 wait for, then, with &,10 (terminal mode)
running, poke 653 (the C64's shift flags, $028d) with 6 (C= and Ctrl) to see
whether that's what ends it; print the screen.

    asm/build.sh; tools/standin.sh tests/standin/ampcalls.bas; tools/ampcalls.py
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vmon import X128

repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
disk = os.path.join(repo, 'build', 'standin-ampcalls.d81')
port = int(os.environ.get('VMON_PORT', '6584'))


def wait_for(x, text, limit=60):
    end = time.time() + limit
    while time.time() < end:
        s = x.screen()
        if text in s:
            return s
        time.sleep(1)
    raise SystemExit(f'timed out waiting for {text!r}:\n{x.screen()}')


x = X128(['-drive8type', '1581', '-warp', '-autostart', disk + ':boot 128'], cols=80, port=port)
try:
    first = wait_for(x, 'one:')
    x.type('abc\r')
    wait_for(x, 'two:')
    x.type('def\r')
    wait_for(x, '\nterm')
    time.sleep(3)
    before = 'term left' in x.screen()
    x.cmd('bank ram', '> 028d 06')
    time.sleep(3)
    after = 'term left' in x.screen()
    x.cmd('bank ram', '> 028d 00')
    s = wait_for(x, 'done', 20) if after else x.screen()
finally:
    x.stop()

top = [l for l in first.split('\n') if l.strip()]
lines = [l for l in s.split('\n') if l.strip()]
# the lines that scrolled off before the end: those of the first screen
# not on the last one
for line in top:
    if line.startswith('64') and line not in lines:
        print(line)
for line in s.split('\n'):
    if line.startswith('done'):
        break
    if line.strip():
        print(line)
print(f'&,10: left before 653 was poked: {before}; after poke 653,6: {after}')
