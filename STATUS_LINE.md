# The status area

The bottom of the sysop's screen: the lightbar (row 16), the screen mask's
caller information (rows 17-21), and three status rows (22-24). Rows 16-23
show while the screen mask is on; row 24 always shows. Rows are counted
from 0 and columns from 0, as `&,69` takes them.

In 40 columns everything is on the VIC screen. In 80 columns the VDC shows
the same left half (columns 0-39, copied from the VIC by `vdcstat`) and a
right half of its own (columns 40-79), drawn by the ML (`asm/status.asm`)
and, for the system box, by `sub.display`.

The left half stays on the VIC screen in 80 columns too: the IRQ writes
its indicators, the clock and the lightbar there, and the VDC can't be
written from an interrupt. `vdcstat` copies a row that changed, every 8
jiffies. Text `&,69` puts on one of these rows (16-24, columns 0-39) is
copied at once since 11/30/2026 (`dispstr` calls `vdcsrow` for its row:
24, and 16-23 with the mask on), not up to 8 jiffies later; on console
rows and the right half `&,69` draws straight on the VDC.

## 40 columns

```
row 22   C=00000 N=000 I=000 A=0    Image BBS 128   (on a Lt. Kernal: LtK station 1)
row 23   R           V=00000  L=00000           T
row 24    Sun Nov 15, 2026 12:51:39 PMOAGF 00:00✓
```

## 80 columns

```
rows 17-20, right half (the system box):
         Errors 22/22
         Stack  219
         Buffer 000/127
         LtK    station 1   (on a Lt. Kernal only)
row 22   C=00000 N=000 U=21 I=79 P=10924 V=07229 L=04232 sub.modem          Image BBS 128
row 23   R<--------- receive, 38 ---------->  <--------- transmit, 38 --------->T
row 24    Sun Nov 15, 2026 12:51:39 PM     00:00  Abt Pau Dsk GC  Swp Lck Ovr Flo Int Car
```

The system box's labels are reversed light gray and its values plain gray.
On a Lt. Kernal, `sub.display` shows the station: the host adapter's port
(0-15, `ltkprt`, which `lockinit` reads at boot), so each station's screen
says which it is. In 80 columns it's the system box's row 20; in 40
columns it takes `Image BBS 128`'s place on row 22, until `&,9` puts the
caller's computer type there.
Row 22's right half carries on the reversed bar of its left half.

## The `=` fields

| Field | Row, columns | Shows | Drawn by |
|---|---|---|---|
| `C=` | 22, 2-6 | Total calls to the BBS (`ca`, saved in `e.stats`; one more at each logon, `i/lo.on` 4113) | `sub.display`, `i/lo.idle` 4026 |
| `N=` | 22, 10-12 | Calls since the BBS was started (`cn`, one more at each logon, `i/lo.on` 4174; not saved, so 0 after a restart) | same |
| `U=` | 22, 14-23 with `I=` (idle screen) | System used: the percentage of today's log with a caller on (`st(21)`) | `i.lo` 3085-3087, after each call and each idle stretch |
| `I=` | (idle screen) | System idle: the rest of today's log (`st(22)`). `i/lo.automaint` reports the same two numbers as "System used x%, Idle y% this log" | same |
| `I=` | 22, 14-18 (caller online) | The caller's idle time: minutes, tens of seconds, seconds since the last key. At `idlemax` minutes the caller is logged off | the ML, every second while it waits for a key (`dspidle`, `getchr`) |
| `A=` | 22, 22 (caller online) | The caller's access group, 0-9 (`ac%`); the sysop's f-keys change it there (`t3fk*`) | `sub.display`, the ML |
| `P=` | 40: 23, 12-18 (Prg right on); 80: 22, 24-30 | Program space: bank 0's room left for BASIC text, `maxmem0 - txtend` ($1212 - $1210). It goes down as modules load | `trace2` / `trace80` (`asm/trace.asm`, `asm/status.asm`), between BASIC statements |
| `V=` | 40: 23, 12-18 (Prg right off) or 21-27 (on); 80: 22, 32-38 | Variable space: bank 1's free room between the arrays and the strings, `fretop - strend`. (Image 1.2's `M=`, all of free memory on the C64) | same |
| `L=` | 40: 23, 21-27 (Prg right off); 80: 22, 40-46 | The BASIC line running (`curlin`), while the lightbar's left Trc (check 24) is on; Ctrl pauses it | same |
| (module) | 80: 22, 48-63 | The last module loaded, without its drive prefix (up to 16 characters, unlabeled: ending at 63, a 16-character name doesn't run into &,9's window at 64-79; the wedge's `openroom` keeps it in `modname`) | `r80_mod` (`asm/status.asm`) |
| `Buffer` | 80: 19, 41-54 | Bytes waiting in the RS-232 receive buffer, out of 127 | `r80_buf` |

In 40 columns, row 23 has room for two numbers only. The lightbar's
`Prg` right checkmark (page 4, check 49) picks which:

```
Prg right off:   R           V=07504  L=04232           T
Prg right on:    R           P=10924  V=07504           T
```

On, it shows program space with variable space, for watching memory as
modules load; the line isn't shown, though Ctrl still pauses the trace.
Changing it rewrites both cells at the next BASIC statement, and turning
it off shows `L=` with the last line run even if the trace is off. 80
columns show all three all the time, so the checkmark changes nothing
there. (`Prg`'s left checkmark, 48, is the Image 1.3 emulator: `im 128`
309 loads `im.emul13`, the im program the BBS runs; so the label, which
was `Em3`, is `Prg`: which program, and program space.)

The idle screen's mask and the caller-online mask draw different fields in
row 22's columns 14-23: `U=`/`I=` (system used and idle) at the idle
screen, `I=`/`A=` (the caller's idle time and access) while a caller is on.

## Colors: the color theme

The status area's colors come from the color theme (12/10/2026), which
the sysop sets in `IM` H, Color Theme (SYSOP_COMMANDS.md), and `im 128`
reads from `e.data` record 22 at boot. A theme is four colors:

| Color | Image's own | Where |
|---|---|---|
| Mask values | medium gray (12) | `&,69`'s color 12 on rows 16-24: the caller information's fields |
| Mask labels | light gray (15) | `&,69`'s color 15 on rows 16-24: `User`, `Last`, `Name`... |
| Lightbar | light gray (15) | row 16, every label but the highlighted one (`irq7h`) |
| Highlight | white (1) | row 16, the highlighted label; `&,69`'s color 1 on rows 16-24 (row 22's and 23's white bars) and row 24 (`irq1`) |

The chat page window's flash (row 22, columns 24-39; 64-79 in 80
columns) cycles through them: highlight, labels, values, background,
values, labels. Without a theme it is Image's own white and grays.

The ML keeps them at `thmtbl` ($1bf6-$1bf9, `asm/equates.asm`) and the
flash's six colors at `pagecol` ($1bfa-$1bff), in the low memory every
configuration sees. `&,69` (`thmmap`, `asm/ml.asm`) swaps colors 15, 12
and 1 for the theme's on rows 16-24 only, keeping bit 7 (reverse), so a
module that draws in the mask needs no change (all three through
`thmcol`; `irq1` draws row 24 in the highlight). Other colors are drawn as
given: the windows' cyan, PRIME's yellow. In 80 columns the VDC copies
the VIC's colors, and `status.asm`'s right half (Buffer, row 22's bar,
row 23's ends) goes through `thmcol` too, so both screens show the theme. The VDC
has no orange: the 128's screen editor shows VIC orange (8) as dark
purple (`vdccolor`, `asm/vdc.asm`), and so does Image.

## The 16-character window

`&,9` prints a variable, centered, in a 16-character window at the
right of row 22 (a number as text, as `str$` gives it without its leading
space: 11/27/2026; it was garbage before), while the screen mask is on: the caller's computer type when they log on (`co$`,
`sub.display`); chat mode uses it too. Its own text is `Image BBS 128`. In 40 columns it is
columns 24-39; in 80 columns, columns 64-79 (`btmvar` writes `btmwin`, and
the ML copies it there), as 24-39 hold `P=` and `V=`.

## Row 23: the receive and transmit windows

While the screen mask is on and the lightbar's right Dsr (check 61) is on,
each byte received scrolls in at the right of the receive window (after
`R`) and each byte sent at the right of the transmit window (before `T`).
In 40 columns each window is 10 characters (columns 1-10 and 29-38); in 80
columns, 38 (columns 1-38 and 41-78). Both RS-232 drivers call the same code
(`rs_rxwin`, `rs_txwin` in `asm/status.asm`).

## Row 24: date, time left and indicators

The date and time (columns 1-28) and the caller's time left (34-38, `MM:SS`)
are drawn by the IRQ. Column 0 has a check while the lightbar's left Asc
(check 16, ASCII translation) is off.

The indicators turn on and off through `draw_status_line` ($199f: .a = the
indicator, .x = 0 off or non-zero on). In 40 columns each is a reversed
letter in a fixed cell; where several share a cell, the first in this table
that is on shows. In 80 columns each has a three-letter label at column
40 + 4 × its number, blank while it's off.

| # | 80 columns | 40 columns | On while |
|--:|---|---|---|
| 0 | `Abt` | `A`, column 30 | output was aborted (`/`, space or Ctrl-C) |
| 1 | `Pau` | `P`, column 30 | output is paused: Ctrl-S, or NO SCROLL at the console (see below) |
| 2 | `Dsk` | `L`, column 30 | a load or save runs with the SwiftLink's interrupts off |
| 3 | `GC` | `G`, column 31 | garbage collection |
| 4 | `Swp` | `S`, column 31 | the ML swaps pages of memory (modules in and out) |
| 5 | `Lck` | `L`, column 31 | waiting for a Lt. Kernal lock another station has |
| 6 | `Ovr` | `O`, column 29 | the SwiftLink's receive buffer overran; stays on until logoff |
| 7 | `Flo` | `F`, column 32 | flow control: RTS dropped, the receive buffer is nearly full |
| 8 | `Int` | `I`, column 32 | the SwiftLink's interrupts are off |
| 9 | `Car` | a check, column 39 | carrier present |

The user port driver shows none of `Ovr`, `Flo` and `Int`, and `Dsk` is the
SwiftLink's only.

In 80 columns `draw_status_line` only marks an indicator; `stat_vdc`, from
`vdcstat` on the main line, draws the label later. One turned on and off
between two of its passes doesn't show: `Swp` never did, until
11/30/2026, when the swapper (`asm/hiswap.asm`) started calling
`stat_vdc` itself after turning it on. It shows while a module is swapped
in from bank 1's hidden top, and costs no measurable time
(`tests/standin/swaptime.bas`).

### Pausing output (`Pau`)

There are two ways to pause output, and `Pau` shows for both:

- **Ctrl-S**, typed by the caller or at the console, while output is
  running. Output holds until the next key. That key is then checked like
  any key typed during output: `/`, space or Ctrl-C abort the output (`Abt`),
  any other key just lets it go on. Ctrl-S is checked in `output`
  (`asm/chrio.asm`), and `pausecs` (`asm/status.asm`) waits for the key.
- **NO SCROLL** on the 128's keyboard (F8 in VICE's positional keymap; keypad
  `*` in the symbolic one). The KERNAL's keyscan sets `pause` ($0a21) when
  it's pressed and clears it when it's pressed again, or when any other key
  is pressed. That other key stays in the keyboard buffer for the BBS, so
  it may answer the prompt that comes next. Output to the screen checks the
  flag in `pausewt` (`asm/status.asm`), called from `out` and `outscn0`
  (`asm/shdlr.asm`) before each character. The caller's output holds too:
  each character goes to the screen before the modem (`outchr3`: `outscn0`,
  then `outmdm0`).

`Pau` is drawn as soon as the pause starts and cleared as soon as it ends.
In 80 columns, `pausedrw` doesn't wait for `vdcstat`'s next turn
(once every 8 jiffies on the main line) to draw it.

While NO SCROLL holds output, the wait keeps doing what `getchr` does
between keys:

- `vdcstat` keeps the 80-column status lines up to date, so the clock and
  the caller's time left keep counting. In 40 columns the IRQ draws them
  anyway.
- `carchk`: if the caller drops carrier or runs out of time, the pause ends
  by itself (`pause` cleared), so a station isn't left stuck behind a
  forgotten NO SCROLL.

Without this, the 128 editor's own print would wait for `pause` itself
(`$c734`), with nothing on the status line and the clock stopped.
