#!/usr/bin/env python3
"""splash.py: draw the splash screens (40 and 80 columns) and pack them for
asm/splash.asm.

    tools/splash.py [--preview DIR]

Writes asm/splash40.dat and asm/splash80.dat, which are in git, so a build
doesn't need this (or Pillow). --preview also writes splash40.png and
splash80.png in DIR, as the screens look on a 4:3 monitor.

Both screens are the same scene, drawn as shapes at 8 times the size and
cut down to each one's pixels:

  40 columns  a VIC-II hires bitmap, 320x200: each 8x8 cell is black and one
              of the 16 colors
  80 columns  the VDC's text screen with a character set of its own: 640x200
              looks like a bitmap, but it fits a 16K VDC and has a color for
              each 8x8 cell, which a VDC bitmap in 16K hasn't room for. It
              allows 512 different cells (two sets of 256); a cell that's
              another one reversed uses the reverse attribute. This stops
              if there are more.

Packed, each file is a run of streams, each ended by a 0 byte:
  1-127     that many bytes follow, as they are
  128-255   the next byte, n-125 times (3-130)
  splash40.dat: the bitmap (8000 bytes), the colors (1000)
  splash80.dat: the character set (8 bytes a character, 512 of them), the
                characters (2000), the attributes (2000)

The lettering of the names is the Image 3.1 "box 3" screen's.
"""
import argparse, math, os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter

SS = 8     # supersampling
BLACK, WHITE, RED, CYAN, PURPLE, GREEN, BLUE, YELLOW = range(8)
ORANGE, BROWN, LRED, DGRAY, GRAY, LGREEN, LBLUE, LGRAY = range(8, 16)
VICRGB = ['000000', 'ffffff', '9f4e44', '6abfc6', 'a057a3', '5cab5e', '50459b', 'c9d487',
          'a1683c', '6d5412', 'cb7e75', '626262', '898989', '9ae29b', '887ecb', 'adadad']
# the VDC's RGBI color for each (asm/vdc.asm's vdccolor, but for these: dark
# gray 1, gray and light gray 14)
VDCCOL = [0, 15, 8, 7, 10, 4, 2, 13, 12, 12, 9, 1, 14, 5, 3, 14]
RGBI = ['000000', '555555', '0000aa', '5555ff', '00aa00', '55ff55', '00aaaa', '55ffff',
        'aa0000', 'ff5555', 'aa00aa', 'ff55ff', 'aa5500', 'ffff55', 'aaaaaa', 'ffffff']

FONT = {k: bytes.fromhex(v) for k, v in {
    '0': '003c6666663c0000', '2': '007c063c607e0000',
    '7': '007e060c18300000', '@': '7ec3dbd3dbc37e00', 'A': '003c667e66660000',
    'B': '007c667c667c0000', 'C': '003c6660663c0000', 'D': '007c6666667c0000',
    'E': '007e6078607e0000', 'F': '007e607860600000', 'G': '003e606e663e0000',
    'H': '0066667e66660000', 'I': '003c1818183c0000', 'J': '000c0c0c6c380000',
    'K': '00666c786c660000', 'L': '00606060607c0000', 'M': '00637f7f6b630000',
    'N': '0066767e6e660000', 'O': '003c6666663c0000', 'P': '007c667c60600000',
    'R': '007c667c66660000', 'S': '003e603c067c0000', 'T': '007e181818180000',
    'U': '00666666663c0000', 'W': '00636b7f3e360000', 'Y': '0066663c18180000',
    # not on the box 3 screen, drawn to match
    'X': '00663c183c660000', '1': '00183818183c0000', '8': '003c663c663c0000',
    '.': '0000000018180000', ',': '0000000018183000', '!': '0018181800180000',
}.items()}

# '*' in a text: a small bullet, 4 lines high; twice as wide in 80 columns,
# whose pixels are half as wide
BULLET = {1: bytes.fromhex('0000183c3c180000'), 2: bytes.fromhex('00003c7e7e3c0000')}


class Screen:
    """a picture `sx` pixels wide for each of the 40-column screen's 320;
    coordinates are in 320x200, colors the VIC's. A shape takes over its
    pixels; color BLACK erases."""
    def __init__(self, sx):
        self.sx, self.w = sx, 320 * sx
        self.im = Image.new('P', (self.w, 200), BLACK)

    def mask(self, draw):
        """draw(d, X): on a supersampled mask, X scaling 320x200 points"""
        m = Image.new('L', (self.w * SS, 200 * SS))
        k = self.sx * SS
        draw(ImageDraw.Draw(m), lambda pts: [(x * k, y * SS) for x, y in pts])
        return m.resize((self.w, 200), Image.BOX).point(lambda v: 255 if v >= 128 else 0)

    def paint(self, mask, color):
        self.im.paste(color, (0, 0), mask)

    def poly(self, pts, color):
        self.paint(self.mask(lambda d, X: d.polygon(X(pts), fill=255)), color)

    def ellipse(self, cx, cy, rx, ry, color):
        self.poly(arc(cx, cy, rx, ry, 0, 360), color)

    def line(self, pts, color, dots=1):
        """a line `dots` high-resolution pixels wide"""
        d = ImageDraw.Draw(self.im)
        d.line([(round(x * self.sx), round(y)) for x, y in pts], fill=color, width=dots)

    def rect(self, x, y, w, h, color):
        """whole pixels: x and w in this screen's, from 320-pixel units"""
        a, b = round(x * self.sx), round((x + w) * self.sx)
        ImageDraw.Draw(self.im).rectangle((a, y, b - 1, y + h - 1), fill=color)

    def text(self, s, row, color, col=None):
        cols = 40 * self.sx
        if col is None:
            col = (cols - len(s)) // 2
        for i, c in enumerate(s):
            if c == ' ':
                continue
            if c == '*':        # a bullet between names, in a color of its own
                glyph, ink = BULLET[self.sx], LGREEN
            else:
                glyph, ink = FONT[c], color
            for y, b in enumerate(glyph):
                for x in range(8):
                    if b >> (7 - x) & 1:
                        self.im.putpixel(((col + i) * 8 + x, row * 8 + y), ink)


def arc(cx, cy, rx, ry, a0, a1, n=64):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# ----- the title: the manual cover's logo, with IMAGE BBS for its COMMODORE
def digits(d, X, ox, oy, s):
    """a solid 128, from the cover's outlines (traced at 3 times its size)"""
    P = lambda pts: X([(ox + (x - 1078) * s, oy + (y - 20) * s) for x, y in pts])
    # 1
    d.polygon(P([(1163, 22), (1163, 281), (1103, 281), (1103, 107), (1078, 107), (1078, 66)] +
                arc(1078, 22, 37, 44, 90, 0, 16)), fill=255)
    # 2
    d.polygon(P(arc(1279, 110, 91, 89, 180, 378, 48) +
                [(1352, 160), (1325, 188), (1290, 213), (1262, 237), (1372, 237), (1372, 281), (1183, 281),
                 (1190, 248), (1207, 222), (1240, 190), (1285, 155), (1308, 132)] +
                arc(1279, 107, 37, 38, 18, -180, 32)), fill=255)
    # 8
    for cx, cy, r, v in ((1472, 97, 75, 255), (1471, 209, 85, 255), (1472, 97, 31, 0), (1471, 209, 43, 0)):
        d.polygon(P(arc(cx, cy, r, r, 0, 360)), fill=v)


def letter(d, X, c, x, y, w, h, t):
    """a letter in the style of the cover's COMMODORE; t the stroke"""
    P = lambda pts: X([(x + a * w, y + b * h) for a, b in pts])
    tx, ty = t / w, t / h
    fill = lambda pts, v=255: d.polygon(P(pts), fill=v)
    if c == 'I':
        fill([(0, 0), (1, 0), (1, 1), (0, 1)])
    elif c == 'M':
        fill([(.08, 0), (.32, 0), (.5, .5), (.68, 0), (.92, 0), (1, 1), (1 - tx, 1), (.76, .42),
              (.57, 1), (.43, 1), (.24, .42), (tx, 1), (0, 1)])
    elif c == 'A':
        fill([(.32, 0), (.68, 0), (1, 1), (1 - tx, 1), (.70, .82), (.30, .82), (tx, 1), (0, 1)])
        fill([(.5, .27), (.62, .62), (.38, .62)], 0)
    elif c == 'G':
        fill(arc(.5, .5, .5, .5, 0, 360))
        fill(arc(.5, .5, .5 - tx, .5 - ty, 0, 360), 0)
        fill([(.62, .5), (.82, .17), (1.05, .17), (1.05, .5)], 0)
        fill([(.5, .45), (1, .45), (1, .58), (.97, .68), (.5, .68)])
    elif c == 'E':
        fill([(0, 0), (.92, 0), (1, .08), (1, ty), (tx, ty), (tx, .39), (.86, .39), (.86, .61), (tx, .61),
              (tx, 1 - ty), (1, 1 - ty), (1, .92), (.92, 1), (0, 1)])
    elif c == 'B':
        ry = .27
        fill([(0, 0), (.6, 0)] + arc(.62, ry, .32, ry, -90, 90) + [(0, .54)])
        fill([(0, .46), (.6, .46)] + arc(.66, 1 - ry, .34, ry, -90, 90) + [(0, 1)])
        hy = ry - ty * .82
        fill([(tx, ry - hy), (.6, ry - hy)] + arc(.58, ry, .12, hy, -90, 90) + [(tx, ry + hy)], 0)
        fill([(tx, 1 - ry - hy), (.6, 1 - ry - hy)] + arc(.62, 1 - ry, .12, hy, -90, 90) + [(tx, 1 - ry + hy)], 0)
    elif c == 'S':
        # two rings, each open on one side, sharing the middle stroke
        ry = (.5 + ty / 2) / 2
        for cy, a0, a1 in ((ry, -28, -270), (1 - ry, -90, 152)):
            fill(arc(.5, cy, .5, ry, a0, a1) + arc(.5, cy, .5 - tx, ry - ty, a1, a0))


def title(s, y=2):
    # the C=, its flags light blue and red: they meet between two rows of cells
    # (as on the cover, the C goes on past its center, a quarter of its radius)
    s.poly(arc(22.5, y + 22, 14.5, 15, -76, -284) + arc(22.5, y + 22, 8, 8, 64, 296), LBLUE)
    s.rect(24, y + 14, 3, 16, BLACK)       # its lips clear of the flags' cells
    s.poly([(27, y + 15), (40, y + 15), (34, y + 21), (27, y + 21)], LBLUE)
    s.poly([(27, y + 23), (34, y + 23), (40, y + 29), (27, y + 29)], RED)
    x = 48
    t = 6
    for c, w in (('I', 6), ('M', 22), ('A', 20), ('G', 20), ('E', 13), (' ', 7), ('B', 16), ('B', 16), ('S', 15)):
        if c != ' ':
            s.paint(s.mask(lambda d, X: letter(d, X, c, x, y + 11, w, 22, t)), LBLUE)
        x += w + 2
    s.rect(48, y + 38, 156, 2, LBLUE)
    # the hollow 128: the solid shape's edge, 2 pixels wide (3 in 80 columns,
    # whose pixels are half as wide)
    m = s.mask(lambda d, X: digits(d, X, 213, y, .203))
    inner = m.filter(ImageFilter.MinFilter(3))
    if s.sx == 2:
        for dx in (-2, 2):
            inner = ImageChops.darker(inner, ImageChops.offset(m, dx, 0))
    s.paint(ImageChops.subtract(m, inner), WHITE)


# ----- the C128, from above and in front
def keyboard(s, x, y, u):
    """u: a key's width, in 320ths. 58 lines high"""
    W = 23 * u + 6
    s.poly([(x + 5, y), (x + W - 5, y), (x + W, y + 53), (x, y + 53)], LGRAY)
    s.rect(x, y + 54, W, 3, GRAY)          # the front edge
    for i in range(3):                       # the vents
        s.rect(x + 8, y + 2 + 2 * i, W - 16, 1, BLACK)
    kx = x + 3 + u
    gap = 1 / s.sx

    def key(col, ky, w=1, h=4, dark=False):
        a, ww = kx + col * u, w * u - gap
        s.rect(a, ky, ww, h, BLACK)
        if not dark:
            s.rect(a + gap, ky, ww - gap, h - 1, LGRAY)

    # the wells the keys sit in, black, and the keys, light, in them
    top = y + 11
    for g in range(4):                       # the function row: dark keys
        c0 = (0, 5.2, 10.4, 17)[g]
        for i in range(4):
            key(c0 + i, top, dark=True)
    m = y + 19
    s.rect(kx - gap, m - 1, 16 * u + gap, 5 * 5 + 1, BLACK)
    s.rect(kx + 17 * u - gap, m - 1, 4 * u + gap, 5 * 5 + 1, BLACK)
    rows = ([1] * 16, [1.5] + [1] * 13 + [1.5], [1, 1] + [1] * 12 + [2], [1, 1.5] + [1] * 10 + [1.5, 1, 1])
    for r, ws in enumerate(rows):
        c = 0
        for w in ws:
            s.rect(kx + c * u, m + 5 * r, w * u - gap, 4, LGRAY)
            c += w
    for r in range(3):
        for i in range(4):
            s.rect(kx + (17 + i) * u, m + 5 * r, u - gap, 4, LGRAY)
    s.rect(kx + 17 * u, m + 15, 2 * u - gap, 4, LGRAY)
    s.rect(kx + 19 * u, m + 15, u - gap, 4, LGRAY)
    s.rect(kx + 20 * u, m + 10, u - gap, 9, LGRAY)
    # below them the case again, but for the space bar
    s.rect(kx - gap, m + 20, 16 * u + gap, 5, LGRAY)
    s.rect(kx + 17 * u - gap, m + 20, 4 * u + gap, 5, LGRAY)
    s.rect(kx + 3 * u - gap, m + 20, 9 * u + gap, 6, BLACK)
    s.rect(kx + 3 * u, m + 20, 9 * u - gap, 5, LGRAY)


def modem(s, x, y, w):
    """x and y on a cell edge: its lights have cells of their own"""
    s.poly([(x + 4, y), (x + w - 4, y), (x + w, y + 7), (x, y + 7)], GRAY)
    s.rect(x, y + 7, 1, 16, GRAY)
    s.rect(x + w - 1, y + 7, 1, 16, GRAY)
    s.rect(x, y + 20, w, 3, GRAY)
    for i in range(int(w // 8) - 2):         # the lights, one to a cell
        s.rect(x + 8 + 8 * i + 2, y + 11, 4, 3, (LGREEN, LGREEN, RED, LGREEN, RED, YELLOW)[i % 6])
    s.rect(x + 5, y + 23, 6, 2, GRAY)
    s.rect(x + w - 11, y + 23, 6, 2, GRAY)


def jack(s, x, y):
    """an Ethernet wall jack: 32 by 32"""
    s.rect(x, y, 32, 32, LGRAY)
    s.rect(x + 1, y + 1, 30, 30, BLACK)
    s.rect(x + 2, y + 2, 28, 28, LGRAY)
    s.rect(x + 7, y + 8, 18, 12, BLACK)
    s.rect(x + 11, y + 20, 10, 3, BLACK)
    s.rect(x + 13, y + 23, 6, 2, BLACK)
    for i in range(8):                       # its 8 contacts
        s.rect(x + 8 + 2 * i + (s.sx - 1) / 2, y + 8, 1, 5, LGRAY)


def pole(s, x, y, h):
    """a telephone pole; returns its outer insulators' tops, for the wires"""
    s.rect(x - 2, y, 4, h, BROWN)
    for ay, half in ((6, 24), (18, 20)):
        s.rect(x - half, y + ay, 2 * half, 3, BROWN)
        for k in (-half + 2, -half // 2 + 1, half // 2 - 2, half - 3):
            s.rect(x + k, y + ay - 4, 2, 4, BROWN)
    return [(x + k, y + ay - 4) for ay, half in ((6, 24), (18, 20)) for k in (-half + 3, half - 2)]


def wire(s, x0, y0, x1, y1, sag, color):
    pts = [(x0 + (x1 - x0) * i / 24, y0 + (y1 - y0) * i / 24 + sag * 4 * (i / 24) * (1 - i / 24)) for i in range(25)]
    s.line(pts, color)


def picture(s):
    """the 128, its modem, and both ways out: the telephone line and Ethernet"""
    p = pole(s, 292, 65, 58)
    for px, py in (p[1], p[3]):
        wire(s, px, py, 320, py - 3, 2, BROWN)
    wire(s, p[0][0], p[0][1], 220, 72, 5, BROWN)          # down to the modem
    s.rect(220, 72, 1 / s.sx, 8, BROWN)
    keyboard(s, 8, 67, 6)
    modem(s, 168, 80, 64)
    s.rect(152, 113, 24, 1, GRAY)                          # the 128's cable
    s.rect(175, 104, 1 / s.sx, 10, GRAY)
    s.rect(224, 104, 1 / s.sx, 10, GRAY)                   # and the jack's
    s.rect(224, 113, 16, 1, GRAY)
    jack(s, 240, 88)


def scene40():
    s = Screen(1)
    title(s)
    picture(s)
    s.text('IMAGE BBS, THE NEXT GENERATION...', 16, WHITE)
    s.text('FOR THE COMMODORE 128!', 17, WHITE)
    s.rect(8, 147, 304, 1, PURPLE)
    s.text('WRITTEN BY', 19, CYAN)
    s.text('RAY KELM * JOHN MOORE', 20, WHITE)
    s.text('JACK FOLLOWAY * LARRY HEDMAN', 21, WHITE)
    s.text('WITH CONTRIBUTIONS FROM', 22, CYAN)
    s.text('RYAN SHERWOOD * AL DEROSA', 23, LGRAY)
    s.text('BOB LEARY * FRED DART * JOHN FINLAY', 24, LGRAY)
    return s


def scene80():
    s = Screen(2)
    title(s)
    picture(s)
    s.text('IMAGE BBS, THE NEXT GENERATION... FOR THE COMMODORE 128!', 17, WHITE)
    s.rect(8, 147, 304, 1, PURPLE)
    s.text('WRITTEN BY', 19, CYAN)
    s.text('RAY KELM * JOHN MOORE * JACK FOLLOWAY * LARRY HEDMAN', 20, WHITE)
    s.text('WITH CONTRIBUTIONS FROM', 22, CYAN)
    s.text('RYAN SHERWOOD * AL DEROSA * BOB LEARY * FRED DART * JOHN FINLAY', 23, LGRAY)
    return s


# ----- to the chips' memory
def cells(s, name):
    """each 8x8 cell: its 8 bytes and its color. A cell with more than one
    color besides black takes the one it has most of, and is reported"""
    px, out, clash = s.im.load(), [], []
    for r in range(25):
        for c in range(s.w // 8):
            n = {}
            bits = []
            for y in range(8):
                b = 0
                for x in range(8):
                    v = px[c * 8 + x, r * 8 + y]
                    b = b << 1 | (v != BLACK)
                    if v != BLACK:
                        n[v] = n.get(v, 0) + 1
                bits.append(b)
            if len(n) > 1:
                clash.append((r, c, n))
            out.append((bytes(bits), max(n, key=n.get) if n else BLACK))
    for r, c, n in clash:
        print(f'{name}: row {r} column {c} has colors {n}')
    return out


def pack(data):
    out, lit, i = bytearray(), bytearray(), 0

    def flush():
        while lit:
            out.append(min(127, len(lit)))
            out.extend(lit[:127])
            del lit[:127]
    while i < len(data):
        n = 1
        while i + n < len(data) and n < 130 and data[i + n] == data[i]:
            n += 1
        if n >= 3:
            flush()
            out.extend((n + 125, data[i]))
        else:
            lit.extend(data[i:i + n])
        i += n
    flush()
    out.append(0)
    return bytes(out)


def pack40(cs):
    # the color of a black cell doesn't matter: the one before it, for longer runs
    colors, last = [], BLACK
    for bits, col in cs:
        last = col if any(bits) else last
        colors.append(last << 4)
    return pack(b''.join(b for b, _ in cs)) + pack(bytes(colors))


def pack80(cs):
    """tiles, two sets of 256: a space ($20) is blank in both, so the
    KERNAL's clear is too, whatever set it's in"""
    blank = bytes(8)
    sets = [[None] * 256, [None] * 256]
    sets[0][32] = sets[1][32] = blank
    free = [(b, i) for b in (0, 1) for i in range(256) if i != 32]
    where = {blank: (0, 32)}
    chars, attrs, last = [], [], 0
    for bits, col in cs:
        rev = 0
        if bits not in where:
            inv = bytes(b ^ 255 for b in bits)
            if inv in where:
                bits, rev = inv, 0x40
            else:
                if not free:
                    free = None
                    break
                b, i = free.pop(0)
                sets[b][i] = bits
                where[bits] = (b, i)
        b, i = where[bits]
        chars.append(i)
        if bits != blank or rev:
            last = b << 7 | rev | VDCCOL[col]
            attrs.append(last)
        else:
            attrs.append(last & 0x0f)
    n = len({b for b, _ in cs})
    if free is None:
        sys.exit(f'splash80: {n} different cells: more than the VDC\'s two character sets hold (511)')
    print(f'splash80: {510 - len(free)} characters of 510')
    font = b''.join(t or blank for st in sets for t in st)
    return pack(font) + pack(bytes(chars)) + pack(bytes(attrs))


def preview(s, cs, path, rgb):
    im = Image.new('RGB', (s.w, 200))
    for k, (bits, col) in enumerate(cs):
        fg = tuple(bytes.fromhex(rgb(col)))
        for y in range(8):
            for x in range(8):
                if bits[y] >> (7 - x) & 1:
                    im.putpixel((k % (s.w // 8) * 8 + x, k // (s.w // 8) * 8 + y), fg)
    im.resize((1280, 960 if s.sx == 2 else 800), Image.NEAREST).save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--preview', metavar='DIR')
    a = ap.parse_args()
    asm = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'asm')
    for n, scene, packer, rgb in ((40, scene40, pack40, lambda c: VICRGB[c]),
                                  (80, scene80, pack80, lambda c: RGBI[VDCCOL[c]])):
        s = scene()
        cs = cells(s, f'splash{n}')
        if a.preview:
            preview(s, cs, os.path.join(a.preview, f'splash{n}.png'), rgb)
        data = packer(cs)
        with open(os.path.join(asm, f'splash{n}.dat'), 'wb') as f:
            f.write(data)
        print(f'splash{n}.dat: {len(data)} bytes')


if __name__ == '__main__':
    main()
