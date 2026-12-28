#!/usr/bin/env python3
"""copycheck.py: run setup's copy (sub.su.copy) pass after pass, checking
BASIC's string area between statements (12/17/2026).

    tools/copycheck.py [--port N] [--passes N] [--seconds N]

First, setup up to the copy, with files that can't be copied (a target disk
in drive 9 with some of their names on it, locked, or a nearly full one),
so that the copy's menu comes up at the end of each pass:

    tools/setup_test.py --drive9 1581 --disk9 target.d81 --hd-drives 1,3 \\
        --until "copying system files" --port 6540

Each check stops x128 at trace0 (asm/ml.sym), which runs before every BASIC
statement: anywhere else a string may be half made or a garbage collection
half done, which looks like damage (strcheck.py run by hand can say so).
At the menu it presses B (back to the review), then Return, which copies
again. Exit 0: no damage in that many passes; 3: damage, x128 left running;
1: neither (time up, or the monitor gone).
"""
import argparse, os, re, sys, time
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import strcheck as sc

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('--port', type=int, default=6537); p.add_argument('--passes', type=int, default=3)
p.add_argument('--seconds', type=float, default=1800)
a = p.parse_args()
with open(os.path.join(here, '..', 'asm', 'ml.sym'), encoding='latin-1') as f:
    trace0 = re.search(r'(?m)^trace0\s*=\s*\$([0-9a-f]{4})', f.read()).group(1)
t0 = time.time()


def say(*x):
    print('%6.1f' % (time.time() - t0), *x, flush=True)


def connect():
    # VICE serves one connection at a time, and is slow to see one closed
    for _ in range(12):
        ses = None
        try:
            ses = sc.Session(a.port); ses.mem('cpu', 0, 1); return ses
        except (SystemExit, OSError):
            if ses: ses.s.close()
            time.sleep(1.5)
    sys.exit('copycheck: no monitor on port %d' % a.port)


def release(ses):
    # x read before the connection closes: closed too soon, VICE stays
    # stopped in its monitor for good
    ses.cmd('delete'); ses.s.sendall(b'x\n'); time.sleep(.15); ses.s.close()


def screen(ses, c80):
    raw = ses.mem('vdc', 0, 1999) if c80 else ses.mem('ram', 0x400, 0x7e7)
    w = 80 if c80 else 40
    ch = lambda c: chr(c + 96) if 1 <= c <= 26 else chr(c) if 32 <= c <= 90 else '.'
    return '\n'.join(''.join(ch(c & 127) for c in raw[r:r + w]).rstrip() for r in range(0, w * 25, w)).lower()


missed = checks = passes = 0; low = None; last = ''
while time.time() - t0 < a.seconds:
    ses = connect()
    ses.cmd('break exec ' + trace0); ses.s.sendall(b'x\n')
    hit = '$' + trace0 in ses._read(6).decode('latin-1').lower()
    if hit:
        missed = 0
    else:
        missed += 1
        if missed < 2:
            release(ses); time.sleep(1); continue
    zp = ses.mem('cpu', 0, 255); w = lambda x: zp[x] | zp[x + 1] << 8
    bad = 0; notes = []
    if hit:
        checks += 1
        bad = sc.analyze(zp, 0x4000, ses.mem('ram01', 0x4000, w(0x39) - 1), out=notes.append)
        free = w(0x35) - w(0x33)
        if low is None or free < low:
            low = free; say('lowest free', free, 'at line', w(0x3b))
    key = None
    if not hit or bad or checks % 5 == 0:
        s = screen(ses, zp[0xd7] & 0x80)
        for r in s.split('\n'):
            if r.startswith('copied') and r != last:
                last = r; say(r)
        if bad:
            say('DAMAGE at line', w(0x3b)); print('\n'.join(notes)); print(s)
            release(ses); sys.exit(3)
        # two misses: waiting for a key, or a long transfer (then no menu)
        if not hit and not zp[0xd0]:
            if 'ack to the review:' in s and 'keep setup.log' not in s:
                passes += 1; say('pass', passes, 'over,', checks, 'checks, lowest free', low)
                if passes >= a.passes:
                    for r in s.split('\n')[9:20]: print('   |' + r)
                    release(ses); print('no damage'); sys.exit(0)
                key = 'B'
            else:
                key = '\r'
    if key:
        ses.cmd('bank ram'); ses.cmd('> 034a %02x' % ord(key)); ses.cmd('> 00d0 01'); missed = 0
    release(ses); time.sleep(.4)
print('time up: no damage in', checks, 'checks,', passes, 'passes'); sys.exit(1)
