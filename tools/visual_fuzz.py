#!/usr/bin/env python3
"""visual_fuzz.py: random keys into ++ visual, to find crashes.

    tools/visual_fuzz.py [--keys N] [--seed S] [--cols 40|80] [--low-mem]
                         [--lines N] [--port N] [--keep]

Runs tests/standin/visual-fuzz.bas (made with tools/standin.sh; run
asm/build.sh first) in x128, and types N random keys (--keys, 3000) into
++ visual through the keyboard buffer: text, the cursor keys, Return,
Delete and Insert, its control keys (Ctrl-B D W N I O K U V Y L), reverse and
the colours, and now and then Ctrl-X (it leaves; the stand-in checks the
text and comes back with &,16,2), a dot command, Ctrl-H (the help, then a
key) and Clear. The keys come from --seed (random if not given), so a run
can be repeated; each key is also logged to build/visual-fuzz-<seed>.keys.

It stays connected to x128's monitor with a breakpoint on where the BRK
vector ($0316) points, and x128 runs with -jamaction 2, so a BRK or a JAM
stops the run where it happened: the registers, the stack and the code
before the BRK are shown. Every 300 keys it sends Ctrl-X and waits for
the stand-in to count the exit: no exit in 20 seconds is a hang (the
registers are shown). The stand-in also counts problems in the text it
gets back (a line longer than 117 bytes, mline out of range, an exit code
not 1, 4 or 5).

--low-mem: the stand-in fills string space to about 4000 bytes free
first, so garbage collections happen inside the editor's string making.
--lines: the line limit (lines, 6338), 99 if not given.
--self-test brk|jam: at the first check, a BRK or a JAM is written where
the editor comes back in, to show that the run catches one (it should
stop there and exit 1).

Prints "passed: N keys, E exits" or what went wrong, and exits 0 or 1.
"""
import argparse, os, random, re, socket, subprocess, sys, time

repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(repo, 'tools'))
from vmon import X128

RES = 0x0b00        # the stand-in's mailbox (cassette buffer area)

# keys, as PETSCII, with their weights; names for the log
TEXT = [c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ,.!?']
KEYS = [
    ('text', 50, None),
    ('down', 5, 0x11), ('up', 5, 0x91), ('right', 5, 0x1d), ('left', 5, 0x9d),
    ('return', 5, 0x0d), ('del', 5, 0x14), ('ins', 2, 0x94),
    ('ctrl-b', 1, 0x02), ('ctrl-d', 2, 0x04), ('ctrl-w', 1, 0x17),
    ('ctrl-n', 1, 0x0e), ('ctrl-i', 1, 0x09),
    ('ctrl-o', 2, 0x0f), ('ctrl-k', 2, 0x0b), ('ctrl-u', 1, 0x15),
    ('ctrl-v', 2, 0x16), ('ctrl-y', 2, 0x19), ('ctrl-l', 1, 0x0c),
    ('rvs-on', 1, 0x12), ('rvs-off', 1, 0x92),
    ('white', 1, 0x05), ('red', 1, 0x1c), ('green', 1, 0x1e), ('blue', 1, 0x1f),
    ('orange', 1, 0x81), ('black', 1, 0x90), ('yellow', 1, 0x9e), ('cyan', 1, 0x9f),
    ('ctrl-x', 0.5, 0x18), ('dot', 0.3, None), ('help', 0.3, None), ('clear', 0.1, 0x93),
]


def pick(rng):
    """one step: a list of (name, byte)"""
    name, _, code = rng.choices(KEYS, weights=[k[1] for k in KEYS])[0]
    if name == 'text':
        c = rng.choice(TEXT)
        return [(c, ord(c))]
    if name == 'dot':
        # Return, then a dot command on that line (it's one only if the
        # line was empty: otherwise it's text)
        c = rng.choice('LHSACDX')
        return [('return', 0x0d), ('.', 0x2e), (c, ord(c)), ('return', 0x0d)]
    if name == 'help':
        return [('ctrl-h', 0x08), ('(any key)', 0x20)]
    return [(name, code)]


class Mon:
    """one monitor connection, kept open: a breakpoint hit while nobody is
    connected opens VICE's own monitor window instead"""

    def __init__(self, port):
        self.s = socket.create_connection(('127.0.0.1', port), timeout=5)
        self.s.settimeout(0.05)
        X128._until_prompt(self.s, b'', 3)

    def ask(self, c, limit=5):
        self.s.sendall(c.encode() + b'\n')
        return X128._until_prompt(self.s, b'', limit).decode('latin-1')

    def mem(self, addr, n):
        out = self.ask('m %04x %04x' % (addr, addr + n - 1))
        b = []
        for m in re.finditer(r'>C:([0-9a-f]{4})\s+((?:[0-9a-f]{2}\s+)+)', out):
            b += [int(x, 16) for x in m.group(2).split()]
        return b[:n]

    def go(self, wait):
        """resume for `wait` seconds; the text if it stopped (a break or a
        JAM), else None (stopped again by hand, to send the next keys)"""
        self.s.sendall(b'x\n')
        out = X128._until_prompt(self.s, b'', wait).decode('latin-1')
        if re.search(r'\(C:\$[0-9a-f]{4}\) $', out):
            return out
        # still running: stop it to talk to it (any command does)
        self.s.sendall(b'\n')
        X128._until_prompt(self.s, b'', 5)
        return None


def report_stop(mon, out, brk_target):
    print('*** stopped ***')
    print(out[-600:])
    regs = mon.ask('r')
    print(regs[-300:])
    m = re.search(r'\.;([0-9a-f]{4}) [0-9a-f]{2} [0-9a-f]{2} [0-9a-f]{2} ([0-9a-f]{2})', regs)
    pc = int(m.group(1), 16) if m else 0
    sp = int(m.group(2), 16) if m else 0xff
    mon.ask('bank ram')
    if pc == brk_target:
        # the 128's interrupt entry pushes the MMU setting, Y, X and A on
        # the BRK's status and return address (the BRK + 2)
        by = mon.mem(0x100 + sp + 1, 16)
        if len(by) >= 7:
            mmu, ry, rx, ra, rp, pcl, pch = by[:7]
            brk = (pcl | pch << 8) - 2
            print('BRK at $%04x  A $%02x X $%02x Y $%02x P $%02x MMU $%02x' % (brk, ra, rx, ry, rp, mmu))
            print('further up the stack:', ' '.join('%02x%02x' % (by[i + 1], by[i]) for i in range(7, len(by) - 1, 2)))
            print(mon.ask('d %04x %04x' % (max(brk - 24, 0), brk + 6)))
    else:
        print(mon.ask('d %04x %04x' % (max(pc - 16, 0), pc + 8)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--keys', type=int, default=3000)
    ap.add_argument('--seed', type=int)
    ap.add_argument('--cols', type=int, default=80, choices=(40, 80))
    ap.add_argument('--low-mem', action='store_true')
    ap.add_argument('--lines', type=int, default=99)
    ap.add_argument('--port', type=int, default=6539)
    ap.add_argument('--keep', action='store_true')
    ap.add_argument('--self-test', choices=('brk', 'jam'))
    args = ap.parse_args()
    seed = args.seed if args.seed is not None else random.randrange(1 << 30)
    rng = random.Random(seed)
    print('seed', seed, flush=True)

    disk = subprocess.run([os.path.join(repo, 'tools', 'standin.sh'),
                           os.path.join(repo, 'tests', 'standin', 'visual-fuzz.bas')],
                          capture_output=True, text=True, check=True).stdout.split('\n')[0].strip()
    v = X128(['-drive8type', '1581', '-warp', '-jamaction', '2',
              '-autostart', disk + ':boot 128'], cols=args.cols, wait=4, port=args.port)
    log = open(os.path.join(repo, 'build', 'visual-fuzz-%d.keys' % seed), 'w')
    log.write('seed %d cols %d low-mem %s lines %d\n' % (seed, args.cols, args.low_mem, args.lines))
    ok = False
    mon = None
    try:
        t0 = time.time()
        kicked = False
        while v.mem('ram00', RES + 11, 1)[:1] != b'\x01':
            if time.time() - t0 > 120:
                sys.exit("the stand-in didn't start:\n" + v.screen())
            # x128's autostart sometimes stops at READY. without loading:
            # type the boot ourselves (rU"boot*, Return)
            if not kicked and time.time() - t0 > 40 and 'ready.' in v.screen().lower():
                v.cmd('bank ram', '> 034a 52 d5 22 42 4f 4f 54 2a 0d', '> 00d0 09')
                kicked = True
            time.sleep(2)
        v.cmd('bank ram', '> %04x %02x %02x 01' % (RES, int(args.low_mem), args.lines))
        t0 = time.time()
        while v.mem('ram00', RES + 11, 1)[:1] != b'\x02':
            if time.time() - t0 > 180:
                sys.exit("the stand-in didn't set up:\n" + v.screen())
            time.sleep(1)
        time.sleep(3)      # ++ visual loading
        vec = v.mem('ram00', 0x0316, 2)
        brk_target = vec[0] | vec[1] << 8
        print('BRK vector ($0316): $%04x' % brk_target, flush=True)

        mon = Mon(args.port)
        mon.ask('bank ram')
        mon.ask('break exec %04x' % brk_target)
        sent, exits, pending = 0, 0, []
        next_check = 300

        def problem(r):
            """what the stand-in found: which check, and a long line's bytes"""
            d = mon.mem(RES + 7, 3)
            what = {1: 'a line longer than 117 bytes', 2: 'mline out of range', 3: 'an exit code not 1, 4 or 5'}
            print('*** the stand-in found %d problems (seed %d): first, %s ***' % (r[1], seed, what.get(d[0], d[0])))
            if d[0] == 1:
                n = d[2]
                b = mon.mem(RES + 0x10, min(n, 240))
                print('tt$(%d), %d bytes:' % (d[1], n))
                for i in range(0, len(b), 24):
                    print('  ' + ' '.join('%02x' % x for x in b[i:i + 24]))
            if d[0] == 2:
                print('mline', r[3])

        def check_exit():
            """Ctrl-X, then wait for the stand-in to count it"""
            before = mon.mem(RES + 3, 1)[0]
            mon.ask('> 034a 18')
            mon.ask('> 00d0 01')
            log.write('ctrl-x (check)\n')
            for _ in range(40):
                out = mon.go(0.5)
                if out:
                    return out
                r = mon.mem(RES + 3, 4)
                if r and r[0] != before:
                    return r
            return 'hang'

        while sent < args.keys:
            if not pending:
                pending = pick(rng)
            # the buffer holds 10; add when it's empty
            if mon.mem(0xd0, 1)[0] == 0:
                chunk, pending = pending[:10], pending[10:]
                while len(chunk) < 10 and sent + len(chunk) < args.keys:
                    more = pick(rng)
                    if len(chunk) + len(more) > 10:
                        pending = more
                        break
                    chunk += more
                for i, (name, code) in enumerate(chunk):
                    mon.ask('> %04x %02x' % (0x34a + i, code))
                    log.write(name + '\n')
                mon.ask('> 00d0 %02x' % len(chunk))
                sent += len(chunk)
            out = mon.go(0.3)
            if out:
                report_stop(mon, out, brk_target)
                print('after %d keys (seed %d)' % (sent, seed))
                return
            if sent >= next_check:
                next_check += 300
                if args.self_test:
                    # a BRK ($00) or a JAM ($02) where &,16,2 comes back in
                    # (protostart, $1c00): the run has to stop on it
                    mon.ask('> 1c00 %02x' % (0 if args.self_test == 'brk' else 2))
                r = check_exit()
                if r == 'hang':
                    print('*** hang: no exit 20 seconds after Ctrl-X, after %d keys (seed %d) ***' % (sent, seed))
                    print(mon.ask('r'))
                    return
                if isinstance(r, str):
                    report_stop(mon, r, brk_target)
                    print('after %d keys (seed %d)' % (sent, seed))
                    return
                exits = r[0]
                print('%d keys: exits %d, problems %d, x %d, mline %d' % (sent, r[0], r[1], r[2], r[3]), flush=True)
                if r[1]:
                    problem(r)
                    return
        r = check_exit()
        if not isinstance(r, list):
            print('*** no exit at the end (seed %d) ***' % seed)
            return
        if r[1]:
            problem(r)
            return
        mon.ask('del')
        mon.s.sendall(b'x\n')
        mon.s.close()
        print('passed: %d keys, %d exits (seed %d)' % (sent, r[0], seed))
        ok = True
    finally:
        log.close()
        if mon:
            mon.s.close()   # the screen is read through a connection of its own
        if not ok:
            try:
                print(v.screen())
            except Exception as e:
                print("(the screen couldn't be read: %s)" % e)
        if not args.keep:
            v.stop()
    return ok


sys.exit(0 if main() else 1)
