#!/usr/bin/env python3
"""ecsfile.py: list the commands in an e.ecs.main, or add one.

    tools/ecsfile.py disk/e.ecs.main.prg             (list them)
    tools/ecsfile.py disk/e.ecs.main.prg add UP      (add sysop command UP, module i.UP)

The format is in DATA_FILES.md ("The Extended Command Set") and asm/ecs.asm:
records of 8 or 32 bytes, up to the first whose flags have bits 7 and 6 both
clear. Written back as that many records and zeros to the end of the table,
SIZE bytes: a longer file would load over what comes after the table.
"""
import sys

SIZE = 1728                     # ecs + $a00 - ecsdefs (asm/ecs.asm)
SYSOP = 0x0200                  # access group 9


def pet(s):
    return bytes(ord(c) + 0x80 if c.isupper() else ord(c) - 0x20 if c.islower() else ord(c) for c in s)


def text(b):
    return ''.join(chr(c - 0x80) if 0xc1 <= c <= 0xda else chr(c + 0x20) if 0x41 <= c <= 0x5a else
                   chr(c) if 0x20 <= c < 0x7f else '{$%02x}' % c for c in b)


def records(data):
    out, i = [], 0
    while i < len(data) and data[i] & 0xc0:
        n = 8 if data[i] & 8 else 32
        out.append(data[i:i + n])
        i += n
    return out


def show(r):
    """command, where it goes, access groups, flags"""
    cmd, where = (r[3:5], r[5:7]) if r[0] & 8 else (r[3:10].rstrip(b'\0'), r[10:24])
    to = 'line %d' % (where[0] + 256 * where[1]) if r[0] & 16 else text(where.rstrip(b'\0'))
    return text(cmd), to, r[1] + 256 * r[2], r[0]


def main(argv):
    if len(argv) not in (2, 4) or len(argv) == 4 and (argv[2] != 'add' or len(argv[3]) != 2):
        sys.exit(__doc__)
    old = open(argv[1], 'rb').read()
    recs = records(old[2:])
    if len(argv) == 2:
        for r in recs:
            print('%-8s %-16s access $%04x flags $%02x' % show(r))
        print('%d commands, %d of %d bytes' % (len(recs), sum(map(len, recs)), SIZE))
        return
    name = argv[3]
    if name in [show(r)[0] for r in recs]:
        sys.exit(f'{name} is there already')
    # active, used, goto, a file, short, exact
    recs.append(bytes([0xc9, SYSOP & 255, SYSOP >> 8]) + pet(name) * 2 + b'\0')
    body = b''.join(recs)
    if len(body) > SIZE:
        sys.exit('no room')
    open(argv[1], 'wb').write(old[:2] + body.ljust(SIZE, b'\0'))
    print(f'{name} added: {len(body)} of {SIZE} bytes')


if __name__ == '__main__':
    main(sys.argv)
