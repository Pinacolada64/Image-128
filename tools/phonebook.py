"""phonebook.py COLS: run build/standin-phonebook.d81 (tests/standin/phonebook.bas,
made by tools/standin.sh) in x128 at 40 or 80 columns, and check i.t's phone book
lightbar: the moves, the arrow and the entry's details, then each key that leaves it.
Prints each step, then "done N failed"."""
import os, sys, time
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
sys.path.insert(0, W + 'tools')
from vmon import X128
cols = int(sys.argv[1]); PORT = 6655
disk = W + 'build/standin-phonebook.d81'
def scr(v):
    w = 80 if v.mem('ram', 0xd7, 1)[0] & 0x80 else 40
    raw = v.mem('vdc', 0, 25 * 80) if w == 80 else v.mem('ram', 0x400, 1000)
    rows = []
    for r in range(25):
        s, rev = '', False
        for c in raw[r * w:(r + 1) * w]:
            if bool(c & 0x80) != rev: s += '[' if c & 0x80 else ']'; rev = bool(c & 0x80)
            c &= 0x7f; s += chr(c + 64) if 1 <= c <= 26 else chr(c) if 32 <= c < 91 else '.'
        if rev: s += ']'
        rows.append(s.rstrip())
    return rows
def boot():
    v = X128(['-drive8type', '1581', '-autostart-warp', '-autostart', disk + ':boot 128'], cols=cols, port=PORT)
    for _ in range(60):
        time.sleep(2)
        try:
            if any('PHONE BOOK' in r for r in scr(v)): break
        except Exception: pass
    v.cmd('warp off'); time.sleep(2); return v
def show(v, label, rows=None):
    print('==', label)
    for i, r in enumerate(scr(v)):
        if r.strip() and (rows is None or i in rows): print('%2d|%s' % (i, r))
fails = 0
def check(v, label, want):
    global fails
    time.sleep(2); s = '\n'.join(scr(v)); ok = all(w in s for w in want)
    if not ok: fails += 1
    print('%-28s %s' % (label, 'ok' if ok else 'FAILED, wanted %r' % want))
    if not ok: show(v, label)
v = boot()
try:
    show(v, 'first draw (%d columns)' % cols)
    for keys, label, want in [('\x91', 'up from 1', ['-> [ TWENTY LAST', '555-2220', 'NOT SET   BPS: 4800']),
                              ('\x1d', 'right: 20 -> 10', ['[ THE COMMODORE    ] <-', '555-1110']),
                              ('\x11\x11', 'down x2: 10 -> 12', ['-> [ TWELVE BARS', '555-1332']),
                              ('\x9d', 'left: 12 -> 2', ['[ COFFEE SHOP      ] <-', '555-0222', 'ASCII     BPS: 1200']),
                              ('\x93', 'CLR -> 1', ['[ LUNATIC FRINGE   ] <-', '555-0111', 'PETASCII  BPS: 300']),
                              ('\xc1', 'A: ignored', ['[ LUNATIC FRINGE   ] <-']),
                              ('\x11\x11\x0d', 'down x2, RETURN', ['DIAL 3'])]:
        v.type(keys); check(v, label, want)
    for keys, label, want in [('\x11\xc5', 'down, E', ['EDIT 2']), ('\xc4', 'D', ['TELNET']), ('\xcc', 'L', ['LOAD']),
                              ('\xd3', 'S', ['SAVE']), ('\xd1', 'Q', ['QUIT']), ('\x5f', 'left arrow', ['QUIT'])]:
        v.type('RUN\r'); time.sleep(5); v.type(keys); check(v, label, want)
finally:
    v.stop()
print('done', fails, 'failed')
