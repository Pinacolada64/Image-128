# Package manager: design (draft, 12/14/2026)

A way to install, list, upgrade and remove add-ons (games, login modules,
utilities) from within Image BBS 128. An add-on travels as one file, a
*package*. The BBS unpacks it, puts each file on the Image drive it belongs
on, hooks it into the BBS (a command, a login module...), and remembers what
it did so it can be undone.

Phases 1 to 4 are written: `tools/mkpkg.py` (the PC side), `++ copier`, and
`PK`'s installing and making packages. The rest isn't. It answers the two "to decide" questions of
TODO's "an installer for add-ons" item (11/13 and 12/14/2026):

| Question | Answer |
|---|---|
| The archive format: Ray Kelm's `.sdp`, or our own? | Our own, below. It borrows its layout from NetFile's packages, which `++ copier` can already unpack |
| Which drive does `installer.log` go on? | Etcetera (3), where the BBS's other logs are. (`setup.log` is on the boot disk, not the System drive, only because setup runs before the drives are known) |

## Why not `.sdp`

`.sdp` (SDP, "Self-Dissolving Packer") is documented in ImageBBS3's
`asm/sdp900705.lbl`. A 666-byte C64 program comes first (`SYS 2061`), then at
file offset `$29c` a record per file: name (16 bytes, padded with zeros),
type letter (1), length (2, low byte first), the bytes; a 0 ends it.
Eight samples were decoded (12/14/2026): six are whole, `callback.sdp` has no
0 at the end, and `HB mod.sdp` is cut off halfway through its only file.

- It holds whole files in C64 memory, `$0a9b`-`$9fff`: about 37K in all.
  Wordle is 64K; Empire's texts alone are 155K.
- It says nothing about drives, versions, setup or what the add-on needs, and
  has no checksum: nothing would notice `HB mod.sdp` is damaged until it ran.
- The add-ons in old `.sdp` files are C64 ones, and have to be ported first.

A PC tool to list and unpack them (`tools/sdp.py`) is worth having for
porting. The BBS doesn't need to read them.

## The package file

Named `<id>.pkg` by custom, but known by its first line, not its name. SEQ or
PRG, whichever it arrives as. Three parts:

1. **The manifest**: text lines (PETSCII, a Return after each, 79 characters
   at most: `&,2,3` reads up to 80), ending with a `^` line.
2. **The files**, in the manifest's order. Each is its `f` line again, then
   its length (3 bytes, low first), then its bytes. `++ copier`'s `&,16,2`
   reads exactly a length and that many bytes.
3. **A last `^` line**. Anything after it is ignored: Xmodem pads a file's
   last block.

Repeating the `f` line means the copy never holds the list of files in
memory. Empire has dozens, and setup's copy has shown what nearly full string
space does (TODO, "memory damaged during setup's copy").

### The manifest

The first character says what a line is. Wordle's:

```
image package 1
n wordle
t Wordle
v 1 1.0
k 1
a Ryan Sherwood
i A new five-letter word every day, with a leaderboard.
f p 5 - 008374 e044 i/GF.wordle
f s 3 - 007458 1faf e.wordle.ans
f s 3 - 049062 a6ff e.wordle.all
f s 3 - 000838 f992 e.wordle.days
d 3 - e.wordle
d 3 - e.wordle.hol
d 3 - e.wordle.ok
d 3 k e.wordle.sc
d 3 k e.wordle.top
r gf wordle Wordle
m Choose Z on Wordle's menu: R builds the word lists, H the holiday list.
^
```

| Line | Is |
|---|---|
| `image package 1` | the format's version |
| `n` | the add-on's id: 1 to 11 of `a`-`z`, `0`-`9`, `.` and `-` |
| `t`, `a`, `i` | title, author, description (`i` may repeat) |
| `v` | release number, then the version as shown. Only the release number is compared: as numbers, 1.10 is less than 1.9 |
| `k` | the API level it was built for (below) |
| `u` | an add-on it needs: id and lowest release |
| `f` | a file: type (`p`, `s`, `u`), Image drive (1-6), flag, length, CRC, name |
| `b` | `b name = old name`: what to call a file of that name that's already there (below) |
| `d` | a file the add-on makes itself: drive, flag, name. Never copied |
| `r` | a registration (below) |
| `m` | shown after installing |

Flags, so that the package says what is the sysop's or the callers' to keep:

| Line | Flag | Upgrade | Removal |
|---|---|---|---|
| `f` | `-` | replaced | scratched |
| `f` | `c`, a file the sysop is expected to edit | the one there is kept | asks; kept by default |
| `d` | `-`, can be made again (Wordle's word lists) | kept | scratched |
| `d` | `k`, scores and the like | kept | asks; kept by default |

The `f` line has fixed columns, with the name last as it may have spaces.

**Finding the `d` files.** `mkpkg.py scan` reads a module's source for the
files it makes, adds to, scratches and reads (through `im`'s lines 4, 18, 19,
32, 36 and 37, `open`, `&,60,3` and channel 15). `build` scans the package's
modules and warns of a file made with no `d` or `f` line. It's a help, not a
proof: it can't follow every string. It finds all five of Wordle's.

**REL files** aren't carried in format 1. Wordle and Empire both make theirs,
so `d` lines cover them.

**CRC** is Xmodem's (CCITT, `$1021`), whose table code is in
`asm/xmodem.asm`. It catches damage, not malice: see "Trust".

### API level

A built module has the ML's addresses in it (`{sym:...}` from `equates.asm`)
and jumps to fixed lines in `im`, so it only works on a system where those
agree. The *API level* is a whole number for that agreement, starting at 1. It
goes up when an address or line that modules use moves.

`i.PK` has its system's level as a constant, and won't install a package
with a different one. To keep it honest, `packages/api.txt` records what the
level stands for: the value of each `equates.asm` name the modules use, and the
`im` lines the preface names. `mkpkg.py build` stops if one has changed or
gone; `mkpkg.py api --bump` starts the next level. Set `ak` in
`i.PK` to it too (`mkpkg_test.py` checks that they agree). It can't see a change in
what an `im` line or an `&` call *does*: bump it by hand for those.

## On the BBS

`PK` at the main prompt (free in `e.ecs.main`; sysop only) runs `i.PK`. An
`i.` module of its own, not another `IM` screen: `IM`'s menu already has 15
items, and this way its arrays aren't in memory during an install.

| Module | Does |
|---|---|
| `i.PK` | the menu (Install, List, Remove, View log), choosing a package file |
| `i/PK.check` | reads the manifest, checks every file's CRC |
| `i/PK.plan` | conflicts and free space: asks every question |
| `i/PK.copy` | copies the files |
| `i/PK.reg` | adds and removes registrations |
| `i/PK.remove` | removes an add-on |
| `i/PK.make` | asks what's in a new package |
| `i/PK.pack` | writes it |

### Installing

All questions come before the first write, so the copy can run unattended.

1. **Read** the manifest. Show the title, version, author, description and
   files. Stop if the API level or a needed add-on is wrong.
2. **Check** the whole package against its CRCs. A damaged or cut-off one is
   refused here, with nothing changed.
3. **Plan.** For each file already there that isn't this add-on's own: rename
   the old one, delete it, or skip (or the same answer for all). Then compare the blocks needed with
   those free (`gosub 61`), adding up Image drives that share a disk. Each
   registration is asked about too, in words ("Add the command PKDEMO (sysop
   only)?"); one the sysop declines is an `n` line in the receipt. The
   answers are a string with a character per file, so 254 files at most.
4. **Copy.** Each file is written as `pk.tmp` on its drive and checked against
   its CRC. Only then is the old one renamed or deleted and `pk.tmp` given its
   name, so a failure never leaves half a file under a real name.
   The screen: the copier draws each block on rows 2-8 and counts on row 15.
   `PK` writes the ` Good:  Bad:  Bytes:` line there, and lists the files in a
   window between, rows 9-14.

   Before `PK` reads on in the package after a pause (another drive's work, or a
   question), it calls line 3805 (`pk.wake`) in `i.PK`. JiffyDOS's 1541 ROM reads a sector
   without starting the motor when the head is on its track (`$22` in the drive)
   already. That read normally fails and is tried again with the motor on, but if the disk
   stopped with a sync mark under the head, the drive waits for good. `pk.wake`
   writes 0 to `$22` with `m-w`, so the ROM seeks, which starts the motor. `pk.open`
   (3800) turns it on, in `j4`, only for a ROM with that code: `c5 22 f0` at `$fb7a`,
   read with `m-r`. JiffyDOS's SX-1541 and 1571 ROMs have the same code at other
   addresses, and aren't covered.
5. **Register** it.
6. **Finish:** show the `m` lines, forget `im`'s loaded-module names (`p1$`,
   `p2$`, `ml$`, `lm$`: otherwise it may run the old module still in memory)
   and the kept blocks free (`bf()`).

The new name for an old file comes from the package's `b` line, much as a
Debian package says what it diverts or replaces: its author knows which files it
may meet, and what else looks for them by prefix. With no `b` line, or if that
name is taken too, the sysop types one. There's no automatic name.

Some names are always refused: `im 128`, `boot 128`, `bd.data`, `ml.*`,
`++ *`, `e.data`, `e.access`, `e.stats`, `u.config` and `u.index`.

### Receipts

Each installed add-on has a SEQ file on the Etcetera drive, `e.pk.<id>`: its
manifest, plus a line for each thing done (copied, renamed from and to,
deleted, skipped, registered), added *as it's done*. The last line is `ok`.

- **List** is the directory of `e.pk.*`. There's no central index to damage.
- A receipt with no `ok` is an install that was interrupted. `PK` offers to
  install it again or remove what got there.
- `installer.log` has the same lines with the date and time, for every install
  and removal, and is never read by the program.

### Registrations

Each kind has three routines: is it there, add, remove.

| Kind | Where | Limits and notes | Phase |
|---|---|---|---|
| `ecs` command module access credits | `e.ecs.main`, by `&,42,2` to `&,42,5` | about 760 of 1728 bytes are free: 23 long commands. If the command is taken, ask for another | 3 |
| `login`, `logoff` | `e.loginmods`, `e.logoffmods` (`&,60`) | 40 entries | 3 |
| `maint` | `e.maintmods` (SEQ) | | 3 |
| `gf` file title | a General Files library, `d.*` (`&,60`) | 60 entries a library; asks which library | 6 |

Removal only takes out an entry that still matches the receipt: a command the
sysop has since pointed at something else is left alone. Until a kind is
written, `PK` shows the line as an instruction to do by hand.

### Removing and upgrading

**Remove** refuses if another receipt needs this add-on. Otherwise it takes
out the registrations, scratches the files, offers to put back any it renamed,
and scratches the `d` files that can be made again. It asks about `c` files and
`d` files marked `k` (the scores), keeping them by default. The receipt goes
last.

**Upgrade** is installing a higher release over a receipt. The add-on's own
files are replaced without asking, `c` and `d` files are kept, and files the
new release no longer has are scratched. Registrations aren't added twice.

### Making one

`C` in `PK` makes a package from files on the BBS. `i/PK.make` keeps the
answers as manifest lines in `jb$()`, 1-4 being the name, title, version and
author, with each `f` line's length and CRC still zeros; its menu adds, changes
and deletes lines. `i/PK.pack` checks that the lines fit together (each `r` and
`b` line's file is packed), reads every file once for its length and CRC
(`&,16,5`, `&,16,6`), compares the room, then writes the manifest in the order
above and the files (`&,16,0`). `i/PK.check` reads the result back. If any of it
fails, `i/PK.make` goes on with the same lines. Revising a package (phase 5) is
this with the lines read from one.

The same rules as `mkpkg.py`: names, protected files, 2 to 999,999 bytes.
It doesn't scan a module for the files it makes, as `mkpkg.py scan` does.

### Trust

A module can do anything the BBS can, and nothing here prevents that. `PK`
shows every file and registration first, only the sysop can run it, and an
upload is never installed by itself.

## Traps for the code

- **Closing channel 15 closes every file open on that device.** `im` lines 3,
  4, 18 and 19 all close it, so none of them may be called while the package
  is open on #3 (as `sub.su.copy` found). The copy keeps its own command
  channels open throughout, and the receipt is added to between files, with #2
  closed.
- **`&,16,2` with a length of 0 ran away** (fixed 12/14/2026): it read a byte,
  then counted down from 0 to `$ffffff`, copying the rest of the package.
  `mkpkg.py` refuses empty files anyway, for older copiers.
- **A 1-byte file can't be read back.** A 1581 doesn't set `st` at its one
  byte, and goes on sending others (seen from plain BASIC in VICE,
  12/14/2026), so a copy of one would always seem damaged. `mkpkg.py` refuses
  those too.

On a Lt. Kernal with two stations, take a lock (`&,13`) for the whole of an
install or removal.

## The ML: `++ copier`

Three calls, added 12/14 and 12/15/2026 (`asm/copier.asm`):

| Call | Does |
|---|---|
| `&,16,4` | reads a length (3 bytes) and that many bytes from #3, writing nothing: to check a file in a package, or skip it |
| `&,16,6` | the length of the file `&,16,5` read: `a%` its low 16 bits (signed), `b%` its high byte |
| `&,16,5[,lfn]` | reads #3 (or file `lfn`) to its end: to check a file just written. `&,16,5,2` while the package is open on #3 |

`a%` is 0, or 1 if #3 ended too soon (`&,16,5`: if the drive gave an error,
such as a file that isn't there). `b%` is the CRC as a signed integer; to
compare it with an `f` line:

```
c=b%:if c<0 then c=c+65536
if a% or hex$(c)<>mid$(l$,16,4) then ...
```

`tools/pkgcrc.py` runs them in x128 on packages from `mkpkg.py`.

## On the PC

`tools/mkpkg.py` (its `--help` has the details; `tools/mkpkg_test.py` tries
it), with one recipe per add-on in the repo, `packages/<id>.txt`: the manifest,
with a file on the PC in place of each length and CRC.

- `build` writes `build/<id>.pkg` from the recipe and `build/`'s modules;
  `--from` takes them from another checkout, for an add-on on its own branch;
- `list`, `check` and `extract` read one;
- `scan` and `api` are above;
- `tools/disksets.py` makes one with no recipe, from the files themselves:
  `image-tests.pkg`, the test modules, on the 1581 set's disk 2;
- `asm/build.sh` builds `today-hist.pkg` (Today in History) from its recipe, for the
  same disk. It isn't named `today`, as `today.` is its data files' prefix;
- it refuses files under 2 bytes, bad or protected names, a name listed twice, and a
  registration whose module isn't in the package. `*` for a drive goes by the
  name's prefix (DATA_FILES.md).

## Phases

Each is its own branch, and useful by itself.

| | What | Done when |
|---|---|---|
| 1 (done 12/14/2026) | `tools/mkpkg.py`, Wordle's recipe | `extract` gives back Wordle's files byte for byte; a cut-off package fails `check` |
| 2 (done 12/14/2026) | `++ copier`: the CRC calls, the 0-length fix | a stand-in test matches `mkpkg.py`'s CRCs, in 40 and 80 columns |
| 3 (works on a 1581, 12/14/2026; still to try: a Lt. Kernal LU, and playing Wordle once installed) | `i.PK`: install, list, remove; log and receipts; `ecs`, `login`, `logoff`, `maint` | Wordle installs on a 1581 and on an Lt. Kernal LU and plays (its `gf` entry added by hand); removing it leaves the directory as it was; an install stopped halfway can be removed |
| 4 | `PK` makes packages (`C`) | one made on the BBS has the same manifest and files as `mkpkg.py`'s from the same recipe |
| 5 | `PK` revises a package: reads one, changes its lines and files, writes the next release | a release 2 made from release 1 and a changed file |
| 6 | Upgrades; `gf` | Empire installs (many files, several modules), then upgrades with its scores kept |
| 7 | Setup's Optional Features with the same code, Today in History as the first package (made 12/26/2026: `packages/today-hist.txt`) | `today-hist.pkg` installs from setup |

Left for later: REL files in a package, fetching packages over the network,
and updating Image itself. That last one replaces `im` and the ML, which have
to change together and need a reboot.

Wordle is first because it's small and at hand, and Empire second because it
tests the limits. Both are still on their own branches (`wordle`, `empire`).

## Decided (12/14/2026, the user's)

- `.pkg`, not `.img`, which SD2IEC and emulator users may take for a disk image.
- What a replaced file is renamed to is a field in the package (`b`), not `o.`
  and the old name.
- Removing a game can keep its scores, and the package says which files it
  makes.
