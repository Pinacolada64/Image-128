#!/usr/bin/env python3
"""empseed.py: read or set Empire's rulers (e.empire6) in a 1581 disk image, to
test with the ruler you need: a poor one, a big army, all 24 places taken.

    tools/empseed.py DISK                   list the records in use
    tools/empseed.py DISK N=NAME,F1,F2...   rewrite record N, then list it
    tools/empseed.py DISK N=empty           empty it
    tools/empseed.py DISK N=.,F1,F2...      the same name; numbers left out, or
                                            given as ., stay as they are

DISK is changed in place: use a copy, and never one x128 has attached (the BBS
would read half of each; detach it first, or boot on it afterwards).

The records (i.empire's comments, "online play"): 1-24 the rulers, 25-48 their
islands (ruler + 24), 49-72 the courts (+48: at play, when, who sent
dispatches), 73-96 and 97-120 the ruler's and the island's dispatches (+72,
+96: 21 changes still to be applied). A name's case is Image's: capitals are
shifted.

A ruler's 22 numbers: 1 land, 2 soldiers, 3 serfs, 4 nobles, 5 grain, 6 tax
rate, 7 money, 8 palaces, 9 markets, 10 mills, 11 foundries, 12 shipyards, 13
diplomats, 14 ships, 15 colonies, 16 training, 17 horses, 18 timber, 19 spices,
20 cannons, 21 forts, 22 islands.

    tools/empseed.py t.d81 '1=.,9000,300,.,.,.,.,5000'     poor, a small army

A new name needs all of its numbers: 22 for a ruler, 21 for an island or a
dispatch (Empire stops with an error on a shorter record).
"""
import sys

RECLEN, RECORDS = 200, 120
SIZE = 819200                                   # a .d81 with no error bytes


def petscii(s):
    return bytes(ord(c) + 0x80 if 'A' <= c <= 'Z' else ord(c) - 0x20 if 'a' <= c <= 'z' else ord(c) for c in s)


def text(b):
    return ''.join(chr(c - 0x80) if 0xc1 <= c <= 0xda else chr(c + 0x20) if 0x41 <= c <= 0x5a
                   else chr(c) if 0x20 <= c < 0x7f else '{$%02x}' % c for c in b)


class Rulers:
    def __init__(self, path):
        self.path = path
        self.d = bytearray(open(path, 'rb').read())
        if len(self.d) != SIZE:
            sys.exit(f'{path}: not a 1581 disk image (.d81)')
        # where each byte of the file is, along its chain of sectors
        self.pos = [self.at(*ts) + 2 + i for ts in self.chain(*self.find()) for i in range(254)]
        self.count = min(RECORDS, len(self.pos) // RECLEN)

    @staticmethod
    def at(t, s):
        return ((t - 1) * 40 + s) * 256

    def chain(self, t, s):
        seen = []
        while t:
            if (t, s) in seen or not (1 <= t <= 80 and s < 40):
                sys.exit(f'{self.path}: a damaged chain of sectors at {t},{s}')
            seen.append((t, s))
            t, s = self.d[self.at(t, s):self.at(t, s) + 2]
        return seen

    def find(self):
        for t, s in self.chain(40, 3):
            for i in range(8):
                e = self.d[self.at(t, s) + i * 32:][:32]
                if e[2] & 0x0f == 4 and e[5:21].rstrip(b'\xa0') == b'E.EMPIRE6':
                    if e[23] != RECLEN:
                        sys.exit(f'{self.path}: e.empire6 has records of {e[23]}, not {RECLEN}')
                    return e[3], e[4]
        sys.exit(f'{self.path}: no e.empire6 (Maintenance makes it: Reset)')

    def read(self, n):
        r = bytes(self.d[p] for p in self.pos[(n - 1) * RECLEN:n * RECLEN])
        return r.split(b'\0')[0].rstrip(b'\r').split(b'\r')

    def write(self, n, fields):
        b = b''.join(f + b'\r' for f in fields)
        if len(b) > RECLEN:
            sys.exit(f'record {n}: {len(b)} characters, over {RECLEN}')
        for p, c in zip(self.pos[(n - 1) * RECLEN:n * RECLEN], b.ljust(RECLEN, b'\0')):
            self.d[p] = c

    def show(self, n):
        print(f'{n:3}', ','.join(text(f).strip() for f in self.read(n)))

    def used(self, n):
        name = self.read(n)[0]
        return name not in (b'', b'EMPTY') and name[0] != 0xff


def main(args):
    if not args or args[0] in ('-h', '--help'):
        print(__doc__); return
    r = Rulers(args[0])
    todo = []
    for a in args[1:]:
        n, eq, v = a.partition('=')
        if not eq or not n.isdigit() or not 1 <= int(n) <= r.count:
            sys.exit(f'{a}: N=NAME,NUMBERS..., N from 1 to {r.count}')
        name, *rest = v.split(',')
        todo.append((int(n), name, rest))
    for n, name, rest in todo:
        if name == 'empty':
            r.write(n, [b'EMPTY'] + [b'0'] * 20)
            continue
        # a number as BASIC's str$ writes it, a space first (i.empire tells
        # field 22 by it)
        old = r.read(n) if name == '.' else []
        new = [petscii(name)] + [(b'' if x.startswith(('-', ' ')) else b' ') + petscii(x) for x in rest]
        for i, x in enumerate(['.'] + rest):
            if old and x == '.':
                if i >= len(old):
                    sys.exit(f'record {n} has no number {i} to keep')
                new[i] = old[i]
        r.write(n, new + old[len(new):])
    if todo:
        with open(r.path, 'wb') as f:
            f.write(r.d)
    for n in [t[0] for t in todo] or [n for n in range(1, r.count + 1) if r.used(n)]:
        r.show(n)


main(sys.argv[1:])
