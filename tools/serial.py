#!/usr/bin/env python3
"""serial.py: show or set the BBS serial number in "boot 128", which the BBS
shows under its copyright message at logon ("S# G0895").

    tools/serial.py show build/setup-test.d81
    tools/serial.py set build/image128.d81 G0895
    tools/serial.py set build/image128.d81 none

A serial is a prefix letter and a number, 1-9999. The prefixes: A company,
B beta, C complimentary, and Image 1.x's E (1.0), F (1.1) and G (1.2). A
build has none until one is set, and shows none.

The file is a .d81 (its "boot 128", changed in place: the disk is copied to
<disk>.bak-serial first; detach it in x128) or the "boot 128" .prg itself
(build/boot 128.prg, asm/boot.prg).

In boot 128 (asm/boot.asm, "serial") the serial is the bytes 00 ff 53 4e
("SN"), then the prefix letter in PETSCII ($c1 A ... $da Z; 0: no serial),
then the number, low byte first. boot 128 copies the last three to bsnpre
and bsnval ($0af8-$0afa), which swap3 reads.
"""
import argparse, shutil, sys

MARKER = b'\x00\xffSN'
BOOT_NAME = b'BOOT 128'          # "boot 128" in the directory (PETSCII lowercase)

def parse(text):
    text = text.strip().upper()
    if len(text) < 2 or not 'A' <= text[0] <= 'Z' or not text[1:].isdigit():
        sys.exit('serial: a serial is a letter and a number, e.g. G0895')
    n = int(text[1:])
    if not 1 <= n <= 9999:
        sys.exit('serial: the number is 1-9999')
    return text[0], n

def fmt(letter, n):
    return '%s%04d' % (letter, n) if letter else 'none'

# --- the .d81 ---------------------------------------------------------------

def off(t, s):
    return ((t - 1) * 40 + s) * 256

def boot_bytes(d):
    """the disk offsets of boot 128's bytes, in order"""
    t, s = 40, 3
    while t:
        b = off(t, s)
        for i in range(8):
            e = b + i * 32
            if d[e + 2] & 7 and d[e + 5:e + 21].rstrip(b'\xa0') == BOOT_NAME:
                where, ft, fs = [], d[e + 3], d[e + 4]
                while ft:
                    fb = off(ft, fs)
                    n = d[fb + 1] - 1 if d[fb] == 0 else 254
                    where += range(fb + 2, fb + 2 + n)
                    if d[fb] == 0:
                        break
                    ft, fs = d[fb], d[fb + 1]
                return where
        t, s = d[b], d[b + 1]
    sys.exit('serial: no "boot 128" on the disk')

class Target:
    def __init__(self, path):
        self.path = path
        self.d = bytearray(open(path, 'rb').read())
        self.disk = path.lower().endswith('.d81')
        self.where = boot_bytes(self.d) if self.disk else range(len(self.d))
        data = bytes(self.d[i] for i in self.where)
        i = data.find(MARKER)
        if i < 0:
            sys.exit('serial: %s has no serial (a boot 128 from before serial numbers?)' % path)
        self.at = [self.where[i + len(MARKER) + k] for k in range(3)]

    def get(self):
        p, lo, hi = (self.d[a] for a in self.at)
        return (chr(p - 0x80) if 0xc1 <= p <= 0xda else '?') if p else None, lo + 256 * hi

    def put(self, letter, n):
        for a, v in zip(self.at, (ord(letter) + 0x80 if letter else 0, n & 255, n >> 8)):
            self.d[a] = v
        if self.disk:
            shutil.copyfile(self.path, self.path + '.bak-serial')
        open(self.path, 'wb').write(self.d)

def main():
    ap = argparse.ArgumentParser(description="Show or set boot 128's BBS serial number.")
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('show'); p.add_argument('file')
    p = sub.add_parser('set'); p.add_argument('file'); p.add_argument('serial', help='e.g. G0895, or none')
    a = ap.parse_args()

    t = Target(a.file)
    old = fmt(*t.get())
    if a.cmd == 'show':
        print('%s: %s' % (a.file, old))
        return
    t.put(*((None, 0) if a.serial.lower() == 'none' else parse(a.serial)))
    print('%s: %s (was %s)%s' % (a.file, fmt(*t.get()), old,
                                 '; the old disk is %s.bak-serial' % a.file if t.disk else ''))

if __name__ == '__main__':
    main()
