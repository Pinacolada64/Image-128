#!/usr/bin/env python3
"""visesc.py: ++ visual's Esc I and Esc D (insert, delete a line), on the
console, with tests/standin/visesc.bas.

    tools/standin.sh tests/standin/visesc.bas    (makes build/standin-visesc.d81)
    tools/visesc.py [--cols 40|80] [--vesc 0|1] [--port N]

The stand-in fills tt$(1-30) with "line 1".."line 30" (28 blank) and starts
++ visual (&,16,1) with vesc (protostart+6, which sub.editor pokes from the
caller's "C128 Esc Codes") 0, the rows drawn again, or 1, the 128's own Esc
codes; both by default. This types the keys of each step below and waits
for the screen to show what it should (page rows 1-23 are screen rows
0-22; row 23 must stay blank). Last, Ctrl-X: the lines saved, which the
stand-in prints (mline, then each line's number, "-" for a blank line).

Port 6538 (not a running test's: see tools/vmon.py). The disk is used from
a copy (build/visesc-PORT.d81).

--keys: the one-key ones (Ctrl-O, Ctrl-K, Ctrl-U), Return in the middle of a
line and Delete at column 1 instead, and where the cursor ends up.
"""
import argparse, os, shutil, sys, time

repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(repo, 'tools'))
from vmon import X128

DOWN, UP, ESC, CTRLV, CTRLX = '\x11', '\x91', '\x1b', '\x16', '\x18'
MARK = '*** End of Text ***'


def cursor_vars():
    """crsrx, crsry, curx, cury in ++ visual: its data starts 1, 1, 1 (white),
    12 zeros, $ff, $ff (asm/visual.asm)"""
    prg = open(os.path.join(repo, 'build', '++ visual.prg'), 'rb').read()
    want = bytes([1, 1, 1] + [0] * 12 + [255, 255])
    if prg.count(want) != 1:
        sys.exit("visesc.py: ++ visual's cursor variables aren't where they were")
    i = prg.index(want) - 2 + 0x1c00
    return i, i + 1, i + 15, i + 16


VARS = cursor_vars()


def page(lines, top):
    """screen rows 0-23 for the page starting at tt$(top), lines a dict
    (line number -> text; missing: blank) and the marker after the last"""
    last = max(n for n, t in lines.items() if t)
    rows = {}
    for r in range(24):
        n = top + r
        rows[r] = '' if r == 23 else MARK if n == last + 1 else lines.get(n, '')
    return rows


def text(nums):
    return {i + 1: ('line %d' % n if n else '') for i, n in enumerate(nums)}


START = [n if n != 28 else 0 for n in range(1, 31)]
DEL3 = [1, 2] + START[3:]                       # line 3 gone
INS3 = [1, 2, 0] + START[3:]                    # a blank line 3 again
DEL30 = INS3[:29]                               # line 30 gone
DEL29 = INS3[:27]                               # then 29: 28 is blank, the end is 27

CTRLO, CTRLK, CTRLU, DEL, RIGHT, WHOLE = '\x0f', '\x0b', '\x15', '\x14', '\x1d', None


def words(nums, **at):
    """text(), with some lines put in their place: L3='line', ..."""
    d = text(nums)
    d.update({int(k[1:]): v for k, v in at.items()})
    return d


def ins(d, n, t):
    """line t put in at n, the rest down one"""
    return {**{k: v for k, v in d.items() if k < n}, n: t, **{k + 1: v for k, v in d.items() if k >= n}}


def cut(d, n):
    """line n out, the rest up one"""
    return {k - (k > n): v for k, v in d.items() if k != n}


T0 = text(START)
SPL = ins({**T0, 3: 'line'}, 4, '3')            # line 3 split before its number
JOIN2 = cut({**T0, 2: 'line 2 line 3'}, 3)
LONG = {**T0, 2: 'line 2 abcdefghijklmnopqrst line 3'}
LONG3 = cut(LONG, 3)
P2SPL = ins({**T0, 23: 'line'}, 24, '23')       # split on the page's last row
# --keys: Ctrl-O, Ctrl-K, Ctrl-U, Return in a line, Delete at column 1
# (12/23/2026); after each, the cursor's row and column (from 1)
KEYSTEPS = [
    ('Ctrl-K on line 3', DOWN * 2 + CTRLK, page(cut(T0, 3), 1), (3, 1)),
    ('Ctrl-O: a blank line 3', CTRLO, page(ins(cut(T0, 3), 3, ''), 1), (3, 1)),
    ('Ctrl-U: gone', CTRLU, page(cut(T0, 3), 1), (3, 1)),
    ('line 3 typed again', CTRLO + 'LINE 3', page(T0, 1), (3, 7)),
    ('Return at the end: only down', '\r', page(T0, 1), (4, 1)),
    ('Return at column 1: only down', '\r', page(T0, 1), (5, 1)),
    ('Return in line 3: split', UP * 2 + RIGHT * 5 + '\r', page(SPL, 1), (4, 1)),
    ('Delete at column 1: joined, a space', DEL, page(T0, 1), (3, 6)),
    ('Delete at column 1: line 3 up to line 2', '\x9d' * 5 + DEL, page(JOIN2, 1), (2, 8)),
    ('Return there: split again', '\r', page(T0, 1), (3, 1)),
    ('a longer line 2', UP + RIGHT * 7 + 'ABCDEFGHIJKLMNOPQRST', page({**T0, 2: 'line 2 abcdefghijklmnopqrst'}, 1), (2, 28)),
    ('Delete: line 3 fits after it', '\r' + DEL, page(LONG3, 1), (2, 29)),
    ('Delete: only one word of line 3 fits', DOWN + '\x9d' * 28 + DEL,
     page({**LONG3, 2: LONG3[2] + ' line', 3: '4'}, 1), (2, 36)),
    ('Delete: nothing left fits', DOWN + '\x9d' * 35 + DEL + 'X',
     page({**LONG3, 2: LONG3[2] + ' line', 3: 'x'}, 1), (3, 2)),
]
KEYSTEPS2 = [       # over the page's edge, from a fresh start
    ('row 23, Return in the line: to page 2', DOWN * 22 + RIGHT * 5 + '\r', page(P2SPL, 24), (1, 1)),
    ('Delete at the top of page 2: back up', DEL, page(T0, 1), (23, 6)),
    ('Down, Delete on the text under it', DOWN + '\x9d' * 5 + DEL,
     page(cut({**T0, 23: 'line 23 line 24'}, 24), 1), (23, 9)),
    ('Return: split again, page 2', '\r', page(T0, 24), (1, 1)),
    ('Delete on a blank line (28)', DOWN * 4 + DEL, page(cut(T0, 28), 24), (4, 8)),
    ('Delete below the text: up to its end', DOWN * 3 + '\x9d' * 7 + DEL, page(cut(T0, 28), 24), (6, 8)),
]
KEYSAVED = 'mline 30', ' '.join(str(n) for n in range(1, 31) if n != 28)

STEPS = [
    ('page 1', '', page(text(START), 1)),
    ('Esc D on line 3', DOWN + DOWN + ESC + 'D', page(text(DEL3), 1)),
    ('Esc I on line 3', ESC + 'I', page(text(INS3), 1)),
    ('Ctrl-V: page 2', CTRLV, page(text(INS3), 24)),
    ('Esc D on line 30 (the last)', DOWN * 4 + ESC + 'D', page(text(DEL30), 24)),
    ('Esc D on line 29 (the marker back two)', UP + ESC + 'D', page(text(DEL29), 24)),
]
SAVED = 'mline 28', ' '.join(str(n) if n else '-' for n in DEL29)


def run(args, vesc, steps=None, saved=SAVED):
    steps = steps or [s + (WHOLE,) for s in STEPS]
    src = os.path.join(repo, 'build', 'standin-visesc.d81')
    disk = os.path.join(repo, 'build', 'visesc-%d.d81' % args.port)     # its own: runs can go at once
    shutil.copy(src, disk)
    v = X128(['-ntsc', '-drive8type', '1581', '-autostart-warp', '-autostart', disk + ':boot 128'],
             cols=args.cols, wait=2, port=args.port)
    results = []
    try:
        t0 = time.time()
        while v.mem('ram00', 0x0b01, 1)[0] != 1:
            if time.time() - t0 > 120:
                print('visesc.py: the stand-in never got ready'); return [False]
            time.sleep(1)
        v.cmd('bank ram', '> 0b02 %02x' % vesc, '> 0b00 01')
        for name, keys, want, at in steps:
            if keys:
                v.type(keys)
            t0 = time.time()
            while True:
                scr = v.screen(25).split('\n')
                bad = [r for r in want if scr[r].rstrip() != want[r]]
                # where it is: ++ visual's own crsrx, crsry, and its curx,
                # cury, which it keeps from what it sent
                pos = tuple(v.mem('ram00', a, 1)[0] for a in VARS) if at else ()
                if at and pos != (at[1], at[0], at[1], at[0]):
                    bad.append(-1)
                if not bad or time.time() - t0 > 20:
                    break
                time.sleep(1)
            print('vesc %d  %-40s %s' % (vesc, name, 'FAIL' if bad else 'PASS'), flush=True)
            if bad:
                if at:
                    print('      crsrx, crsry, curx, cury %r, want column %d, row %d' % (pos, at[1], at[0]))
                for r in sorted(want):
                    print('      row %2d: %-22r %s %r' % (r, scr[r].rstrip(), '!=' if r in bad else '  ', want[r]))
            results.append(not bad)
        v.type(CTRLX)
        t0 = time.time()
        while v.mem('ram00', 0x0b01, 1)[0] != 2 and time.time() - t0 < 30:
            time.sleep(1)
        scr = v.screen(25).split('\n')
        got = scr[0].strip(), ' '.join(' '.join(scr[1:6]).split())
        ok = saved is None or got == saved
        print('vesc %d  %-40s %s' % (vesc, 'Ctrl-X: the lines saved', 'PASS' if ok else 'FAIL'), flush=True)
        if not ok:
            print('      got  %r\n      want %r' % (got, saved))
        results.append(ok)
    finally:
        v.cmd('quit', resume=False)
        os.remove(disk)
    return results


def redraw(args, vesc):
    """--redraw N: N rounds of random keys, each then Ctrl-L: the page drawn
    from the text has to be what the keys left on the screen, and the cursor
    where ++ visual thinks it is"""
    import random
    rng = random.Random(args.seed)
    disk = os.path.join(repo, 'build', 'visesc-%d.d81' % args.port)
    shutil.copy(os.path.join(repo, 'build', 'standin-visesc.d81'), disk)
    v = X128(['-ntsc', '-drive8type', '1581', '-warp', '-autostart', disk + ':boot 128'],
             cols=args.cols, wait=2, port=args.port)
    keys = [DOWN] * 6 + [UP] * 6 + [RIGHT] * 8 + ['\x9d'] * 8 + ['\r'] * 6 + [DEL] * 10 + \
        [CTRLO, CTRLK, CTRLU, ESC + 'I', ESC + 'D', CTRLV, '\x19', '\x17', '\x02', '\x0e', '\x0e'] * 2 + \
        ['\x91' * 9, DOWN * 9, '\x9d' * 9, 'WORDS IN IT', 'A', 'BC ', ' ', '\x1c', '\x05']

    def snap():
        """the page once nothing changes"""
        old, end = None, time.time() + 25
        while time.time() < end:
            new = v.screen(25).split('\n')[:23], tuple(v.mem('ram00', a, 1)[0] for a in VARS)
            if new == old and v.mem('ram00', 0xd0, 1)[0] == 0:
                return new
            old = new
            time.sleep(0.25)
        return old
    good = 0
    try:
        t0 = time.time()
        while v.mem('ram00', 0x0b01, 1)[0] != 1:
            if time.time() - t0 > 120:
                print('visesc.py: the stand-in never got ready'); return [False]
            time.sleep(1)
        v.cmd('bank ram', '> 0b02 %02x' % vesc, '> 0b00 01')
        time.sleep(3)
        for n in range(args.redraw):
            typed = ''.join(rng.choice(keys) for _ in range(rng.randint(2, 6)))
            before = snap()
            v.type(typed)
            a, pa = snap()
            v.type('\x0c')
            b, pb = snap()
            # a space typed on the End of Text marker's row blanks one of its
            # characters till it's drawn again (modules/TODO.md): not a fault
            a = [y if y == MARK and all(c in (' ', m) for c, m in zip(x.ljust(19), MARK)) and len(x) <= 19 else x
                 for x, y in zip(a, b)]
            if a != b or pa[:2] != pa[2:] or pa != pb:
                print('vesc %d  round %d, seed %d: keys %r: FAIL; cursor %r, then %r' % (vesc, n, args.seed, typed, pa, pb))
                for r in range(23):
                    print('   %2d %-40r %s %-40r (was %r)' % (r + 1, a[r], '  ' if a[r] == b[r] else '!=', b[r], before[0][r]))
                return [False]
            good += 1
    finally:
        v.cmd('quit', resume=False)
        os.remove(disk)
    print('vesc %d  %d rounds of random keys, each the same drawn again (seed %d)  PASS' % (vesc, good, args.seed))
    return [True]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--cols', type=int, default=40, choices=(40, 80))
    ap.add_argument('--vesc', type=int, choices=(0, 1))
    ap.add_argument('--keys', action='store_true', help='Ctrl-O, Ctrl-K, Ctrl-U, Return in a line, Delete at column 1')
    ap.add_argument('--set', type=int, choices=(1, 2), help='with --keys: only page 1, or only the page edge')
    ap.add_argument('--redraw', type=int, metavar='N', help='N rounds of random keys, the page drawn again after each')
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--port', type=int, default=6538)
    args = ap.parse_args()
    if not os.path.exists(os.path.join(repo, 'build', 'standin-visesc.d81')):
        sys.exit('visesc.py: no build/standin-visesc.d81: tools/standin.sh tests/standin/visesc.bas')
    if args.keys:
        sets = [(KEYSTEPS, None), (KEYSTEPS2, KEYSAVED)]
        sets = [sets[args.set - 1]] if args.set else sets
    else:
        sets = [(None, SAVED)]
    results = []
    for vesc in ([args.vesc] if args.vesc is not None else [0, 1]):
        if args.redraw:
            results += redraw(args, vesc)
            continue
        for steps, saved in sets:
            results += run(args, vesc, steps, saved)
    print('%d of %d passed (%d columns)' % (sum(results), len(results), args.cols))
    return 0 if results and all(results) else 1


if __name__ == '__main__':
    sys.exit(main())
