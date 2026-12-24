# Image BBS 128

A port of Image BBS 3.0 for the Commodore 64 to the Commodore 128.

## Programming Resources

https://rvbelzen.tripod.com/128intpt/index.html

[C64Studio](https://github.com/GeorgRottensteiner/C64Studio) by Georg Rottensteiner

## Design goals

### BASIC

* Use more BASIC 7.0 commands where possible

### ML

* ~~`&,9`: fix outputting numeric variables to window~~ (done 11/27/2026,
  from Image 3.0's fix: PROGRAMMING.md, "A variable in the window")
* `£g_x_`: put value of key pressed into `kp%` after key hit. This eliminates `an=asc(an$+nl$)`, or similar code.
* output to the VDC for 80 column sysop screen

## BASIC 7.0 Notes

* `asc("")` has been fixed to return `0`, not `?illegal quantity error`, so no need to append `nl$` as above
* `EL`, `ER` and `DS`/`DS$` are reserved variables: `dim el` or `el=5` is a `?syntax error`, so `im`'s error line is `e1`
* the 40/80 key is `peek(54533) and 128` (0 = down = 80 columns); `rwindow(2)` is the current screen's width

## Building

On Linux, `asm/build.sh` builds everything (the modules, the ML cut into
the parts the boot loads, `boot 128` and `im 128`) and writes
`build/image128.d81`, a 1581 disk (the 128 loads it in burst mode; the
modules need more room than a 1571 has). To run it in VICE with a 1581 as
drive 8:

    x128 -drive8type 1581 -autostart "build/image128.d81:boot 128"

(or attach the disk and `RUN "BOOT 128"`). The memory map is at the
top of `asm/memory 128.txt`.

When only the ML has changed, `asm/build.sh ml` builds just the ML,
`boot 128`, `ml.rs232` and the `++` overlays (about half a minute, not
three) and replaces those files on `build/image128.d81` and on any disks
named after it, keeping the rest of each: `asm/build.sh ml
build/setup-test.d81` updates a configured system as well.

`PORTING_NOTES.md` has what differs between the C64 and the 128 and
how the port deals with it; `docs/prg-master.adoc`, writing BASIC for Image
128 (errors and TRAP, BASIC 7.0's stack, `&` output);
`BASIC_VARIABLES.md`, the variables the ML uses; `STATUS_LINE.md`, what the
status area's fields and indicators show; `DEBUG_TECHNIQUES.md`,
how problems were tracked down; `tests/standin/README.md`, the test
programs; `IMAGE_3_1.md`, what Image 128 adds to 3.0 and which of
Image 3.1's changes are still to port.

`im 128.bas` needs C64List 4.06: 4.04 ignores the `{tokenizer}` directives in
`Basic70.bas` (copied from C64List 4.06), so BASIC 7.0 keywords would come out
as plain letters.

    c64list.exe "im 128.bas" -prg -ovr

Don't add `{:labels}` to it: one label makes C64List renumber every line from 0.

`asm/vdc.asm` is the TADA client's 8563 VDC code; `&,69` (`dispstr` in
`asm/shdlr.asm`) uses it in 80 columns.

## Copyright

Based on Image BBS, (C) New Image Software. 128 version (C) 2023-2026 Ryan
Sherwood and contributors.
