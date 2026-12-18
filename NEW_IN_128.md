# New in Image 128

Image BBS 128 is Image BBS 3.0 for the Commodore 64, ported to the
Commodore 128. Besides running on the 128, it adds these. Where a feature
has its own section, it's named in brackets: most are in this manual's
chapters, and PULL_REQUESTS.md lists the change each came from.

## The 128 itself

- **40 or 80 columns.** The console runs on the 40-column screen (VIC) or
  the 80-column screen (VDC), whichever the 128 is in at boot (Setting up,
  "Booting Image 128"). Switching while the BBS runs is planned.
- **An 80-column sysop screen.** In 80 columns the screen mask uses the
  whole width: a system box, and on row 22 the program and variable space
  (`P=`, `V=`), the BASIC line (`L=`) and the last module loaded (The
  status area).
- **2 MHz:** `++ net` runs at 2 MHz in 80 columns; `++ net`, `++ copier`
  and `++ 2` show their counters on the VDC; the lightbar's `mHz` checkmark
  shows the CPU's speed.
- **BASIC 7.0.** `im` and the modules run in BASIC 7.0, with the program in
  bank 0 and its variables and strings in bank 1; modules can use BASIC
  7.0's keywords (Programming).
- **32K for variables and strings** (3.0 on the C64, and Image 128 until
  11/2026: 20K). The swapped-out ML modules (editor, garbage collection,
  ECS, struct) wait in bank 1's own top, which the common RAM hides
  (Programming, "Memory: banks 0 and 1", with a map).
- **Error names from BASIC 7.0's own `err$()`,** not a table of Image's,
  which leaves `im` more room.
- **A module that won't load** twice within a minute stops the BBS with
  "Can't load *name*: is it on the disk?", instead of going round the error
  handler for ever.
- **The Lt. Kernal's multiplexer.** Several 128s on one Lt. Kernal hard
  drive: `&,13`'s locks between stations, setup on Lt. Kernal LUs, and
  `++ chatmode`, a chat room between stations (Sysop Commands, "`LTK`: Lt.
  Kernal Chat").

## Setting up

- **A new installer.** A menu of parts (drives, clock and time zone, sysop,
  BBS), each showing its defaults, so Return all the way through sets up a
  system, and any part can be gone back to and changed; a scan of the bus
  that names each drive, CMD partitions and Lt. Kernal LUs included; the
  files copied to the drives chosen with Image's own copier, each copy
  compared with the original (`&,16,3`), and any that fail listed in
  `setup.log`, to be copied again at once, the log viewed, kept or deleted;
  REL files copied a record at a time, as Copier 3.0 copies them;
  conversion from Image 1.2 and 2.0, asking before 2.0's own files are
  scratched (Setting up a new system). The file copy doesn't copy System or
  Etcetera files yet, or ask for more distribution disks.
- **The copy's own screen:** the boot disk's directory is shown as it's
  read, each name and a count, and the copy's progress (each file, the
  drive it goes to, Good, Bad and Bytes) has the screen to itself; the boot
  frame comes back after (Setting up a new system, "Review, copy, write").
- **The blocks-free list,** at boot and on the idle screen (`3`), shows
  each drive's device, drive (the partition or Lt. Kernal LU) and kind
  (1581, CMD HD, Lt. Kernal...​), one drive to a line (Sysop Commands,
  "Booting" and "The idle screen").

## The clock and time

- **Daylight saving time.** Rules per time zone, the clock changed when
  they say, even if the BBS was off then; `IM`'s DST Rules editor (Sysop
  Commands, "Daylight saving time").
- **Time zones** from a list of 37, each with its daylight time name.
- **More clock sources,** in `sub.clocks`, read at boot, on `Trc` and by
  `IM`'s Set Time: CMD, Lt. Kernal, DS12C887, an Ultimate (read, and
  written back) and TeensyROM, or the last AutoMaint date (`IM` K).
- **Prime Time** shown and set in `IM` (12A and 12P typed and shown right),
  able to run past midnight, and `PRIME` down the screen's right edge while
  it's on.
- **Alarms by weekday**, each checkmark shown with its label.

## The screen and the lightbar

- **The status line reworked** for 40 and 80 columns: each indicator drawn
  by one routine, three-letter labels in 80 columns (The status area).
- **`IM` H's Lightbar Labels editor** for the lightbar's 64 labels.
- **Color themes** for the status area (`IM` H, Color Theme): the
  lightbar's background and highlight (which also colors the status
  line's white bars, rows 22-24) and the screen mask's labels and
  values, from Image's own grays or High Contrast (orange and light blue,
  which colorblind callers can tell apart), saved in `e.data` record 22.
- **The border color on events** (an error, a new user, feedback, a failed
  login), while the lightbar's right `Dbg` is on.
- **The separator line `ak$`** always as wide as the caller's screen.
- **A pause indicator:** Ctrl-S, or the 128's NO SCROLL key at the console,
  lights `P` (40 columns) or `Pau` (80); the clock and time left keep
  counting while NO SCROLL holds output (The status area, "Pausing
  output").
- **`Swp` in 80 columns,** while an ML module is swapped in, as in 40.
- **A chat page flashes `&,9`'s window** (row 22, columns 64-79) in 80
  columns too.
- **The Area field names an overlay once** (`++ punter`), not its name and
  then `++` and its name.
- **The Lt. Kernal station** in the status area, to tell several stations'
  screens apart: in 80 columns a row of the system box (`LtK station 1`),
  in 40 the end of row 22, where `Image BBS 128` is (The status area).
- **`Buffer`**, the 80-column system box's RS-232 buffer count, spelled out
  (it was `Buf`).
- **`DST`, the lightbar's checkmark 64,** labeled: the daylight saving time
  alarm's trigger, which showed as `$40`.

## Callers

- **File transfers:** `++ punter` (Punter, Relaxed Punter, Image 1.3
  Punter) and `++ xmodem` with **Xmodem-1K**, new: on the C64 its 1K block
  didn't fit (Sysop Commands, "File transfer protocols").
- **`++ visual`, a full-screen editor**, alpha: pages, word wrap, a help
  screen (`++ visual`: the full-screen editor).
- **ANSI callers** get Esc through for cursor and screen codes, and one
  cursor-position code where `&,70` sent many cursor moves.
- **Lists in columns:** the time zone and protocol lists, and others that
  use `sub.columns`, in as many columns as the caller's screen has room
  for.
- **Mail file names** keep 14 characters of the handle (3.0: 13;
  `i.rename mail` renames older ones).
- **The login banners** ("Good evening, ...​", "Xpress Login Active!", "SysOp
  Instant Login", and now "Welcome, New User!") are reversed bars across
  the caller's screen, the text centered, in 40 and 80 columns.
- **Atari 8-bit callers** get ATASCII: their Delete/Back Space key is
  recognized as they connect, and Return, the cursor, reverse and the line
  graphics come out as the Atari's. Also mode 6 in Terminal Parameters.
- **A new user's settings:** the computer type sets the screen size, line
  feeds, translation and U/D protocol (asking first if this call's width or
  translation differs), then the protocol, editor, cursor menus, More prompt and
  time zone are asked, and the Terminal Parameters menu shows them all. Changing
  the computer type there offers its usual settings too. The thank-you screen,
  shown even before anyone has used `MX`, tells them about `MX`'s macros. Their
  prompts name the key their computer has: RETURN, or ENTER on an IBM or Tandy
  (`ek$`, set by `gosub 380`, for any module's prompts).
- **The new user's messages** are word-wrapped for any screen width, in
  sentence case, not laid out for 40 columns in Title Case.
- **An idle caller** is told "Sorry, Idle Time Exceeded." when the idle
  time (IM, flag 16) ends the call; "Time Limit Exceeded." is for the
  session's time running out (3.0 said that for both).

## The sysop

- **Image Terminal's phone book** keeps a graphics mode and speed for each
  entry, set when it's dialed (Sysop Commands, "Image Terminal").
- **Image Terminal's phone book** is a two-column lightbar, as CCGMS's
  dialing directory is: the cursor keys choose an entry, Return dials it
  (Sysop Commands, "Image Terminal: the phone book").
- **The modem's escape character** (S2) is a setting, `IM` J's flag 13
  (Sysop Commands).
- **The idle screen's keys** come from a table you can edit (`e.idle cmds`,
  with `i.edit idlecmds`); `T` flips the carrier detect between normal and
  inverted (Sysop Commands, "`T`: carrier detect"); `F`, `C` and `D` run
  Feedback/Mail, Copy Files and Display Files and come back.
- **`IM` H's Lightbar Defs** reads the lightbar help text (`s.lightdefs`, a
  line for each checkmark) from `i/IM.lightbar`, not `i.IM`.
- **`VL`,** a list of BASIC's variables and arrays in bank 1, and **`MM`,**
  the memory figures for each bank (Sysop Commands, "`VL`: Variable List").
- **"Image BBS 128 v1.0"** in the menu headers, the macro editor,
  Auto-Maintenance and `VE`.
- **Logoff Mods,** as the Login Mods: `IM` D's Module Editors edit
  `e.logoffmods` (`E`), and `i/lo.logoff` runs them, forced, asked or as a
  menu. Two to start with: `i/lo-online`, how long the caller was connected
  ("1 hour, 4 minutes and 9 seconds"), and `i/lo-stats`, the old logoff
  menu's activity readout (Sysop Commands, "Logoff Mods").
- **Idle tools:** the idle screen's `5` (Garbage Collect) shows the memory
  figures (`i.MM`) after it collects, and a key goes back to the idle
  screen, as `F`, `C`, `D` and `I` do (Sysop Commands, "The idle screen").
- **A multiplexed Lt. Kernal's modem setup by port:** each station reads
  its own port's setup and RS-232 driver, and `IM` takes ports 0-15.

## Programming

- **`PRINT USING` for callers:** `&,15,9` catches what BASIC 7.0's
  `PRINT USING` formats, for `&` to print (Formatting numbers); modules can
  write BASIC 7.0's keywords as they are.
- **New `&` calls** (Programming):
  - `&,13`: locks between Lt. Kernal stations;
  - `&,15,7`: centers a string for the caller's width;
  - `&,15,8`: the widest of `tt$()`, for lists in columns;
  - `&,15,9`: catches what `PRINT USING` prints (above);
  - `&,70`: puts the cursor at a column and row, on the console and for an
    ANSI caller (one `Esc[row;colH`);
  - `&,71`: stores a string variable keeping BASIC 7.0's back-links, for
    the struct module;
  - `&,72`: copies VIC screen cells to the 80-column screen;
  - `&,73`: `&,9` for a number variable (below).
- **`im` line 1 leaves the drive's status:** after positioning a REL record
  it reads the error channel into `e%`, `e$`, `t%` and `s%`, so a module
  sees error 50 (record not present) without a `gosub 5` of its own (which
  would read 00, OK).
- **`&,9` shows a number variable** in its 16-character window, as text, as
  Image 3.0's fix does (Programming, "A variable in the window").
- **`&,69`'s text on a status row** reaches the 80-column screen at once.
- **`ls`,** the TOD clock's seconds at connect, beside `lt$`, to time a
  call to the second; what `d1$`, `mn%`, `lt$`, `lt%` and `ls` hold
  (Programming, "The clock in BASIC").
- **Idle tools of your own:** how a module knows the idle screen ran it,
  and goes back there (Sysop Commands, the "Idle tools" sidebar).
- **The MCI tab** (`£←nn`) counts columns on the caller's line, not the
  console's.
- **The 128's screen editor's Esc codes** in `&` output on the console
  (clear to the end of the line or the window, and the rest).
- **`columns.lbl`**, the list-in-columns routine, as an include for `sub.`
  modules (Programming, "Lists in columns").
- **Testing:** `i.test calls` and `i.test clocks` try the `&` calls and the
  clock sources on a running BBS; `tools/` runs the BBS, setup and the
  overlays in VICE's x128 from scripts (Debugging techniques).
- **`tools/ltk_start.py`** starts the BBS on VICE's Lt. Kernal, with tcpser
  as the modem; `ltk_copy.py` copies modules onto its LUs (tools/README).
- **The build** compiles in parallel (574 s to 50 s) and closes up the
  spaces C64List leaves around `{sym:}` values (`peek( 2670+2)`).
- **`make docs` and `make manual`** build these docs as PDFs, one each or
  this one book.

## Fixes

Bugs fixed on the way, besides those of this alpha (Known issues). Those
marked 3.0 are in Image 3.0 on the C64 too.

- **The Copier** (`&,16,0`) wrote one byte too many to a file 254, 508,
  762...​ bytes long; it checks for the end of the file first now.
- **`++ path` failing to load was missed** by NetMail's `i.EM` and
  `i.NM_utils`, which then called whatever was at the overlay's address
  (3.0: a second read of the drive's status hid the error).
- **`&,20` and `&,21`** read and write the interface table as documented
  (3.0's jump table sent `&,20` to the copyright notice).
- **A boot at noon** showed 12:52 AM: writing hour 12 to the clock chip
  flips its PM bit only when the byte changes.
- **The boot frame** after "Clock Set." is in its own colour again.
- **The idle screen's Off time** is in the BBS's time zone; after a caller
  in another zone it was shown in theirs.
- **`IM`'s DST Rules:** `C` (check the clock by the rule) after Time Zone
  stopped with `?illegal quantity`: the rules' list is cleared before
  they're loaded, so the time zone list left in `tt$()` isn't read as
  rules.
- **A DS12C887 at noon** (in VICE) read as 12 AM for the hour: `sub.clocks`
  writes register B back, so VICE reads the hour in the chip's own mode.
