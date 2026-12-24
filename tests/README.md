README.md

The compressed disk images (`test.d64.zip` and `test.d64.gz`) both contain the same files.

`wedge 128`: loads `wedge 128.obj` and adds a command character `&` which increments the screen color.

`bank init 0c00`:
* loads `bank init.obj` into `$0c00`
* reserves a common area of RAM from `$0000-1000`
* and raises the start of BASIC to `$2001`.

(`bank init.bas` tries to load code into the cassette buffer, and I think having JiffyDOS on my C128 makes this fail. Also, the assembly code has been relocated to `$0c00`, so it will probably stop with a `?file not found  error`)

The next two files won't work properly without running `bank init 0c00` first.

`string-input.bas` shows how to pass variables between BASIC and ML. It loads `string-input.obj` which uses banking to store string data in bank 1, then sets up the string descriptor to point to the newly created string. It displays the entered string and its length (which could be truncated to the maximum length specified in the `sys` call).
Making the cursor blink with the CIA timer would be nice.

`more input` is a lot like `string-input.bas` but allows more editing keys (shifted & unshifted alphabet, digits and space)

`lightbar.asm`: a stand-alone concept preview of the lightbar and screen mask (2024; assemble it with C64List, then `RUN` it on a 128 in 40 columns). f1-f8 work the lightbar, `t` cycles through the color themes, and the clock runs on the bottom line. Stop exits.

`splash test`, `splash test 2` and `splash test 3` (`asm/splash.asm`, on `build/features.d81`): three designs for the splash screen, each by itself. `RUN` it on the 40- or 80-column screen: it shows that screen's picture until you press a key, then puts the text screen back. `tools/splash.py` draws both pictures; change them there, run it, and build again. `splash test 2b` is the second design with its 80-column picture as a VDC bitmap, which needs 64K of video RAM. Or draw on the 40-column one in Doodle: `--doodle` writes the files, and `--import` brings one back.

Other curiosities:

`cassbuff table` and `table 2`: calculate offsets from a given address and display them in decimal and hexadecimal.

`if then else`: tinkering with conditions.

`string stuff` is supposed to demonstrate creating integer, floating point and string variables in ML. It might work once the banking call is relocated to `$0c00`.
