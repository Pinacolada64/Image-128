# Setting up a new system

Image BBS 128 sets itself up the first time it boots from a disk that
hasn't been configured: `build/image128.d81` (`asm/build.sh`'s disk) or a
copy of it. Setup (`i/su.config` and its parts, `modules/sub.su.*`) asks
where Image's drives are, how to set the clock, and the sysop's and the
board's details; then it copies the files from the boot disk to the drives
chosen and writes the configuration files.

> **Use a disk set.** The build makes Image 128 on a set of disks, two for a
> 1581 or seven for a 1541 (below, "The disk sets"). Setup copies every disk's
> files. Image BBS 3.0's System (`s.`) and Etcetera (`e.`) files are on the
> last ones. `build/image128.d81` alone, the set's first disk, hasn't got
> those: below, "What the file copy doesn't do yet".

## Getting Image BBS 128

Image BBS 128 is on GitHub, in a public repository:
https://github.com/Pinacolada64/Image-128. There are no releases yet, so
the boot disk is built from the source:

1. Get the files: `git clone https://github.com/Pinacolada64/Image-128.git`,
   or on the repository's page, *Code*, then *Download ZIP*.
2. Build the disk, on Linux: `asm/build.sh` writes `build/image128.d81`,
   the boot disk (a 1581 disk),
   and the disk sets (below). It needs C64List, run under Wine, and
   VICE's `c1541`: README.md, "Building", says
   where to get C64List, and how to try the disk in VICE.
3. Boot it (below). On a real 128, write the set's disks to floppies first
   (or use a drive that takes `.d81` or `.d64` images).

**Keeping up to date.** `master` is the tested version. To update: `git
pull`, `asm/build.sh` again, then copy the modules (and ML parts) that
changed onto your system's drives; for a Lt. Kernal system,
`tools/ltk_copy.py` does it (`tools/README.md`). What each change did is
in its pull request on GitHub and in `PULL_REQUESTS.md`.

**Problems and ideas** go in the repository's *Issues* tab.
Start at https://github.com/Pinacolada64/Image-128/issues/new/choose: the
*Bug report* forms, one for sysops and one for callers, ask for what we
need. Say which build (the
boot screen's first line has its date, `Image BBS 128 v1.0 2026-Nov-30
12:55:22`), 40 or 80 columns, your drives, and what you saw: the screen,
or the error and its line number.

## The disk sets

`make disks` (or `asm/build.sh`, which it runs) puts Image 128 on two sets
of disks, in `build/`. Use the one
for the drive you boot from. Each disk is named `image 128 1/2`, `image 128
2/2` and so on, so setup knows which disk it's reading.

**For a 1581**, two `.d81` disks:

- `image128-disk-1-of-2.d81`: the boot disk: `boot 128`, the machine
  language, `im 128`, setup, every module and overlay, and Image 128's own
  settings files (`e.lightbar`, `e.ecs.main`, `nm.times`, `s.timezones`...)
- `image128-disk-2-of-2.d81`: Image BBS 3.0's screens and menus (`s.`) and its
  `e.` files:
  setup copies them. Also `image-tests.pkg`, the test modules (`i.tests` and the
  rest) as a package: setup leaves it on the disk, and you install it with `PK`
  if you want it. `today-hist.pkg`, Today in History, is another

**For a 1541**, seven `.d64` disks, `image128-disk-1-of-7.d64` to
`image128-disk-7-of-7.d64`, sorted by what's on them, as Image 1.2's disks
were:

- disk 1: booting and setup (`boot 128`, the machine language, `im 128`, the
  `sub.` modules, setup, the overlays, Image 128's settings files)
- disk 2: networking (NetMail's modules, `i.NM/` and `i/NM.`, and its
  overlays, `++ net`, `++ path`, `++ netsub` and `++ netlist`)
- disk 3: logging on and off (`i/lo`)
- disk 4: the sysop's modules (`i/IM.`, `i/SM.`)
- disks 5 and 6: the main modules (`i.`), the other `i/` modules, and the
  overlays setup can do without: `++ xmodem`, `++ punter`, `++ chatmode` and
  `++ visual`
- disks 6 and 7: Image BBS 3.0's data files

There's also `image128-today.d64`, named `image 128 today`: Today in History
(`today-hist.pkg`), which is optional. It isn't one of the numbered disks, so setup
doesn't ask for it: you install it afterward, with `PK` (below).

`build/disksets.txt` lists each disk's contents and the room left on it.
Every disk also has `++ copier` and `++ 2`, the two copiers setup uses.

**Setting up from a set.** Boot from disk 1. After setup has copied disk
1's files, it asks for the next disk:

```
Put disk 2 of 7 in device 8, then hit a key:
```

It reads the disk's name, and if it's another disk, says
`That's not disk 2 of 7.` and asks again. After the last disk, it asks for
disk 1 again: setup writes `bd.data` on it, and it stays your boot disk,
since the BBS boots from it (`boot 128` and the machine language).

Image's six drives have to be drives other than the one you boot from (a
hard drive, a 1581, a RAMLink...): a drive that is the boot disk keeps only
disk 1's files. If files fail to copy, `setup.log` goes on the disk that's
in the drive then.

**Installing the test modules (the 1581 set).** The BBS doesn't need them. To
try the `&` calls, your clocks or the lightbar:

1. Put disk 2 in a drive. Log on as the sysop, and type `PK` at the main prompt.
2. Press `I` (Install), then type the device disk 2 is in, and 0 for its drive.
3. Pick `image-tests.pkg`, and answer Yes to `Check it?` and `Install?`.
4. To run them: `R` at the main prompt, class 3, `tests`.

It needs about 135 blocks on the Module drive; `PK` says so before it copies
anything if there isn't room. `R` in `PK` removes them again.

**Installing Today in History.** It shows callers famous
birthdays, events and holidays for the day as they log on. Install
`today-hist.pkg` with `PK`, as above: it's on disk 2 of the 1581 set, or on
`image128-today.d64` for a 1541. You can do it any time after setup. Pick
`today-hist.pkg` from the list, and answer Yes when `PK` asks about its login
module and its AutoMaint module: they're what turn it on. It needs about 10
blocks on the Module drive and 570 on the Etcetera drive. From a 1541 the
copy takes about 20 minutes, even with JiffyDOS, after a few minutes of checking.

Callers see it once AutoMaint has run, that night. It isn't offered when you use
Instant Login, which skips every login module: log on the ordinary way to see
it. To take it off again, `R` in `PK` asks about each month's file, as you may
have edited it; answer No to scratch it.

If you copied its files by hand before, `PK` finds each one there already: `D`
replaces the old one.

The build finds Image BBS 3.0's release as `~/Documents/c64/image30-231231.zip`;
without it, the sets have only Image 128's own files.
`build/image128.d81` is still made: it's the 1581 set's first disk under
its old name, which the test tools use.

## Booting Image 128

Put the boot disk in a drive, and at the 128's `READY.` type:

```
RUN "BOOT 128"
```

(`RUN "BOOT 128",U9` for a boot disk in device 9, and so on.) `boot 128`
loads the machine language and `im 128`, and `im` goes on from there: to
the start-up menu below on a disk that isn't set up yet, or to the boot
screen and the idle screen on one that is (SYSOP_COMMANDS.md, "Booting:
the boot screen").

**40 or 80 columns: choose before you boot.** Image 128 runs in the
screen mode the 128 is in when it boots: started on the 40-column screen
(the VIC, a TV or a 1702-style monitor), it runs in 40 columns; started on
the 80-column screen (the VDC, an RGBI monitor), in 80. `im` reads the
screen's width once, at boot (`im 128` line 3062: `sw=rwindow(2)`). So
before typing `RUN "BOOT 128"`:

- hold down the 128's `40/80 DISPLAY` key (down for 80 columns, up for 40)
  when you turn it on or press Reset; or
- in BASIC, press `Esc` then `X` to switch to the other screen.

The mode can't be changed while the BBS is running: switching between the
40- and 80-column screens (and monitors) while it runs is a planned
feature, not written yet (modules/TODO.md). To change it now, take the
BBS down, switch, and boot again. A caller's own width doesn't depend on
this: each caller's screen width is their own (Terminal Parameters).

In VICE: `x128 -80col` or `-40col` picks the screen it starts on
(`start-setup.sh -40` and `start-image-128.sh`'s switches pass it), and
`-autostart "image128.d81:boot 128"` types the `RUN` for you.

## Starting it

Boot the disk (above). With no `bd.data` on it, `im` shows the
start-up menu:

| Key | Does |
|---|---|
| `1` | set up a new system |
| `2` | convert an Image BBS 1.2 system (reads its `d.data`) |
| `3` | convert an Image BBS 2.0 system (reads its `d.data`, moves its `e.data` records, and scratches 2.0's own files if you say so) |

In VICE, `start-setup.sh` boots a fresh copy of `build/image128.d81` each
time (`-40` for 40 columns, `-9 1571` to put a drive 9 on the bus for the
drive scan, `-hd` for a CMD HD as device 9, `-k` to keep the last run's
disk): press `1` at the start-up menu. `tools/setup_test.py` runs the
whole setup by itself (DEBUG_TECHNIQUES.md).

## The parts

Setup is a menu of five parts, each with a check mark once it's done.
Return takes the first part not done yet, so pressing Return all the way
through sets up a system with every default. Inside a part, each item
shows its default: a number asks that item, Return the next one not asked
yet, `D` (or Return once all are asked) is done.

| Part | Asks |
|---|---|
| 1, Devices and Drives | the device and drive (or partition, or Lt. Kernal LU) of each of Image's six drives: System, E-Mail, Etcetera, Directory, Module, User. Each starts as the boot drive. Setup first scans the bus and lists what it found (1541, 1571, 1581, CMD HD/FD, RAMLink, RAMDrive, Lt. Kernal; `?` for a drive it doesn't know, an SD2IEC say); a device that didn't answer, or a drive it can't initialize, is used only if you say so |
| 2, Clock and Time Zone | how the clock is set at boot: by hand, or from a CMD device, a Lt. Kernal, a DS12C887, an Ultimate, a TeensyROM, or the last AutoMaint date. Then the system's time zone, from a list; with daylight saving time, setup also sets the alarms that change the clock (SYSOP_COMMANDS.md, "Daylight saving time") |
| 3, Sysop Information | the sysop's account, user 1: handle, password (typed twice), first and last name, e-mail address |
| 4, BBS Information | the board's name, the main prompt, the chat entry and exit messages, the credits a new user gets |
| 5, Modem | the modem (tcpser, or a Hayes type at 2400 or 19200; `IM` can set up others later), whether it's on the user port or a SwiftLink or Turbo232 at `$DE00`, and its speed. Then it's tested: setup sends `AT` and says whether it answered. Without a modem, leave it at "No modem": with one set up, the BBS tries it for a few seconds each time it starts, and again every 10 minutes at the idle screen |

## Review, copy, write

`R` (or Return once the five parts are done) shows the review: the drives'
table, the clock and time zone, the sysop's handle, the board's name and
the modem.
A number goes back to that part; `C` (or Return) goes on:

1. **The file copy** (`sub.su.copy`): each file on the boot disk goes to
   the drive it belongs on, by its name's prefix (DATA_FILES.md, "Where
   they are"): `i.`, `i/`, `sub.`, `++ `, `ml.` and `im 128` to the Module
   drive, `s.` to System, `nm.` to E-Mail, `e.` to Etcetera, `d.` to Directory, `u.` to User. A drive that
   is the boot disk itself keeps its files where they are. Each file is
   copied with `++ copier`, then compared with the boot disk's; an old copy
   on the drive is scratched first. `bd.data` and `boot 128` stay on the
   boot disk. The boot disk's directory is read first, each name shown
   as it's read, with a count. Then each drive that gets files is checked
   for room: if its blocks free, plus what any old copies of its files take,
   are fewer than the files need, setup says how many it needs and has and
   asks "Copy anyway?" (No goes back to the review, where you can pick
   another drive). Then the copy has the screen to itself:
   each file, the device and drive it goes to, and the Good, Bad and
   Bytes counts. A file that fails is written to `setup.log` on the boot
   disk with the reason, and the copy asks: `R` copies the failed files
   again, `V` shows `setup.log`, `G` goes on and `B` goes back to the
   review (then "Keep setup.log?": No deletes it). A drive that fills up
   (72, disk full) isn't tried again: the rest of its files count as failed,
   and `setup.log` has one line for them. The boot frame comes
   back after the copy. With a disk set, each disk's files in turn ("The disk
   sets", above), with the room checked again for each disk.

   RELative (REL) files can't be copied as a stream of bytes, so they're
   copied after the rest, as Copier 3.0 copies them: the original's record
   length and number of records found by positioning in it a bit at a
   time, the copy made with the same, and its records copied one at a time
   with `++ 2`, Copier 3.0's copier. Each copy is checked by finding its
   record length and number of records again.
2. **The configuration files** (`sub.su.write`): `bd.data` on the boot
   drive (where `e.data` is, and the main prompt), then `u.config` (the
   sysop's account), `u.index`, `e.stats`, `e.data` and `e.access` on the
   drives chosen, and the day's log. With a modem, `sub.su.modem` then
   writes `e.i.modem` and `e.modem`.

Setup ends by reminding you to run `IM` once online, to finish the
configuration, and the Base Editors for the message bases and the U/D and
U/X libraries. Then the BBS boots.

## What the file copy doesn't do yet

- **System files (`s.`):** the screens and menus. Image 128's boot disk
  has only a few of them (`s.visual`, `s.visual 80`, `s.m.protos`, and
  the time zone and DST files, `s.timezones` and `s.dstrules`); the rest
  are on the Image BBS 3.0
  release's `MASTER D2` disk, which the disk sets have (above). From
  `image128.d81` alone they aren't copied to the System drive.
- **Etcetera files (`e.`):** the shipped tables and settings (`e.macros`,
  `e.say` and the rest, DATA_FILES.md) aren't on `image128.d81`
  either (the disk sets have 3.0's); setup writes its own (`e.stats`, `e.data`, `e.access`).

Without a disk set, put the System and Etcetera files on by hand. With c1541, from
the 3.0 release disk to the drive's disk image, giving `,s` for a SEQ file:

```
c1541 "MASTER D2 231231.d81" -read "s.welcome 1 80,s" "s.welcome 1 80"
c1541 build/s_files.d81 -write "s.welcome 1 80" "s.welcome 1 80,s"
```

(Detach the disk in x128 first, and run `tools/diskcheck.py` on it before
and after.) On real hardware, use a file copier that copies between drives;
once the BBS is running, the sysop at the console can also choose
`Copier` from the transfer protocols (SYSOP_COMMANDS.md, "File transfer
protocols"), which copies files between two of the BBS's drives.

**Today in History** comes as a package, `today-hist.pkg`: above, "Installing
Today in History". It's on the 1581 set's second disk, and on a 1541 disk of
its own, `build/image128-today.d64`. Its files are
also on `build/features.d81`, one by one.

**The test modules**: `i.test calls`, `i.test clocks` and
`i.test lightbar` are on `build/features.d81` too, with the four pages
`i.test calls` loads (`i/test calls 0`, `20`, `40` and `60`). The BBS
runs without them. To try the `&` calls or your clocks, copy all seven to
the Module drive the same way, then `R` at the main prompt runs them. Or
install `image-tests.pkg` from the 1581 set's second disk, which has them all.
