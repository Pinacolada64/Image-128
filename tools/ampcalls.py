#!/usr/bin/env python3
"""ampcalls.py: run tests/standin/ampcalls.bas in x128 (80 columns): type
the two inputs &,1 and &,63 wait for, then, with &,10 (terminal mode)
running, poke shflag (211, $d3, the 128's shift flags) as if keys were held
down: C= or Ctrl alone must not end it, nor 6 in 653 (the C64's shift
flags), and C= and Ctrl must, with Caps Lock down too; print the screen.
Exit status 1 if &,10 didn't do that.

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
    # the keyscan rewrites shflag every jiffy, but term's loop reads it many
    # times in one: poke it a few times, in case a poke lands just before a scan
    def held(flags, addr='00d3'):
        for _ in range(5):
            x.cmd('bank ram', f'> {addr} {flags:02x}')
            time.sleep(0.5)
            if 'term left' in x.screen():
                return True
        return False
    early = [name for name, flags, addr in (
        ('no keys', 0, '00d3'), ('653', 6, '028d'), ('C=', 2, '00d3'), ('Ctrl', 4, '00d3'),
        ('C= and Caps Lock', 0x12, '00d3')) if held(flags, addr)]
    x.cmd('bank ram', '> 028d 00')
    after = held(0x16)    # C=, Ctrl, Caps Lock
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
print(f'&,10: left early: {early[0] if early else "no"} | want no; '
      f'left with C= and Ctrl (Caps Lock down): {after} | want True')
sys.exit(0 if after and not early else 1)
