"""memory_map_svg.py: draw docs/images/memory-map.svg, Image BBS 128's memory
in banks 0 and 1, in the style of docs/images/amp27-*.svg.

    python3 tools/memory_map_svg.py docs/images/memory-map.svg

The sizes in the BASIC areas are a live reading (below); the rest comes from
asm/equates.asm (prgstart, textop, varstart, vartop, the module addresses)."""
import sys

out = sys.argv[1]
W, H = 760, 300
X0, XW = 70, 660          # 64K across 660 px
K = XW / 0x10000
SANS = 'Helvetica, Arial, sans-serif'
MONO = 'Courier New, Courier, monospace'
INK, GREY, LINE = '#1a1a1a', '#555555', '#444444'
C_COMMON, C_PROG, C_VARS, C_ARR, C_STR, C_MOD, C_FREE, C_HIDDEN = (
    '#c9d6e3', '#8fb3d9', '#f2b36b', '#e8c07a', '#c9a6e3', '#a8d5a2', '#ffffff', '#e6e6e6')

# a live reading (the LtK test BBS at i.main, 11/30/2026, with bank1-hidden-top:
# vartop $c000, the modules in bank 1's hidden top)
txttab, txtend, maxmem0 = 0x4001, 0x612f, 0xc000
# 12/18/2026: the variables and arrays moved up 2K, over the local variables
vartab, arytab, strend, fretop, memsiz = 0x4800, 0x4eb3, 0x53e5, 0xb721, 0xc000

s = []
def x(a): return X0 + a * K
def esc(t): return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def text(xx, yy, t, size=11, anchor='start', fill=INK, font=SANS, bold=False):
    b = ' font-weight="bold"' if bold else ''
    s.append(f'<text x="{xx:.1f}" y="{yy:.1f}" font-family="{font}" font-size="{size}" '
             f'text-anchor="{anchor}" fill="{fill}"{b}>{esc(t)}</text>')
def rect(x1, y, x2, h, fill, dash=False):
    d = ' stroke-dasharray="3,2"' if dash else ''
    s.append(f'<rect x="{x1:.1f}" y="{y}" width="{x2 - x1:.1f}" height="{h}" fill="{fill}" '
             f'stroke="{LINE}" stroke-width="1"{d}/>')
def line(x1, y1, x2, y2, color=LINE, w=1, dash=False):
    d = ' stroke-dasharray="3,2"' if dash else ''
    s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{w}"{d}/>')
def seg(a, b, y, h, fill, label='', font=SANS, size=11, fg=INK, dash=False, line2='', font2=SANS):
    rect(x(a), y, x(b), h, fill, dash)
    cx = (x(a) + x(b)) / 2
    if label and line2:
        text(cx, y + h / 2 - 2, label, size=size, anchor='middle', font=font, fill=fg)
        text(cx, y + h / 2 + 11, line2, size=size - 0.5, anchor='middle', font=font2, fill=GREY)
    elif label:
        text(cx, y + h / 2 + 4, label, size=size, anchor='middle', font=font, fill=fg)
def axis(y, addrs):
    for a in addrs:
        xx = x(min(a, 0x10000))
        line(xx, y, xx, y + 5)
        text(xx, y + 16, f'${min(a, 0xffff):04x}' if a < 0x10000 else '$ffff', size=10, anchor='middle', font=MONO, fill=GREY)
def pointer(a, y, name, row, up=False, anchor='middle', dx=0):
    """a marker at address a on a bar edge at y; its name on label row `row`"""
    xx = x(a)
    if up:
        ly = y - 8 - 12 * row
        line(xx, y, xx, ly + 3, '#2a6f2a', 1.5)
        if dx:
            line(xx, ly + 3, xx + dx, ly + 3, '#2a6f2a', 1)
        text(xx + dx + (3 if anchor == 'start' else -3 if anchor == 'end' else 0), ly, name, size=10, anchor=anchor, font=MONO, fill='#2a6f2a', bold=True)
    else:
        ly = y + 14 + 12 * row
        line(xx, y, xx, ly - 9, '#2a6f2a', 1.5)
        text(xx, ly, name, size=10, anchor='middle', font=MONO, fill='#2a6f2a', bold=True)

s.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
s.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')

# legend
lx = 20
for fill, name in ((C_COMMON, 'common RAM (bank 0)'), (C_PROG, 'program'), (C_VARS, 'variables, arrays'),
                   (C_STR, 'strings'), (C_MOD, 'parked ML modules'), (C_FREE, 'free'), (C_HIDDEN, 'hidden')):
    rect(lx, 8, lx + 14, 12, fill)
    text(lx + 19, 18, name, size=10.5)
    lx += 19 + len(name) * 5.6 + 16

BH = 40
# bank 0
y0 = 70
text(20, y0 + 25, 'bank 0', size=12, bold=True)
seg(0x0000, 0x4000, y0, BH, C_COMMON, 'common', size=10.5, line2="zero page, screens, low ML")
seg(txttab, txtend, y0, BH, C_PROG, 'im + module')
seg(txtend, maxmem0, y0, BH, C_FREE, 'free: P=', fg=GREY)
seg(0xc000, 0x10000, y0, BH, C_COMMON, 'common: resident ML', size=10.5, line2='$c000-$feff', font2=MONO)
pointer(txttab, y0, 'txttab', 0, up=True)
pointer(txtend, y0, 'txtend ($1210)', 0, up=True)
pointer(maxmem0, y0, 'maxmem0 ($1212)', 0, up=True)

# bank 1
y1 = 190
text(20, y1 + 25, 'bank 1', size=12, bold=True)
seg(0x0000, 0x4000, y1, BH, C_HIDDEN, 'hidden', size=10.5, fg=GREY, dash=True, line2="bank 0's common RAM")
seg(0x4000, vartab, y1, BH, C_FREE)	# local variables: locals.asm
pointer(0x4000, y1, 'locals', 0, up=True)
seg(vartab, arytab, y1, BH, C_VARS)
seg(arytab, strend, y1, BH, C_ARR)
seg(strend, fretop, y1, BH, C_FREE, 'free: V=', fg=GREY)
seg(fretop, memsiz, y1, BH, C_STR)	# (too narrow to label: the legend has it)
# 11/30/2026: the modules wait in bank 1's own top, which the common RAM
# hides from BASIC; hiswap (asm/hiswap.asm) swaps them in at $1c00
seg(0xc000, 0xf000, y1, BH, C_MOD, 'parked modules', size=10.5, dash=True, line2='swapped in: hiswap')
seg(0xf000, 0x10000, y1, BH, C_HIDDEN, 'unused', size=10, fg=GREY, dash=True)
pointer(vartab, y1, 'vartab ($4800)', 3, up=True, anchor='end', dx=-14)
pointer(arytab, y1, 'arytab', 2, up=True, anchor='start', dx=14)
pointer(strend, y1, 'strend', 1, up=True, anchor='start', dx=14)
pointer(fretop, y1, 'fretop', 1, up=True, anchor='end', dx=-14)
pointer(memsiz, y1, 'memsiz', 1, up=True, anchor='start', dx=14)

# the common areas: bank 0's RAM, whichever bank is selected

# address axes
axis(y0 + BH + 2, (0x0000, 0x4000, 0xc000, 0x10000))
axis(y1 + BH + 2, (0x0000, 0x4000, 0xc000, 0xf000, 0x10000))

# notes
ny = y1 + BH + 46
text(20, ny, 'rcr_shared ($d506 = $0f): 16K of common RAM at the bottom and the top. BASIC gets bank 0\'s $4000-$bfff',
     size=10.5, fill=GREY)
text(20, ny + 15, "(32K) for the program and bank 1's $4000-$bfff (32K) for its variables; the modules wait in bank 1's hidden top.",
     size=10.5, fill=GREY)
s.append('</svg>')
open(out, 'w').write('\n'.join(s) + '\n')
print(out)
