#!/usr/bin/env python3
"""transtables.py: the translation files a caller's mode loads, as PRG files
for &,7,dv%,10: $1480-$165f, the five tables asm/modem.asm uses.

    tools/transtables.py DIR     writes DIR/t.ascii and DIR/t.atascii
    tools/transtables.py --show  prints t.atascii's output table

t.ascii is the tables the ML starts with (asm/intro.asm, tr1 to tr5, read from
there so they can't differ), to put back after t.atascii.

t.atascii is for the Atari 8-bit computers. It began as the user's table for
Image 3.0 (ImageBBS3, core/tests/atascii), whose glyph pairs it keeps. Its
first output byte is 1, not 0: outmod (asm/modem.asm) then calls the code in
place of the three ANSI graphics tables ($1600), because Return is 155 and the
graphics are 0-26 in ATASCII, which the ASCII path takes for control codes.

PETSCII here is the lower/upper case set, which Image uses, so the card suits
and the ball, diagonals and circles of the other set have no code to come from.
"""
import os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ascii_tables():
    """tr1 (128 bytes), tr2 (256) and tr3-tr5 (32 each) as asm/intro.asm has them"""
    src = open(os.path.join(REPO, 'asm', 'intro.asm'), encoding='latin-1').read()
    out = []
    for label, size in (('tr1', 128), ('tr2', 256), ('tr3', 32), ('tr4', 32), ('tr5', 32)):
        body = re.search(r'^%s:\r?\n(.*?)(?=^\w+:|^; |^;\*)' % label, src, re.M | re.S).group(1)
        data = bytearray()
        for line in body.splitlines():
            m = re.match(r'\s+(byte|ascii)\s+(.*?)\s*$', line)
            if not m:
                continue
            if m.group(1) == 'byte':
                for n in m.group(2).split(','):
                    n = n.strip()
                    data.append(int(n[1:], 16) if n[0] == '$' else int(n, 10))
            else:
                for c in re.findall(r'\{pound\}|.', m.group(2)[1:-1]):
                    data.append(petscii(c) if label == 'tr1' else ord(c))
        assert len(data) == size, (label, len(data))
        out.append(bytes(data))
    return out


def petscii(c):
    if c == '{pound}':
        return 0x5c
    if c.islower():
        return ord(c) - 32
    if c.isupper():
        return ord(c) + 128
    return ord(c)


# PETSCII graphics (lower case set, $a0-$bf) -> ATASCII. Those without a glyph
# of their own get the nearest
GRAPHICS = {
    0xa0: 32,    # shifted space
    0xa1: 25,    # left half
    0xa2: 21,    # lower half
    0xa3: 13,    # top line
    0xa4: 14,    # bottom line
    0xa5: 22,    # left line
    0xa6: ord('#'),  # checkerboard
    0xa7: 2,     # right line
    0xa8: ord('#'),  # lower checkerboard
    0xa9: ord('/'),  # shading
    0xaa: 2,     # right line
    0xab: 1,     # tee right
    0xac: 9,     # lower right quarter
    0xad: 26,    # lower left corner
    0xae: 5,     # upper right corner
    0xaf: 14,    # bottom lines
    0xb0: 17,    # upper left corner
    0xb1: 24,    # tee up
    0xb2: 23,    # tee down
    0xb3: 4,     # tee left
    0xb4: 22,    # left lines
    0xb5: 22,
    0xb6: 2,     # right lines
    0xb7: 13,    # top lines
    0xb8: 13,
    0xb9: 21,    # lower block
    0xba: ord('*'),  # check mark
    0xbb: 15,    # lower left quarter
    0xbc: 11,    # upper right quarter
    0xbd: 3,     # lower right corner
    0xbe: 12,    # upper left quarter
    0xbf: ord('%'),  # two quarters
}
# the five among the capitals ($c0, $db-$df)
MIDDLE = {0xc0: 18, 0xdb: 19, 0xdc: 25, 0xdd: 124, 0xde: ord('#'), 0xdf: ord('\\')}
# control codes; any other sends nothing
CONTROL = {
    7: 253,      # bell
    9: 127,      # tab
    12: 125,     # form feed: clear
    13: 155,     # Return
    17: 29, 145: 28, 157: 30, 29: 31,   # cursor down, up, left, right
    20: 126,     # delete
    27: 27,      # Esc
    141: 155,    # shifted Return
    147: 125,    # clear
    148: 255,    # insert
}


def code():
    """the code at $1600 (asm/atascii.asm, built by asm/build.sh), 96 bytes"""
    data = open(os.path.join(REPO, 'asm', 'atascii.bin'), 'rb').read()
    assert 0 < len(data) <= 96, len(data)
    return data + bytes(96 - len(data))


def atascii_tables():
    out = bytearray(256)
    out[0] = 1               # a direct table: outmodt
    for c, a in CONTROL.items():
        out[c] = a
    for c in range(32, 64):
        out[c] = c
    out[64] = 64
    for i in range(26):
        out[0x41 + i] = 0x61 + i
        out[0xc1 + i] = out[0x61 + i] = 0x41 + i
    out[0x5b], out[0x5c], out[0x5d], out[0x5e], out[0x5f] = b'[\\]^_'
    for c, a in {**GRAPHICS, **MIDDLE}.items():
        out[c] = a
    # $60-$7f are $c0-$df again, $e0-$fe are $a0-$be, $ff is $de
    for c in range(0x60, 0x80):
        out[c] = out[c + 0x60]
    for c in range(0xe0, 0xff):
        out[c] = out[c - 0x40]
    out[0xff] = out[0xde]
    # what the Atari types, 7 bits (getmdm): Return is 155 and 127 = 27, so the
    # Esc key is Return too
    inp = bytearray(128)
    for c in range(32, 65):
        inp[c] = c
    for i in range(26):
        inp[0x61 + i] = 0x41 + i
        inp[0x41 + i] = 0xc1 + i
    for c in b'[\\]^_':
        inp[c] = c
    for c, p in {13: 13, 27: 13, 28: 145, 29: 17, 30: 157, 31: 29, 125: 147,
                 126: 20, 127: 9}.items():
        inp[c] = p
    # Ctrl and a letter (1-26), which are the graphics' codes too: those the
    # ASCII table lets through (pause, abort, the editor's keys)
    ascii_in = ascii_tables()[0]
    for c in range(1, 27):
        if not inp[c] and c not in (8, 12):
            inp[c] = ascii_in[c]
    return bytes(inp), bytes(out)


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ('-h', '--help'):
        sys.exit(__doc__)
    if sys.argv[1] == '--show':
        out = atascii_tables()[1]
        for r in range(0, 256, 16):
            print('%02x ' % r, ' '.join('%3d' % b for b in out[r:r + 16]))
        return
    os.makedirs(sys.argv[1], exist_ok=True)
    for name, data in (('t.ascii', b''.join(ascii_tables())),
                       ('t.atascii', b''.join(atascii_tables()) + code())):
        assert len(data) == 480
        with open(os.path.join(sys.argv[1], name), 'wb') as f:
            f.write(b'\x80\x14' + data)


if __name__ == '__main__':
    main()
