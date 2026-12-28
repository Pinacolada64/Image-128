# Stand-in test programs

Small BASIC programs that run in place of `im 128`, to try one part of
the ML without the whole BBS. `tools/standin.sh` makes a test disk from
one: it writes the program as `im 128` on a copy of `build/image128.d81`,
so the boot loads the ML and RUNs it.

```
asm/build.sh
tools/standin.sh tests/standin/fkey-macros.bas
x128 -80col -drive8type 1581 -autostart-warp -autostart "build/standin-fkey-macros.d81:boot 128"
```

They're petcat source (BASIC 7.0), not C64List: `chr$(92)` for `£`, no
`{sym:...}`.

| Program | Tries |
|---|---|
| `scroll.bas` | scrolling, and wrapping a long line at the screen's width |
| `mask.bas` | the screen mask on and off (`&,18`), console text scrolling and wrapping underneath |
| `center.bas` | `&,15,7` (`center.asm`): strings centered for `ll%`, an explicit width and another variable, with colors and MCI commands (`£$`, `£%` with `£#`, `£v`, `£o`, two pounds, a pound before a non-command, `£a`), centered twice, too wide, no `ll%`, a number variable; and the MCI tab at the screen's column (`local` 1) and the caller's (`local` 0, the Loc checkmark on so `carchk` lets output through without a carrier: `ll%` 80 reaches column 50, `ll%` 40 doesn't). Lists failures, then "done 0 failed" |
| `centerlen.bas` | `i.test calls` 71's two lengths (12/12/2026): `len()` and the visible length `&,15,7` centers by, from `&,15,8` on `tt$(1)` alone (`peek(6)`, `sareg`), `tt$(1)` put back after; a plain string, colors, `£$`, `£%` and test 71's own example (len 21, visible 19). Prints "done 0" |
| `fitwidth.bas` | `&,15,8,s,w,a$` (`widest3.asm`): how many characters of a string fit in `w` columns, with colors, the pound, Image's encoded punctuation, a start `s`, `w` 0, an empty string and a number; the `tt$()` form still works; and `im`'s line 9 (as line 800) draws 21 letters of a 26-letter name with colors in the Area line |
| `status-right.bas` | `&,69` on the 80-column status area's right half, with the mask off and on |
| `status-mod.bas` | 80 columns, row 22 with the mask on: a 16-character module name (poked into the wedge's `modname`, `modlen`, `modnew`) at columns 48-63 and `&,9`'s "Commodore 128" at 64-79, side by side, neither overwriting the other. Run with `x128 -80col` |
| `lightbar.bas` | the lightbar's labels and default checkmarks, loaded as `im` loads them; the f-keys move the highlight |
| `online.bas` | `i/lo-online`'s time connected (copies of its lines): `lt$` and `ls` as at connect, the TOD clock set to now, for a call at 1 PM, one over midnight, one over noon and one of 2 seconds; each line shows what it got and what it should, `*` if they differ. Writing hour 12 to the TOD clock flips its PM bit (the CIA does), so 12 AM is written as $92. Then "done" |
| `btmvar.bas` | `&,9` (swap2's `btmvar`), the 16-character window, with the mask on (`&,18,1`: with it off, `scnmode`, it draws nothing): integers (`kp%`: 1234, -7, 0), floating point (`sh`, `rc`: 3.25, -2.5, 1000000, 0) and a string (`an$`), each read back from the window (row 22, or `btmwin` in 80 columns) and compared. Before 11/27/2026 a number came out garbage (its bytes shown as a string descriptor); now `usevarn` (`&,73`) gives it as text, as Image 3.0's fix. Prints "done 0 failed" |
| `editor.bas` | the line editor (`&,54`, entry1) as `sub.editor` starts it (its 60018-60022 pokes): since 11/29/2026 it waits in bank 1's hidden top and `caller` swaps it in at protostart through `&,74`-`&,77`, swap1 out first and back after (`asm/hiswap.asm`). The script types two lines, then `.` and `S`; `tt$(1)` and `tt$(2)` hold them and BASIC goes on ("done"). The exit code read back is 0 on master too (11/30/2026): the typed `S` isn't taken as save there, so check `.s` in the BBS |
| `arrays27.bas` | `&,27`/`&,28` levels: `&,27,3`, `dim tt$(10)`, `&,27,4`, `dim tt$(10)` again is `?redim'd array` (BASIC 7's `trap`), and after `&,28,4` `tt$(1)` is what level 4 wrote: one array, not two; `&,28,3` drops it; a variable made after `&,27` is dropped; nested levels; levels 4-6 change `daysofm` (`$13e0`), 0-3 and 7 don't. Prints "all as modelled". See PROGRAMMING.md |
| `swaptime.bas` | how long module swaps take: 50 `&,9` calls (swap2 swapped in from bank 1's hidden top and back out, `hiswap`), timed in jiffies. 11/30/2026: 134 without drawing `Swp` in 80 columns, 133 with it (`jsr stat_vdc`): no cost |
| `swaploop.bas` | `&,9` without end, for `tools` to sample the 80-column status line's row 24 while modules swap: with `hiswap`'s `jsr stat_vdc` (11/30/2026) `Swp` showed in 38 of 40 samples; on master (no such call) in 0 |
| `amp69now.bas` | `&,69` on a status row's left half in 80 columns (rows 16-24, columns 0-39, kept on the VIC screen): three characters on rows 20 and 17 with the mask on, the VDC's cells read straight after (registers 18/19, 31) and compared with the VIC's. 11/30/2026: "same", as `dispstr` now copies the row at once (`vdcsrow`); before, "not yet" (`vdcstat` copied it up to 8 jiffies later) |
| `settim.bas` | `&,62,h,m` (`irqhn.asm`'s `settim`) sets the TOD clock, then the hours register (`$dc0b`) is read back: 12 PM (92), 12 AM (12), each twice in a row, and 81 and 11. The CIA flips the PM bit on writing hour 12, which settim counts on, but VICE (as the 6526's comparator) only when the byte written differs from the register's: before 11/30/2026 a second 12 PM came out 12 AM (the LtK BBS showed 12:52 AM at noon) and 12 after 12 came out PM. Now settim writes hour 1 first: all 8 right |
| `gosub.bas` | `&,66,1` (a GOSUB from the ML) 50 times: the frame on BASIC 7's stack, the CPU stack left clean; then one to a missing line, caught by BASIC 7's `trap` and `resume next` |
| `struct.bas` | `&,60,3` then `&,60,2`: an array saved as a struct and loaded back (bank 1, the right length) |
| `usr.bas` | `usr(0)` (the wedge's stack-pointer function, through the 128's USR vector) and a BANK statement |
| `orphan.bas` | `&,15,6` and `&,15,5` shorten `an$`, then a garbage collection: nothing may be written through the dropped characters (they spell a back-link to a fake descriptor at $0b00); the split's edge cases |
| `menu2.bas` | `++ menu2`, the cursor menu: loaded with `&,7`, four items added with `&,16,0` and drawn with `&,16,2` as `i.IM` does; the script presses cursor down and Return, and `a%` has to be 1 (im's variables are DIMmed first, in its order: the ML finds `a%` by its place) |
| `copier2.bas` | `++ 2`, Copier 3.0's copier: `sys` protostart copies `++ menu2` to `t.copy`, protostart+3 counts its bytes into `t.count`; `BLKS:` shows 6 on row 21. Then `++ copier`'s `&,16,3` compares `t.copy` with `++ menu2` (`a%` 0, `b%` its size) and with `++ 2` (`a%` 1), and `&,16,255` gives 2. In 80 columns `BLKS:` and the row-15 counter line show on the VDC (`&,72`) |
| `trap.bas` | BASIC 7's `trap`/`resume` with Image's trap off, then both on (Image's wins); `er`/`el` against what Image's trap saves (`peek(6)`, `peek(7)+256*peek(8)`) |
| `atascii.bas` | what `outmod` sends an Atari caller, with `t.atascii` loaded: PETSCII 1-255 and reverse, then the same with `t.ascii` back; `tools/atascii_test.py` runs it and compares the bytes with the tables |
| `ansiout.bas` | what `outmod` sends an ASCII + ANSI colour caller (flags 16, 18): each character through `&,51` (modem only); `tools/ansiout.py` runs it with a SwiftLink (ip232) and a listener, and checks Return, the cursor keys, Home, Clear, reverse, two colours, Delete, Esc and `Esc[L`/`Esc[2K` (docs/prg-master.adoc, "What an ASCII or ANSI caller gets"). 16 of 16 since Esc passes in ANSI (11/15/2026; before, Esc was dropped and `[L` came out as text). And `&,70` (with `inchat` set: `carchk4` doesn't pass in the stand-in, for `&` output either): one CUP each for 5,3, 0,0 and 79,24, and the console's cursor (`sline`, `scnpos`) where it's put: 20 of 20 |
| `fkey-macros.bas` | Ctrl/C= + f1/f3/f5/f7 typing `f1$`-`f8$` into an input line |
| `esc.bas` | the 128 screen editor's Esc sequences through `&` output (Q, P, @, J, K, I, D, V, W, O, and T/B): rows 2-7 of a pattern, Image's cursor to row 4 column 4, Esc and the letter, then `*`; each step waits (2817 the step, 2816 0) while `tools/esctest.py` reads the screen and `sline`/`scnpos`; then again with the mask on. All but T/B work, 40 and 80 columns (11/11/2026) |
| `visesc.bas` | `++ visual`'s Esc I / Esc D (insert, delete a line) with `tools/visesc.py`: tt$(1-30) "line 1".."line 30" (28 blank), `&,16,1` with vesc (7174) 0 (the rows drawn again) and 1 (the 128's own Esc codes); Esc D and Esc I on line 3, Ctrl-V, Esc D on line 30 and then 29 (the End of Text marker back two lines, past the blank 28), Ctrl-X and the lines saved. 14 of 14 in 40 and 80 columns (11/15/2026) |
| `releof.bas` | `im` line 1 (a copy at line 3, with a delay loop for `&,22`, which waits forever in a stand-in) reading the error channel after it positions a REL record: a file of 20-byte records, 5 written; records 1-14 show `e%` 0 to 12 (DOS fills the rest of the last block with empty records) and 50 at 13 and 14, `e$` "record not present", then record 3 reads back as "rec 3". Then "done" |
| `phonebook.bas` | `i.t`'s phone book lightbar: its lines 3350-3364 and 3684-3695, copied as they are (C64List tokens written as petcat's), with 20 entries and stubs that print what dial, edit, `D`, `L`, `S` and quit got. `tools/phonebook.py 80` (or `40`) runs it in x128 and checks 13 steps: the moves and wraps, both arrows, CLR, an ignored key, Return, `E`, `D`, `L`, `S`, `Q` and left arrow. 12/03/2026: 0 failed in both widths |
| `anfix.bas` | `&,1` and `£g1` inputs kept with a plain `x$=an$`: each keeps its own value through the next input and a collection (the ML copies `an$` out of the input buffer before the next statement); the script types 123, 45, 7 and 8 |
| `mcii.bas` | MCI input `£i1` with more text after it in the same `&`: `a: £i1{f6}`, `e: £i1xyz{f6}` (and `£i1` alone, `{f6}` in its own `&`, `£g1£v7{f6}`). Type 1, 2, 3 (each with Return), 4, 5, 6: each answer stays on its own line, and `e:`'s `xyz` follows it. Before 11/06/2026 the `{f6}` after `£i1` printed the answer again (`1b:`, `xyz5f:`): `inline`'s Return copied `an$` (`trace0`, `strfix`) over the temporary copy of the string the `&` was still printing |
| `dirlines.bas` | the line lengths of a CMD HD's directories (device 9: run it with an HD attached, as `start-setup.sh -hd`): the partition directory (`$=p`) has a 30-byte header line, then 32-byte lines; a partition's (`$3`) header 30. Setup reads them with `&,2,2,n` (sub.su.drives) |
| `copyhd.bas` | `++ copier` between two drives: `ml.low` from the 1581 (device 8) to a CMD HD (device 9, partition 1), `&,16,0`, then `&,16,3` compares them: `0 7844`. Before 11/07/2026 the copy stopped after a few blocks and the compare at byte 1 (a status bit the other drive left) |
| `pkgcrc.bas` | `++ copier`'s calls for packages (docs/packages.md), run by `tools/pkgcrc.py`, which makes the packages (device 9): each file's CRC with `&,16,4`, each copied with `&,16,2` and the copy's CRC with `&,16,5`, against the CRCs `tools/mkpkg.py` wrote; a package cut off, a count of 0 (until 12/14/2026 `&,16,2` then copied the rest of the file) and a file that isn't there. Lengths of 2 to 66000 bytes, some around the 254-byte block. A line a test, * where it's wrong, then "done NN tests 0 differ" |
| `dirparse.bas` | sub.su.copy's directory reading (`&,2,2,n`, then `&,15,6` at the quotes) on the 1581's `$0`, printing each step's bytes for the `i.NM` files: right on its own (11/07/2026); in setup, `i.NM/auto` was changed later in `tt$()` (modules/TODO.md) |
| `copydir.bas`, `copydirold.bas` | sub.su.copy's directory reading, today's and 11/08/2026's, 12 times over with string space nearly full: the pass, the names, the bytes free, and how many names differ from the first pass's (0). About 40 s a pass in warp. Both pass, on 11/08's ML too |
| `strrest.bas` | `&,15,6` while garbage collections happen: 200 strings in `tt$()`, 3000 splits with garbage made around them, each split's name and every `tt$()` checked (`bad 0`). Passes with strrest before and after 11/08/2026's change (no makeroom inside the & call), so it doesn't reproduce the damage setup's copy saw (modules/TODO.md) |
| `swiftlink.bas` | the SwiftLink driver (`ml.rs232`, `&,16,1`): sends a line, then shows and echoes back what arrives on device 2 |
| `userport.bas` | the same with the user port driver (`&,16,0`) at 1200 baud |
| `dskin.bas` | `&,2,2` into `a$`, then `g$=a$`, `h$=a$`, `u$=a$`: each keeps its own line (`dskina`/`strfix`), through `fre(1)` and 150 more reads. Reads `t.lines` (`dskin.t.lines.seq`, put on its disk by `standin.sh`) |
| `dskinn.bas` | `&,2,2` and `&,2,2,n` (12/14/2026): one line per read with `len(a$)`, `st` and `a$` (a Return as `<13>`), `*` where it isn't what `asm/dskio.asm` does. `&,2,2,25` reads 25 bytes of a 30-character line and the next `&,2,2` the other 5; `&,2,2,8` reads on through a Return (`hello<13>wo`); `&,2,2,31` gets the 30 and the Return; a last line without a Return gives `^`, `st` 64; one with a Return comes back whole, `st` 64; `&,2,2,5` on `xy` and a Return gives `xy<13><13><13>`, `st` 64. Reads `t.test` and `t.short` (`dskinn.t.*.seq`). 80 columns; `tools/dskinn.py` runs it, shows the lines (the `^` comes out as `.`) and checks for "done 0 differ" |
| `ecspw.bas` | `&,42` (`ecschk`) on long ECS records (12/14/2026): it writes its own table (`t.ecs`), loads it with `&,42,4` and looks up 6 commands, one line each with `a%`, the password (`a$`), the line or file field (`b$`) and credits (`b%`), `*` where it isn't what's wanted. A 7-character password with credits 5 came back as `SECRETS<5>` (`ecslong8` copied 8 bytes), and line 512 (`$00 $02`) as `b$=""` (copied up to a `$00`); both fixed in `asm/ecs.asm`. Also a 7-character password with no credits, shorter ones, none, and a module. 80 columns; `tools/ecspw.py` runs it and checks for "done 0 differ" |
| `clrarr.bas` | `&,11,0` clears `tt$()`, then two new variables move the arrays and `fre(1)` collects: run `tools/strcheck.py --port 6537` at the end, no damage (the old `clrarr` left the strings linked into a new variable) |
| `arrayrs.bas` | `&,28` as im's line 304 runs it: im's arrays (`tt$()`, `co$()`...) saved with `&,27,1`, then 20 rounds of `&,28,1`, line 306's DIMs (`bb$()`...) with strings in them, four new variables and `fre(1)`: `co$()` and `tt$(1)` stay right, and `tools/strcheck.py --port 6537` at the end finds no damage (with the old `&,28` it found one, linked into dropped memory) |
| `banners.bas` | i/lo.on's reversed banners (Good ..., Xpress Login Active!, Welcome, New User!) as its 4090/4092 build them, for `ll%` 40 and 80 in 80 columns; `tools/banners.py` runs it and checks each bar is reversed from column 1 to `ll%`-2 with the text centered ("all ok"). The `\vj` separators are left out |
| `punsend.bas`, `punrecv.bas` | `++ punter` between two x128s, run together by `tools/punterpair.py` (warp while they set up) and joined by `tools/nullmodem.py`: `punsend` sends `t.psrc` (3000 bytes) three times, Punter, Relaxed Punter and Image 1.3 Punter (flags 0, 1, 2), and `punrecv` takes them as `t.prcv1`-`3`, waiting 10 seconds before each next one (a sender still ending a Relaxed transfer otherwise never times out: the receiver's GOOs keep resetting its wait). The script checks `rc` and the receiver's `b%` and file type, and each file byte for byte. `--send-cols`/`--recv-cols` 40 or 80. Prints "all ok" |
| `xmodem.bas` | `++ xmodem` over the SwiftLink, run by `tools/xmodem_test.py` (not `x128 -autostart`), which plays the other end with lrzsz through an ip232 bridge that gives carrier: 1 send `t.xsrc` (3000 bytes) with 1K blocks to `rx -c`, 2 the same to `rx` (checksums: 128-byte blocks), 3 receive from `sx -k`, 4 receive from the script's own checksum-only sender, 5 send plain Xmodem/CRC. The script checks `a%`, `b%` and `rc` for each, and every file byte for byte; `--cols 80` for 80 columns. Prints "all ok" |
| `color.bas` | colour codes in `&` output (red, white, cyan): the monitor reads VIC colour RAM (`$d800`) in 40 columns or VDC attributes (`$0800`) in 80; before `sc9` passed the codes to the screen editor, all three stayed one colour |
| `cursorcolor.bas` | 80 columns: red text with `&`, then `&,1` waits with the cursor on; the cell under the cursor (`pnt`+`pntr`) gets the current attribute (`color`, `$88`), so the VDC cursor shows red (before: `$87`, the clear's cyan) |
| `mhz.bas` | the lightbar's mHz checkmark (flag 62, `$3e`) follows the CPU's speed within an IRQ pass: BASIC 7's `fast` turns it on, `slow` off, and a checkmark set or cleared by hand (`&,52,62,x`) goes back to the speed. 80 columns |
| `errmenu.bas` | an error inside `&,16,0` (`++ menu2`) and a plain `?bad subscript`, caught by Image's trap at line 2000, which reads `peek(6)`-`peek(8)`, closes files as `im` does, and prints them with MCI `\!x` |
| `netovl.bas` | the network overlays, each loaded with `&,7` and run with `&,16` as the NM modules do: `++ path` loads a 3-node list it writes and finds the path `/aaa/bbb/ccc/`; `++ netsub` adds, copies, saves, loads and deletes records; `++ netlist` saves and loads a name, a list and `a%()`; `++ net`'s modem chat (`&,16,6`) returns with no carrier (`rc` 1). Prints pass or fail for each, then "all passed" |
| `chatmode.bas` | `++ chatmode` on VICE's Lt. Kernal emulation, one station, run by `tools/ltk_chatmode.py` (not `x128 -autostart`): the Lt. Kernal is device 8, booted in 128 mode, and the stand-in is on a 1581 at device 9 (`RUN"BOOT 128",U9`). Write the overlay onto the disk first: `c1541 build/standin-chatmode.d81 -write asm/chatmode.prg "++ chatmode"`. alice goes online (`&,16,4,1`), finds nobody else (`&,16,2`), enters the chat room (`&,16,3`), where the script types hello and /x; the transcript (`&,16`) then has her joining, her line and her leaving. Needs the Lt. Kernal's boot ROM and drive images: see the script's header |
| `chat2.bas` | `++ chatmode` between two stations: two x128s on the same emulated Lt. Kernal, ports 0 and 1, run by `tools/ltk_chat2.py` (write the overlay onto `build/standin-chat2.d81` first, as above). The port picks the handle (0 alice, 1 bob). alice comes in, then bob; they exchange a line each; at bob's station the script turns `Cht` on (`$1301` bit 0), sends a SysOp line and turns it off; alice leaves, then bob. Each line has to show at the other station, and both transcripts have to hold them all; prints "passed" |
| `lock.bas` | `&,13`, the locks between Lt. Kernal stations: two x128s on the same emulated Lt. Kernal (ports 0 and 1), run by `tools/ltk_lock.py` after `asm/build.sh ml` (it reads `ltkflag`'s address from `asm/ml.sym` and pokes the steps into `$0b00`). a takes lock 3 twice: b waits (a reverse L on its status line), still after a gives it back once, and gets it after the second; a takes lock 5 and its x128 is stopped (a crash): b waits until a boots again and its `lockinit` frees the lock. Prints "passed" |
| `ltkcopy.bas` | copies files onto an LU of VICE's Lt. Kernal (device 8) from a 1581 at device 9, run by `tools/ltk_copy.py FILE... [--lu N] [--source disk.d81] [--images DIR] [--save]` (not `standin.sh`: it makes `build/standin-ltkcopy.d81` itself, a copy of the source disk with the stand-in and `ltkcopy.list`, the LU and the files). Each file is scratched on the LU, copied with `++ copier` (`&,16,0`) and compared (`&,16,3`), as setup's `sub.su.copy` does. The run uses copies of the drive images in `build/ltk-copy/`; `--save` puts the ones it changed back in place of LTK DIR's, keeping each old one as `<image>.before-<date>-<time>`. E.g. `tools/ltk_copy.py i.IM i/IM.misc --save` after `asm/build.sh`; for a configured system (`tools/ltk_bbs2.py`'s `build/ltk-configured`, Image on LU 5), `--images build/ltk-configured --lu 5`, then `tools/ltk_primetime.py` to try IM's Prime Time screen there. Prints "copied n files, 0 failed" |
| `netcall.bas`, `netans.bas` | a NetMail exchange between two x128s, run together by `tools/netpair.py` and joined by `tools/nullmodem.py` (ip232, so each sees a carrier): the caller does `i.NM_auto`'s steps (3204-3274), the answer its 3292-3344. After the `$01`/`$02` handshake the caller sends two files, each as a name block (`&,16,2`) and the file (`&,16,0`); the answer receives them (`&,16,3`, `&,16,1`) and compares them byte for byte with what the caller wrote (1500 bytes of every value, `$ff` and Return too). Both start the TOD clock (`poke 56328,0`): `++ net`'s `tenwait` counts its tenths and waits forever while it's stopped |
| `dsnoon.bas` | VICE's DS12C887 (`x128 -ds12c887rtc -ds12c887rtcbase 0xd700`) starts in 24-hour mode with register B saying 12-hour (0): hour register 4 before and after writing B back, as `sub.clocks`' `sub.ds12c887` does since 12/08/2026. In the noon hour: `$12` (read as 12 AM) before, `$92` after; 1-11 PM: `$13`-`$23` before, `$81`-`$91` after |
| `idleout.bas` | the idle time ending a call sets `idleout` (`$0af7`), for `im` 240's "Sorry, Idle Time Exceeded." ("Time Limit Exceeded." otherwise): `idlemax` 1 minute, `curdsp` on, Loc off, then `&,1` with no key. `&,1` doesn't return in a stand-in (no carrier or time check there), so after a minute read `$0af7` in the monitor: 1, and the idle count (`$0ad3`) 1 |
| `commaval.bas` | i.empire's `{:sub.comma_value}` as it was (str$, mid$ and an `&` for each group) against PRINT USING caught by `&,15,9`: 80 calls each, left-aligned and right-justified in 11, timed in jiffies, then both printed for eight values ([old] [new]). 12/09/2026: 900 against 734 jiffies, 1,136 against 564 right-justified; the same text but for a negative number right-justified, which the old one put a column outside the 11. 193 bytes against 106. Prints "done" |

## What a stand-in has to set up

`im` does these, so a stand-in must too, before printing anything:

- `sys 7171`: intro's `setup` (`im` line 3074). Without it the screen
  mask's row tables, the cassbuff variables and more are never set.
- `poke 2794,0`: `passmode`, or `&` output may come out as the password
  mask.
- `poke 2787,1`: `scnmode`, screen mask off (`&,18` toggles only from 0
  or 1).
- `poke 53252,60`: `llen` (`$d004`), the longest input line. At 0, `&,1`
  and `£i` refuse every character and only Return gets through.

`fkey-macros.bas` also DIMs `im`'s variables first, in `im`'s order (its
lines 3004-3056): the ML finds `f1$`-`f8$`, and others, by their offset
from the start of BASIC's variables.

## Stepping through

`status-right.bas` waits at each step for a byte the monitor pokes
(`$0b00`, the boot loader's cassette buffer, free once Image runs):
`> 0b00 01`, then `02`, and so on. `mask.bas` waits once, at "Press any
key", for a key or for `> 0b00 01`; f1 toggles the mask meanwhile. See
`DEBUG_TECHNIQUES.md` for driving x128 from the remote monitor.

## The RS-232 tests

`swiftlink.bas` and `userport.bas` need x128's RS-232 connected to
something at the other end: VICE connects to a TCP port as a client,
so run a listener there first (`nc -l 25232`, or a script), then:

```
x128 -80col -drive8type 1581 -acia1 -acia1base 0xde00 -acia1irq 1 -acia1mode 1 \
    -myaciadev 0 -rsdev1 127.0.0.1:25232 -autostart "build/standin-swiftlink.d81:boot 128"
x128 -80col -drive8type 1581 -userportdevice 2 -rsuserdev 0 -rsuserbaud 1200 \
    -rsdev1 127.0.0.1:25232 -autostart "build/standin-userport.d81:boot 128"
```

The listener should accept more than one connection: VICE reconnects
when the driver drops and raises DTR at setup. Run at normal speed:
in warp mode the SwiftLink lost the odd incoming byte.

## `visual-fuzz.bas`: ++ visual under random keys

Not run on its own: `tools/visual_fuzz.py` builds its disk, boots it in
x128 (`-jamaction 2`, a breakpoint on the BRK vector) and types weighted
random keys into ++ visual: text, cursor keys, Return, Delete, Insert, the
Ctrl keys, colours, reverse, Ctrl-X, dot commands, Ctrl-H and Clear. A BRK,
a JAM, or no exit within 20 seconds of a Ctrl-X (sent every 300 keys) stops
it with the registers and a disassembly. After each exit the stand-in checks
the text (no line over 117 bytes, mline at most `lines`+1, exit code 1, 4
or 5) and goes back with `&,16,2`. The keys go to `build/visual-fuzz-<seed>.keys`.

```
asm/build.sh
tools/visual_fuzz.py --cols 80 --seed 101
tools/visual_fuzz.py --low-mem --seed 303
tools/visual_fuzz.py --cols 40 --lines 10 --seed 404
```

`--low-mem` fills string space to about 4000 bytes free, so garbage
collections come often; `--lines` is the limit (`lines`, default 99);
`--port` lets runs go side by side. The stand-in turns the screen mask off
(`&,18,0`) before the editor, as `sub.editor` does: a BASIC `print` turns
it on, and ++ visual's 23 rows scroll out of the mask's 16-row window.

12/07/2026: found ++ visual letting the user write past `lines` on the
last page (line 109 with `lines` 99; fixed). 3000 keys each at 80 columns,
40 columns and low memory: no crash.
