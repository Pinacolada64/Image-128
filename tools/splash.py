#!/usr/bin/env python3
"""splash.py: draw the splash screens (40 and 80 columns) and pack them for
asm/splash.asm.

    tools/splash.py [--preview DIR] [--doodle DIR]
    tools/splash.py --import FILE --design 1|2|3

Writes the pictures' .dat files in asm/, which are in git, so a build doesn't
need this (or Pillow): splash40.dat and splash80.dat are design 1 (the C128
and its modem), splash2-*.dat design 2 (the pyramid and the eagle) and
splash3-*.dat design 3 (the sphinx).

--preview also writes them as .png files in DIR. --doodle writes the
40-column ones as Doodle files, "ddsplash 1.prg" and so on, to
load and change in Doodle on a C64. --import packs a changed one as the design's
40-column .dat file, in place of the one drawn here; it lasts until this
is run again without --import, which draws them all.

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
  splash2-80b.dat: design 2 as a VDC bitmap, for 64K of VDC RAM: the bitmap
                (16000), the attributes (2000)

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
        a = round(x * self.sx)
        b = max(a + 1, round((x + w) * self.sx))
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


def title(s, y=2, k=1, left=8):
    """k: its size (1 is 304 by 54); left: its left edge. The C='s flags, light
    blue and red, have to meet between two rows of cells: y + 22k a multiple of 8"""
    X = lambda x: left + (x - 8) * k
    Y = lambda v: y + v * k
    # (as on the cover, the C goes on past its center, a quarter of its radius)
    s.poly(arc(X(22.5), Y(22), 14.5 * k, 15 * k, -76, -284) + arc(X(22.5), Y(22), 8 * k, 8 * k, 64, 296), LBLUE)
    if k == 1:
        s.rect(24, y + 14, 3, 16, BLACK)     # its lips clear of the flags' cells
    s.poly([(X(27), Y(15)), (X(40), Y(15)), (X(34), Y(21)), (X(27), Y(21))], LBLUE)
    s.poly([(X(27), Y(23)), (X(34), Y(23)), (X(40), Y(29)), (X(27), Y(29))], RED)
    x = 48
    for c, w in (('I', 6), ('M', 22), ('A', 20), ('G', 20), ('E', 13), (' ', 7), ('B', 16), ('B', 16), ('S', 15)):
        if c != ' ':
            s.paint(s.mask(lambda d, P: letter(d, P, c, X(x), Y(11), w * k, 22 * k, 6 * k)), LBLUE)
        x += w + 2
    s.rect(X(48), round(Y(38)), 156 * k, 2, LBLUE)
    # the hollow 128: the solid shape's edge, 1 pixel wide (2 in 80 columns,
    # whose pixels are half as wide)
    m = s.mask(lambda d, P: digits(d, P, X(213), y, .203 * k))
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


def credits(s, row):
    """the names: 6 rows in 40 columns, 5 in 80"""
    if s.sx == 1:
        s.text('WRITTEN BY', row, CYAN)
        s.text('RAY KELM * JOHN MOORE', row + 1, WHITE)
        s.text('JACK FOLLOWAY * LARRY HEDMAN', row + 2, WHITE)
        s.text('WITH CONTRIBUTIONS FROM', row + 3, CYAN)
        s.text('RYAN SHERWOOD * AL DEROSA', row + 4, LGRAY)
        s.text('BOB LEARY * FRED DART * JOHN FINLAY', row + 5, LGRAY)
    else:
        s.text('WRITTEN BY', row, CYAN)
        s.text('RAY KELM * JOHN MOORE * JACK FOLLOWAY * LARRY HEDMAN', row + 1, WHITE)
        s.text('WITH CONTRIBUTIONS FROM', row + 3, CYAN)
        s.text('RYAN SHERWOOD * AL DEROSA * BOB LEARY * FRED DART * JOHN FINLAY', row + 4, LGRAY)


def scene1(sx):
    s = Screen(sx)
    title(s)
    picture(s)
    if sx == 1:
        s.text('IMAGE BBS, THE NEXT GENERATION...', 16, WHITE)
        s.text('FOR THE COMMODORE 128!', 17, WHITE)
    else:
        s.text('IMAGE BBS, THE NEXT GENERATION... FOR THE COMMODORE 128!', 17, WHITE)
    s.rect(8, 147, 304, 1, PURPLE)
    credits(s, 19)
    return s


# ----- design 2: the back of the dollar bill, and Image 1.2's title screen
# (its stone panels had the ankh, pyramid, crook and flail, ducks, eye and djed)
GLYPHS = {
    'ankh': """
......####......
.....##..##.....
.....#....#.....
.....#....#.....
.....##..##.....
......#..#......
..############..
..############..
.......##.......
.......##.......
.......##.......
.......##.......""",
    'pyramid': """
................
.......##.......
......#..#......
.....#.##.#.....
.....#....#.....
....#.##.#.#....
...#........#...
...#.##.##..#...
..#..........#..
.#..##.##.##..#.
.#............#.
################""",
    'crook': """
..####.....###..
.#....#...##.#..
.#....#..##..#..
......#.##.#.#.#
.....#.##..#.#.#
.....###...#.#.#
.....##....#.#.#
....####........
...##..##.......
..##....##......
.##......##.....
.#........#.....""",
    'eye': """
................
...########.....
.##........##...
................
...######.......
.##..##..###....
#...####....##..
.##..##...##..#.
...######.......
....#...##......
...##.....##..#.
...#........##..""",
    'duck': """
...###..........
..#.###.........
####.##.........
.....##.......##
.....##....####.
....##########..
...#########....
...########.....
....######......
.....#..#.......
.....#..#.......
....##.##.......""",
    'djed': """
...##########...
......####......
...##########...
......####......
...##########...
......####......
......#..#......
......#..#......
......#..#......
......#..#......
.....######.....
....########....""",
    'disk': """
..############..
..#..######..#..
..#..........#..
..#..........#..
..#...####...#..
..#..#....#..#..
..#..#....#...#.
..#...####...#..
..#....##....#..
..#....##....#..
..#....##....#..
..############..""",
    'phone': """
................
..############..
.##############.
####........####
####..####..####
###..######..###
....###..###....
...###.##.###...
..####.##.####..
..#####..#####..
..############..
..############..""",
}


def border(s, row, motto):
    """two rows of cells: a stone slab with the hieroglyphs cut into it, and
    the motto (16 characters) in the middle, in letters twice as high"""
    names = ['ankh', 'crook', 'pyramid', 'eye', 'disk', 'phone', 'duck', 'djed', 'pyramid', 'ankh']
    y = row * 8
    s.rect(0, y, 320, 16, LGRAY)
    for i, n in enumerate(names):
        x = 16 * i + (160 if i > 4 else 0)
        for dy, line in enumerate(GLYPHS[n].split()):
            for dx, c in enumerate(line):
                if c == '#':
                    s.rect(x + dx, y + 2 + dy, 1, 1, BLACK)
    for i, c in enumerate(motto):
        for dy, b in enumerate(FONT.get(c, bytes(8))):
            for dx in range(8):
                if b >> (7 - dx) & 1:
                    s.rect(96 + 8 * i + dx, y + 2 * dy + 1, 1, 2, BLACK)


# the stone's color, by row of cells
SAND = [YELLOW] * 9 + [ORANGE] * 4 + [BROWN] * 12


def pyramid(s, ax, top, base, cap=32):
    """sides at 45 degrees, so each row of cells has the same edges (few
    characters in 80 columns); its top `cap` lines are left off, for design 2's
    floating capstone and eye"""
    cut = top + cap
    def side(x0, x1, solid):
        """the courses of stone between two edges, each edge a function of y"""
        for y in range(cut, base):
            a, b = round(x0(y) * s.sx), round(x1(y) * s.sx)
            col = SAND[y // 8]
            for x in range(max(0, a), min(s.w, b)):
                course = y // 4
                joint = (x // s.sx + 4 * (course & 1)) % 8 == 0 and x % s.sx == 0
                on = y % 4 != 3 and not joint if solid else (x // s.sx + y) & 1 and y % 4 != 3
                if on:
                    s.im.putpixel((x, y), col)
    ridge = lambda y: ax + (y - top) / 2
    side(lambda y: ax - (y - top), ridge, True)
    side(ridge, lambda y: ax + (y - top), False)


def eye(s, ax, top):
    cy = top + 20
    for k in range(-7, 8):                   # the glory
        a = math.radians(-90 + k * 14)
        r0, r1 = 25, (42 if k % 2 else 34)
        s.line([(ax + r0 * 1.15 * math.cos(a), cy + r0 * math.sin(a)),
                (ax + r1 * 1.25 * math.cos(a), cy + r1 * math.sin(a))], YELLOW, s.sx)
    s.poly([(ax, top - 2), (ax + 29, top + 28), (ax - 29, top + 28)], BLACK)
    s.poly([(ax, top), (ax + 27, top + 27), (ax - 27, top + 27)], YELLOW)
    def lens(R, d, color):
        a, b = (s.mask(lambda dr, X: dr.polygon(X(arc(ax, cy + o, R, R, 0, 360)), fill=255)) for o in (d, -d))
        s.paint(ImageChops.darker(a, b), color)
    lens(20.5, 11.5, BLACK)
    lens(18.5, 11.5, YELLOW)
    s.ellipse(ax, cy, 5.5, 5.5, BLACK)
    s.ellipse(ax, cy, 3.5, 3.5, YELLOW)
    s.ellipse(ax, cy, 1.6, 1.6, BLACK)


def feather(s, x, y, ang, length, w, color):
    """a rounded feather from (x, y), black around it"""
    a = math.radians(ang)
    dx, dy = math.cos(a), math.sin(a)
    for g, c in ((1, BLACK), (0, color)):
        h = w / 2 + g
        ex, ey = x + dx * (length - w / 2), y + dy * (length - w / 2)
        s.poly([(x + dy * h, y - dx * h)] + arc(ex, ey, h, h, ang - 90, ang + 90, 16) + [(x - dy * h, y + dx * h)], c)


def eagle(s, cx, y):
    """an eagle displayed, looking to the right, 80 lines high"""
    for side in (1, -1):
        X = lambda x: cx + side * x
        A = lambda a: a if side == 1 else 180 - a
        # the flight feathers, the outermost first
        for bx, by, a, n in ((46, 14, -32, 25), (47, 17, -15, 27), (46, 21, 2, 27), (43, 24, 20, 27), (39, 26, 36, 27),
                             (34, 27, 50, 27), (28, 27, 62, 27), (22, 27, 73, 26), (16, 27, 82, 25)):
            feather(s, X(bx), y + by, A(a), n, 6.5, ORANGE)
        # the coverts, a shorter row over them, and the wing's leading edge
        for bx, by, a, n in ((44, 12, -28, 13), (43, 16, 4, 14), (38, 18, 32, 14), (31, 18, 54, 14), (24, 18, 70, 14), (17, 18, 80, 14)):
            feather(s, X(bx), y + by, A(a), n, 7, ORANGE)
        s.poly([(X(6), y + 24), (X(14), y + 13), (X(28), y + 6), (X(42), y + 3), (X(50), y + 6), (X(47), y + 14),
                (X(36), y + 18), (X(20), y + 22), (X(8), y + 36)], BLACK)
        s.poly([(X(6), y + 25), (X(15), y + 14.5), (X(29), y + 7.5), (X(42), y + 4.5), (X(48), y + 7), (X(45), y + 12.5),
                (X(35), y + 16.5), (X(20), y + 20.5), (X(8), y + 34)], ORANGE)
    for a in (116, 64, 103, 77, 90):         # the tail
        feather(s, cx, y + 50, a, 29, 7, WHITE)
    s.poly(arc(cx, y + 36, 14, 22, 0, 360), BLACK)
    s.poly(arc(cx, y + 36, 12.5, 20.5, 0, 360), BROWN)
    for side in (1, -1):                     # the legs and talons
        X = lambda x: cx + side * x
        s.poly([(X(4), y + 44), (X(12), y + 38), (X(25), y + 51), (X(20), y + 57)], BLACK)
        s.poly([(X(5), y + 44), (X(11), y + 40), (X(24), y + 51), (X(20), y + 55)], BROWN)
    # the shield, in the C='s colors: cells of its own
    s.rect(cx - 9, y + 23, 18, 26, BLACK)
    s.rect(cx - 8, y + 24, 16, 7, LBLUE)
    s.poly([(cx - 8, y + 32), (cx + 8, y + 32), (cx + 8, y + 41), (cx, y + 48), (cx - 8, y + 41)], RED)
    for x in (-5, -1, 3):
        s.rect(cx + x, y + 32, 2, 16, BLACK)
    # the head, white, and the beak
    s.poly([(cx - 8, y + 21), (cx - 8, y + 9)] + arc(cx, y + 8, 8, 8, 180, 345) +
           [(cx + 7, y + 13), (cx + 8, y + 22), (cx + 3, y + 19.5), (cx, y + 23), (cx - 4, y + 19.5)], WHITE)
    s.rect(cx + 2, y + 6, 2, 2, BLACK)
    s.rect(cx + 8, y + 5, 12, 11, BLACK)
    s.poly([(cx + 8, y + 6), (cx + 13, y + 6), (cx + 17, y + 9), (cx + 17, y + 14), (cx + 14, y + 11), (cx + 8, y + 11.5)], YELLOW)


def talon(s, x, y):
    s.rect(x - 7, y, 14, 8, BLACK)
    s.rect(x - 5, y, 10, 2, YELLOW)
    for dx in (-6, -1, 4):
        s.rect(x + dx, y + 1, 2, 7, YELLOW)


def little128(s, x, y):
    """48 by 16"""
    s.rect(x - 1, y, 50, 16, BLACK)
    s.poly([(x + 3, y), (x + 45, y), (x + 48, y + 13), (x, y + 13)], LGRAY)
    s.rect(x, y + 14, 48, 2, LGRAY)
    s.rect(x + 6, y + 1, 36, 1, BLACK)
    for r in range(3):
        for i in range(13):
            s.rect(x + 5 + 2 * i, y + 3 + 3 * r, 1, 2, BLACK)
        for i in range(4):
            s.rect(x + 34 + 2 * i, y + 3 + 3 * r, 1, 2, BLACK)


def plug(s, x, y):
    """an Ethernet plug, its contacts to the left and its cable off to the right"""
    s.rect(x - 1, y - 1, 26, 16, BLACK)
    s.rect(x, y, 22, 14, CYAN)
    for i in range(6):
        s.rect(x, y + 2 + 2 * i, 7, 1, BLACK)
    s.rect(x + 10, y + 4, 9, 6, BLACK)       # the clip
    s.rect(x + 11, y + 5, 11, 4, CYAN)
    s.rect(x + 22, y + 4, 6, 6, CYAN)
    pts = [(a, y + 7 - 4 * math.sin((a - x - 28) / 5)) for a in range(x + 28, 321)]
    for o in (0, 1):
        s.line([(a, b + o) for a, b in pts], CYAN, s.sx)


def picture2(s):
    pyramid(s, 64, 24, 120)
    eye(s, 64, 24)
    s.rect(0, 119, 168, 1, BROWN)
    title(s, 1, .68, 107.7)
    ex = 240
    little128(s, 176, 104)
    eagle(s, ex, 40)
    plug(s, 260, 104)
    talon(s, ex - 23, 96)
    talon(s, ex + 25, 96)
    stars(s)


def stars(s, bottom=14):
    """in cells with nothing else in them"""
    for i in range(60):
        x, y = (i * 97 + 13) % 40 * 8, (i * 53) % bottom * 8
        if not s.im.crop((x * s.sx, y, (x + 8) * s.sx, y + 8)).getbbox():
            s.rect(x + 3, y + 4, 1 / s.sx, 1, WHITE if i % 3 else LGRAY)


def below(s, motto):
    """designs 2 and 3: the border, the tagline and the names"""
    border(s, 15, motto)
    if s.sx == 1:
        s.text('IMAGE BBS, THE NEXT GENERATION...', 17, WHITE)
        s.text('FOR THE COMMODORE 128!', 18, WHITE)
        credits(s, 19)
    else:
        s.text('IMAGE BBS, THE NEXT GENERATION... FOR THE COMMODORE 128!', 18, WHITE)
        credits(s, 20)


def scene2(sx):
    s = Screen(sx)
    picture2(s)
    below(s, 'E PLURIBUS MODEM')
    return s


# ----- design 3: a sphinx, a paw on the C128 and a paw on the modem
def sphinx(s, cx, y):
    """from the front, 80 lines high; cx and y on cell edges. The face is 4
    cells wide with the headdress around it, so each keeps its color"""
    mirror = lambda pts: pts + [(2 * cx - a, b) for a, b in reversed(pts)]
    # the lion's tail, behind, and its haunches
    curl = ([(cx + 58, y + 50)] + arc(cx + 66, y + 38, 8, 12, 100, 0, 16) + arc(cx + 68, y + 28, 6, 10, 0, -110, 16))
    for a, b in zip(curl, curl[1:]):
        for k in range(8):
            s.ellipse(a[0] + (b[0] - a[0]) * k / 8, a[1] + (b[1] - a[1]) * k / 8, 1.7, 1.7, BROWN)
    s.poly([(cx + 68, y + 15), (cx + 62, y + 14), (cx + 55, y + 18), (cx + 53, y + 25), (cx + 58, y + 24), (cx + 63, y + 22)], ORANGE)
    for side in (1, -1):
        s.ellipse(cx + side * 49, y + 53, 18, 18, BLACK)
        s.ellipse(cx + side * 49, y + 53, 16.5, 16.5, BROWN)
    # the body: weathered stone, in layers
    s.poly(mirror([(cx - 14, y + 34), (cx - 34, y + 38), (cx - 50, y + 46), (cx - 57, y + 58), (cx - 58, y + 80)]), BLACK)
    s.poly(mirror([(cx - 14, y + 36), (cx - 34, y + 40), (cx - 48, y + 48), (cx - 55, y + 59), (cx - 56, y + 80)]), BROWN)
    for i, ly in enumerate((51, 57, 62, 67, 72, 77)):
        for k in range(-7, 7):
            if (k * 5 + i * 3) % 7 > 1:
                s.rect(cx + 8 * k, y + ly, 8, 1, BLACK)
    # the headdress: its hood, then the two lappets on the chest
    hood = [(cx, y), (cx - 11, y + 1), (cx - 19, y + 6), (cx - 23, y + 14), (cx - 28, y + 28), (cx - 35, y + 42),
            (cx - 31, y + 45), (cx - 16, y + 45)]
    s.poly(mirror([(a - 1.5 if a < cx else a, b) for a, b in hood[:-1]] + [(cx - 14, y + 47)]), BLACK)
    s.poly(mirror(hood), YELLOW)
    for side in (1, -1):
        X = lambda x: cx + side * x
        s.poly([(X(15), y + 40), (X(33), y + 40), (X(26), y + 57), (X(15), y + 57)], BLACK)
        s.poly([(X(16), y + 40), (X(31), y + 42), (X(24.5), y + 55), (X(16), y + 55)], YELLOW)
    for ly in range(17, 56, 4):              # its stripes
        s.rect(cx - 36, y + ly + 2, 20, 1, BLACK)
        s.rect(cx + 16, y + ly + 2, 20, 1, BLACK)
    for x in (-10, -5, 5, 10):               # over the top of the head
        s.line([(cx + x * .7, y + 1), (cx + x * 1.4, y + 9)], BLACK, s.sx)
    s.rect(cx - 21, y + 10, 42, 1, BLACK)    # the headband
    s.rect(cx - 21, y + 14, 42, 1, BLACK)
    # the cobra on it
    s.rect(cx - 4, y + 3, 8, 12, BLACK)
    s.ellipse(cx, y + 6, 3, 3, YELLOW)
    s.rect(cx - 1, y + 8, 2, 7, YELLOW)
    # the face
    s.rect(cx - 16, y + 16, 32, 32, BLACK)
    s.poly(mirror([(cx - 15, y + 16), (cx - 15, y + 30), (cx - 12, y + 39), (cx - 6, y + 45), (cx, y + 46)]), ORANGE)
    for side in (1, -1):
        X = lambda x: cx + side * x
        s.line([(X(3), y + 20), (X(7), y + 18), (X(13), y + 20)], BLACK, s.sx)          # the brow
        s.poly([(X(3), y + 26), (X(6), y + 22.5), (X(10), y + 22.5), (X(13), y + 25.5), (X(9), y + 28), (X(5), y + 28)], BLACK)
        s.poly([(X(4.5), y + 26), (X(6.5), y + 24), (X(9.5), y + 24), (X(11.5), y + 25.6), (X(8.5), y + 27), (X(5.5), y + 27)], ORANGE)
        s.ellipse(X(8), y + 25.3, 1.6, 1.8, BLACK)
        s.line([(X(12), y + 26), (X(15), y + 26)], BLACK, s.sx)                          # the kohl
        s.line([(X(1.5), y + 27), (X(3), y + 33)], BLACK, 1)                             # the nose
        s.line([(X(0), y + 34), (X(3), y + 33)], BLACK, 1)
        s.line([(X(0), y + 39), (X(4), y + 38), (X(7), y + 36.5)], BLACK, s.sx)          # and the smile
    # the beard
    s.poly([(cx - 5, y + 45), (cx + 5, y + 45), (cx + 6, y + 63), (cx - 6, y + 63)], BLACK)
    s.poly([(cx - 3.5, y + 48), (cx + 3.5, y + 48), (cx + 4, y + 62), (cx - 4, y + 62)], YELLOW)
    for ly in (50, 53, 56, 59):
        s.rect(cx - 4, y + ly, 8, 1, BLACK)


def paw(s, x, y):
    """3 cells wide and 2 high, over the top of what it holds"""
    s.rect(x, y, 24, 16, BLACK)
    s.poly([(x + 1, y), (x + 23, y), (x + 23, y + 8), (x + 1, y + 8)], ORANGE)
    for i in range(3):                       # the toes, and a claw on each
        c = x + 4.5 + 7.5 * i
        s.poly(arc(c, y + 9.5, 3.9, 4.8, 0, 360), ORANGE)
        s.rect(c - .5, y + 11, 1, 4, BLACK)
        if i:
            s.rect(c - 4, y + 8, 1 / s.sx, 7, BLACK)
    s.rect(x, y, 2, 1, BLACK)
    s.rect(x + 22, y, 2, 1, BLACK)


def wide128(s, x, y):
    """80 by 24"""
    s.rect(x - 1, y, 82, 24, BLACK)
    s.poly([(x + 3, y), (x + 77, y), (x + 80, y + 20), (x, y + 20)], LGRAY)
    s.rect(x, y + 21, 80, 3, LGRAY)
    for i in range(2):
        s.rect(x + 6, y + 1 + 2 * i, 68, 1, BLACK)
    for r in range(4):
        n = 16 if r < 3 else 13
        for i in range(n):
            s.rect(x + 6 + 3 * i, y + 6 + 3 * r, 2, 2, BLACK)
        for i in range(4):
            s.rect(x + 60 + 3 * i, y + 6 + 3 * r, 2, 2, BLACK)
    s.rect(x + 15, y + 18, 24, 1, BLACK)


def scene3(sx):
    s = Screen(sx)
    for ax in (28, 292):
        pyramid(s, ax, 56, 120, 0)
    s.ellipse(28, 20, 13, 13, WHITE)         # the moon
    s.ellipse(34, 17, 11.5, 11.5, BLACK)
    title(s, 1, .68, 59.7)
    sphinx(s, 160, 40)
    wide128(s, 72, 96)
    s.rect(167, 95, 66, 25, BLACK)
    modem(s, 168, 96, 64)
    s.rect(152, 112, 16, 8, BLACK)           # the cable between them
    s.rect(152, 114, 16, 1, GRAY)
    paw(s, 104, 88)
    paw(s, 192, 88)
    stars(s)
    below(s, 'ANSWER THE MODEM')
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


def fit80(cs, name, limit=510):
    """design 2 has more different cells than the VDC has characters: the ones
    most like another (reversed counts) become it, those that change the
    fewest pixels on the screen first. The title and the text are left alone"""
    use, keep = {}, set()
    for k, (bits, _) in enumerate(cs):
        inv = bytes(b ^ 255 for b in bits)
        t = min(bits, inv)
        use[t] = use.get(t, 0) + 1
        if k // 80 >= 15 or (k // 80 < 5 and k % 80 >= 24) or not any(t):
            keep.add(t)
    if len(use) - 1 <= limit:
        return cs
    tiles = {t: int.from_bytes(t, 'big') for t in use}
    full, to, changed = (1 << 64) - 1, {}, 0
    near = lambda a, b: min((tiles[a] ^ tiles[b]).bit_count(), (tiles[a] ^ tiles[b] ^ full).bit_count())
    best = {}
    while len(tiles) - 1 > limit:
        for t in tiles:
            if t not in keep and (t not in best or best[t][1] not in tiles):
                best[t] = min((near(t, o), o) for o in tiles if o != t and any(o))
        t = min((t for t in tiles if t not in keep), key=lambda t: (best[t][0] * use[t], t))
        d, o = best[t]
        changed += d * use[t]
        to[t] = o
        use[o] += use[t]
        del tiles[t]
    out = []
    for bits, col in cs:
        inv = bytes(b ^ 255 for b in bits)
        t = min(bits, inv)
        while t in to:
            t = to[t]
        if t not in (bits, inv):
            ti = bytes(b ^ 255 for b in t)
            a, b, c = (int.from_bytes(q, 'big') for q in (bits, t, ti))
            bits = t if (a ^ b).bit_count() <= (a ^ c).bit_count() else ti
        out.append((bits, col))
    print(f'{name}: {len(to)} characters replaced by one like them, {changed} pixels of 128000 changed')
    return out


def doodle(cs):
    """a Doodle file: loads at $5c00; the colors (1000, then 24 not used), then
    the bitmap at $6000 (8000, then 192 not used)"""
    return (b'\x00\x5c' + bytes(col << 4 for _, col in cs) + bytes(24) + b''.join(b for b, _ in cs) + bytes(192))


def undoodle(data):
    """a Doodle file as splash40.dat has it. (Some have more after the bitmap)"""
    if data[:2] != b'\x00\x5c' or len(data) < 2 + 1024 + 8000:
        sys.exit('not a Doodle file: it should load at $5c00 and be 9026 bytes or more')
    return pack(data[1026:9026]) + pack(data[2:1002])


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


def pack80b(cs):
    """a 640x200 VDC bitmap, for 64K of VDC RAM: line by line, then a color
    for each cell"""
    return (pack(b''.join(bytes(cs[r * 80 + c][0][y] for c in range(80)) for r in range(25) for y in range(8))) +
            pack(bytes(VDCCOL[col] for _, col in cs)))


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
    ap.add_argument('--preview', metavar='DIR', help='also write .png files')
    ap.add_argument('--doodle', metavar='DIR', help='also write the 40-column pictures as Doodle files')
    ap.add_argument('--import', metavar='FILE', dest='imported', help='a Doodle file to use for a 40-column picture')
    ap.add_argument('--design', type=int, choices=(1, 2, 3), help='which design --import is for')
    a = ap.parse_args()
    if bool(a.imported) != bool(a.design):
        ap.error('--import and --design go together')
    asm = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'asm')
    if a.imported:
        name = f"splash{('', '2-', '3-')[a.design - 1]}40.dat"
        with open(a.imported, 'rb') as f:
            data = undoodle(f.read())
        with open(os.path.join(asm, name), 'wb') as f:
            f.write(data)
        print(f'{name}: {len(data)} bytes, from {a.imported}')
        return
    for design, scene in (('', scene1), ('2-', scene2), ('3-', scene3)):
        for n, packer, rgb in ((40, pack40, lambda c: VICRGB[c]), (80, pack80, lambda c: RGBI[VDCCOL[c]])):
            name = f'splash{design}{n}'
            s = scene(n // 40)
            cs = cells(s, name)
            if n == 80 and design == '2-':       # as a bitmap too, to compare
                data = pack80b(cs)
                with open(os.path.join(asm, name + 'b.dat'), 'wb') as f:
                    f.write(data)
                print(f'{name}b.dat: {len(data)} bytes')
            if n == 80:
                cs = fit80(cs, name)
            if a.preview:
                preview(s, cs, os.path.join(a.preview, name + '.png'), rgb)
            if a.doodle and n == 40:
                with open(os.path.join(a.doodle, f"ddsplash {design[:1] or 1}.prg"), 'wb') as f:
                    f.write(doodle(cs))
            data = packer(cs)
            with open(os.path.join(asm, name + '.dat'), 'wb') as f:
                f.write(data)
            print(f'{name}.dat: {len(data)} bytes')


if __name__ == '__main__':
    main()
