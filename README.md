# Image BBS 128

Run a bulletin board on a Commodore 128. Image BBS 128 is Image BBS 3.0 for
the Commodore 64, ported to the 128's own mode: BASIC 7.0, both 64K banks, and
the 80-column screen as well as the 40-column one. Callers can use a
Commodore, an Atari 8-bit, or anything with an ANSI or ASCII terminal.

**This is alpha software.** It runs, and takes calls, in the VICE emulator.
Hardly any of it has been tried on a real 128 yet, so
[testers are very welcome](#help-test-it). There are no releases to download:
for now, you [build the disks](#building) from the source.

## What it does

- Message bases, e-mail, file libraries, news, voting, and NetMail between
  boards
- A console in 40 or 80 columns
- A setup program that finds your drives, copies the files and tests the modem
- Punter, Xmodem and Xmodem-1K file transfers
- A full-screen message editor (still alpha itself)
- Several 128s sharing one Lt. Kernal hard drive, with chat between them
- Add-on packages, which `PK` installs and removes from inside the BBS
- Daylight saving time, and clocks from CMD, Lt. Kernal, DS12C887, Ultimate and
  TeensyROM hardware

[New in Image 128](NEW_IN_128.md) has everything it adds to Image BBS 3.0.

## Goals

- **Stay Image BBS.** A 3.0 sysop should feel at home: the same commands, `&`
  calls and `im` routines, and a way to bring an older system over.
- **Use the 128.** BASIC 7.0's commands in place of long workarounds, more
  room for variables, and the 80-column screen used to its full width.
- **Look right for every caller,** whatever their computer, screen width and
  graphics mode.
- **Be easy to set up and keep running,** with sensible defaults, clear
  messages when something's wrong, and answers you can change later.
- **Work on real hardware,** old and new, not only in an emulator.
- **Be easy to change.** Shared routines instead of copies, and manuals for
  both sysops and programmers.

[Upcoming](UPCOMING.md) says what's planned next. One plan is switching between
40 and 80 columns while the BBS runs.

## Reporting bugs

1. Look in [Known Issues](KNOWN_ISSUES.md) and the
   [open issues](https://github.com/Pinacolada64/Image-128/issues), in case we
   already know about it.
2. [Open a new issue](https://github.com/Pinacolada64/Image-128/issues/new/choose)
   and pick the form that fits. You'll need a GitHub account, which is free.

| Form | For |
|---|---|
| Bug report: I'm a sysop | something went wrong on the BBS you run |
| Bug report: I'm a caller | something went wrong on a BBS you called |
| Alpha test result | you tried a check from Alpha Testing, whether or not it worked |
| Documentation | a mistake in the manuals, or something hard to follow |

The forms ask for what we need. The most useful things to note are:

- what you did, what you saw and what you expected
- the error's number and line, if there was one (`VF` reads the error log,
  the file `e.errlog`)
- the build: the first line of the boot screen, with its date and time
- a real 128 or VICE, 40 or 80 columns, and your drives and modem

**Issues are public.** Take out passwords, phone numbers and callers' names
first, from screenshots too.

Got an idea instead of a bug? Open a blank issue from the same page.

## Help test it

[Alpha Testing](ALPHA_TESTING.md) lists what hasn't been tried, sorted by the
equipment you need. One check is a real help, and "it worked" is worth
reporting too. If you only have a few minutes, boot it on a real 128 (H1), or
call it with your favorite terminal program (C1).

Test on copies of your disks, never the only copy of a BBS you care about.

## Building

The build runs on Linux. You need:

- [C64List](https://www.c64-wiki.com/wiki/C64list) 4.06, a Windows program, and
  Wine to run it. The build looks for it at `~/bin/C64List4.06/c64List.exe`;
  set `C64LIST_406` if yours is somewhere else. If you have 4.04 as well
  (`~/bin/c64list4_04.exe`, or `C64LIST`), the build uses both.
- VICE, for `c1541`, and for `x128` to try the result
- Python 3
- Image BBS 3.0's release, `image30-231231.zip`, in `~/Documents/c64/`, for its
  menus and screens. The build works without it, but callers won't see those.

Then:

```
git clone https://github.com/Pinacolada64/Image-128.git
cd Image-128
asm/build.sh
```

This writes to `build/`:

| File | What it is |
|---|---|
| `image128-disk-1-of-2.d81` and `-2-of-2.d81` | the disk set for a 1581 |
| `image128-disk-1-of-7.d64` to `-7-of-7.d64` | the disk set for a 1541 |
| `image128.d81` | the 1581 set's boot disk under another name, for quick tests |

To try it in VICE:

```
x128 -80col -drive8type 1581 -autostart "build/image128.d81:boot 128"
```

On a real 128, boot from disk 1 of a set with `RUN "BOOT 128"`. Either way, you
get a start-up menu: press `1` to set up a new system.
[Setting up a new system](INSTALLING.md) goes on from there, and covers
updating a BBS you already run.

If you've only changed the machine language, `asm/build.sh ml` rebuilds just
that, on `build/image128.d81`. Name a configured disk after it
(`asm/build.sh ml build/setup-test.d81`) to update that one too.

## Documentation

Read both manuals on the web:
[pinacolada64.github.io/Image-128](https://pinacolada64.github.io/Image-128/).

**For sysops**

- [Setting up a new system](INSTALLING.md)
- [Sysop commands](SYSOP_COMMANDS.md)
- [The status area](STATUS_LINE.md)
- [The full-screen editor](VISUAL_EDITOR.md)
- [New in Image 128](NEW_IN_128.md), [Fixes](FIXES_IN_128.md) and the
  [Changelog](CHANGELOG.md)

**For programmers**

- [Programmer's Reference Guide](docs/prg-master.adoc): writing modules, every
  `&` call, and the POKEs. Easiest to read built (below); some chapters are
  still to come.
- [Porting notes](PORTING_NOTES.md): how the 128 differs from the C64
- [BASIC variables](BASIC_VARIABLES.md) the machine language uses, and the
  [data files](DATA_FILES.md)
- [Debugging techniques](DEBUG_TECHNIQUES.md), the
  [test programs](tests/standin/README.md) and the [tools](tools/README.md)
- [Image 128 and Image 3.1](IMAGE_3_1.md): what each has

`make manual` builds the Sysop's Manual and the Programmer's Reference Guide as
PDFs, in `build/docs/`. `make html` builds the web
pages, in `build/site/`. The top of the [Makefile](Makefile) lists what each needs.

## What's in the repository

| Where | What |
|---|---|
| `im 128.bas` | the main BASIC program |
| `modules/` | the BASIC modules |
| `asm/` | the machine language, the `++` overlays and the build script |
| `disk/` | data files that go on the disks as they are |
| `packages/` | what goes in each add-on package |
| `docs/` | the Programmer's Reference Guide |
| `tests/`, `tools/` | test programs, and scripts for building and testing |

## Contributing

Pull requests are welcome. Please:

- keep each one to a single change, on a branch from `master`
- say how you tested it: VICE or a real 128, 40 or 80 columns
- update the docs with the code. Most come as `.adoc` and `.md`: change both.

For something big, open an issue first so we can talk it over. If you don't
program, testing and reading the manuals closely help just as much.

## Credits

Image BBS is the work of many people. The
[Programmer's Reference Guide](docs/prg-introduction.adoc) thanks those behind
Image BBS 3.0. The [C64 version](https://github.com/Pinacolada64/ImageBBS3) has
a repository of its own.
