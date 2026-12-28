# Appendix: Changelog

What changed and when, newest first. The chapters before this describe
Image BBS 128 as it is now. A number such as #180 is the pull request a
change came from (PULL_REQUESTS.md). Most of what's new, and the bugs
fixed, are in New in Image 128 and Fixes in Image 128, without dates.

## December 28, 2026

- **Two stations starting at once don't lock up.** On a multiplexed Lt. Kernal, both
  did auto-maintenance at the same time, and one could stop for good. Now one
  does it while the others wait, saying which station is at it, and entries in the
  day's log wait for it too (#117). Copy the new `ml.buf`, `ml.low`, `ml.res2`,
  `im 128`, `i.lo`, `i.UD` and `i.UX`, all together.

## December 27, 2026

- **`SH` works outside Instant Mode:** it logs you off without hanging up, then
  on again as another user (#111).
- **One account, one station.** On a multiplexed Lt. Kernal, an account that's on
  at one station can't log on at another; the console can go on anyway (#111).
  Copy the new `im 128`, `i.lo`, `sub.misc`, `sub.comm2` and `++ chatmode`, all
  together.
- **`RL` is gone:** it only restarted the module in memory, and wasn't in the
  manual. `SH` (Switch Handle) is the command for going on as another
  account. Copy the new `i.main`.
- **`make disks`** makes the disk sets, seven 1541 disks and two 1581 disks
  (Setting up, "The disk sets"). It runs `asm/build.sh`.

## December 26, 2026

- **Today in History is a package,** `today-hist.pkg`, on the 1581 disk set's
  second disk, and on a 1541 disk of its own, `image128-today.d64`: its login
  module, its AutoMaint module and the twelve months' files. `PK` copies them and turns it on (Setting up, "Installing Today in
  History"). The two modules aren't on the BBS disk any more.
- **`PK` doesn't freeze reading a package from a 1541 with JiffyDOS.** If the
  drive's motor had stopped while `PK` was busy elsewhere, the drive could wait
  for good, and the BBS with it. Copy the new `i.PK`, `i/PK.check`, `i/PK.plan`
  and `i/PK.copy`, all together.
- **The logon goes straight on when there are no facts yet,** in place of an empty
  screen and "Smack A Key". Copy the new `i/lo-today`.
- **A modem that doesn't answer no longer stops the BBS** at startup or after a
  call. The idle screen says `No Answer From Modem`, and the BBS tries again every
  10 minutes (#110). Copy the new `sub.modem` and `i/lo.idle`, both together.

## December 24, 2026

- **The test modules are a package,** `image-tests.pkg`, on the 1581 disk
  set's second disk. Install it with `PK` if you want it (Setting up, "The
  disk sets"). Image BBS 3.0's files on that disk are as they were.
- **`PK` copes with packages of many files:** it no longer stops at the More
  prompt while it checks and copies, allows room for a long receipt, and removes
  an add-on with more than about 20 files you may have edited (that was an error).
- **Idle commands work whatever their class.** A command that ran an `i.` module ended
  in "Time Limit Exceeded", an `i/` one in error 12 and an `i/lo-` one in error 17.
  `i.edit idlecmds` also refuses `r`, the idle screen's own Run a Module.
  Copy the new `i/lo.idle` and `i.edit idlecmds`.
- **The idle screen comes back after `7` (Set Password).** It used to leave the
  password prompt on the screen. Copy the new `i/lo.idle`.

## December 23, 2026

- **`PK` installs, lists, removes and makes add-ons,** each one package file with
  a checksum for every file in it (Sysop Commands, "`PK`") (#156).
- **`UP` updates Image's own files** from a disk: each goes to the drive it
  belongs on, and the one it replaces is kept, so you can put it back. On a BBS
  that's already set up, copy `i.UP` and add the command (Sysop Commands,
  "`UP`") (#160).
- **A board's serial number shows at logon,** as `S# G0895` under the copyright
  line. A build has none, and shows none, until `tools/serial.py` sets it in
  `boot 128`. Copy the new `boot 128` and `ml.` files together.
- **`EXTRA_MODULES=`** _directory_ `asm/build.sh` also builds modules kept
  outside the repository, onto a disk of their own, `build/extra.d81`.
- **A form for typos and mistakes in the manuals,** next to the bug reports.
  Known Issues lists the chapters of the Programmer's Reference Guide still
  to come from Image BBS 3.0's.
- **Forms for reporting bugs and alpha test results** on GitHub's Issues page,
  with a bug report for sysops and one for callers; Installing and Alpha Testing link to them.
- **The lightbar's `Dcd` and `Dsr` labels are now `DCD` and `DSR`.** A BBS
  that's already set up keeps its own labels: change them in `IM` H's Lightbar
  Labels (page 4), or copy the new `e.lightbar` if you haven't changed any.
- **Lightbar Defs says "(missing text)"** for a checkmark with no help text, such
  as when `s.lightdefs` isn't on the System drive. It showed `^`. Copy the new
  `i/IM.lightbar`.
- **Checking the lightbar's left `Dbg` turns debug mode on,** and it starts
  unchecked. The help text and `i.LB` had it the other way round, as `Trb`. On a
  BBS that's already set up, uncheck it in Lightbar Defs (page 4, 9) unless you
  want debug mode, and copy the new `s.lightdefs` and `i.LB`.
- **Missing files and failed saves are noticed** in several places that took them
  for a success. Setup says when `d.data` isn't there, converting from Image
  BBS 64; Lightbar Labels and DST Rules show the drive's error when a save
  fails; and posts have no stray `^` line when there's no `nm.origin`. Copy the
  new `i/IM.lightbar`, `i/IM.dstrules`, `i/MM.sb-post`, `sub.clocks`,
  `sub.info`, `sub.su.convert` and `i/test calls 0`.
- **The visual editor splits and joins lines:** Return in the middle of a line
  moves the rest to a new line, and Delete at the start of one joins it to the
  line above. `Ctrl-O` inserts a line and `Ctrl-K` or `Ctrl-U` deletes one, as
  Esc `I` and Esc `D` do. Copy the new `++ visual`, `s.visual` and
  `s.visual 80` (#215).

## December 22, 2026

- **The visual editor inserts and deletes lines:** Esc then `I`, Esc then `D`.
  `EP` has an eleventh option, C128 Esc Codes, for callers on a 128 in 128
  mode. Copy the new `++ visual`, `sub.editor`, `sub.param1`, `s.visual` and
  `s.visual 80` together (#213).
- **`ED`, the account editor, is new inside:** both pages show every field by
  name; dates have an editor of their own; the access group, computer,
  protocol, time zone and flags are picked from lists; and `ED5` goes straight
  to account 5. A record too long for the disk is refused at the field, not
  when it's saved. On a BBS set up before this, copy the new `i.ED`, then turn
  on Ignore Extra for `ED` in `IM`'s ECS editor (#157).
- **`NEW` sets things up by computer type:** screen size, line feeds,
  translation and U/D protocol, then asks for the editor, cursor menus and
  More prompt. Atari 8-bit callers get ATASCII, also as `AT6`. This changes
  the machine language, `im 128` and most modules: copy them all, and
  `t.ascii` and `t.atascii` to the Module drive (#164).
- **Setup has a Modem part,** which checks that the modem answers. Copy the
  new `ml.rs232`, `i/su.config` and `sub.su.modem` (#163).
- **`IM`'s Modem Config has No Modem** (`J`, `B`, then `5`), so the BBS starts
  without waiting for one. Copy the new `i/IM.modem` (#176).
- **The idle screen's `r` runs a module** without logging on, and comes back.
  Copy the new `i.lo`, `i.main` and `i/lo.idle` (#177).
- **Holding the space bar stops stacked commands** and says "Commands
  Stopped." Copy the new `im 128` (#167).
- **A number at the main prompt that isn't one of your macros** says "Unknown
  Command"; it used to run itself for ever. Copy the new `i.main` (#166).
- **`i.tests`, a menu of the test modules, and `i.test clockrate`,** which
  checks the clock's speed, are on `features.d81` (#175).
- **Sysop Commands covers the callers' commands** too, such as `SB`, `UD`,
  `EP` and `PF` (#197).
- **Alpha Testing** is a new chapter: what hasn't been tried yet, as checks
  anyone can do, and what to put in a report (ALPHA_TESTING.md).
- **Copier 3.0 (`CP3`) shows its defaults, and Return takes them.** The Device
  and Drive prompts have the default in brackets: 8 for the source, 9 for the
  target (8 if the source isn't 8), drive 0. Return at Device used to pick
  device 0, the keyboard, so Blocks Free stopped with "not output file error".
  A device that isn't 8-29, or a system drive 1-6, asks again. The other
  prompts say what Return does, such as `(RETURN=No)` or `(RETURN=Menu)`.
- **Copier 3.0, a system drive as the target** copies to that drive's own
  drive number; it used the system drive's number instead. A blank New Name,
  when a file exists already, asks again.
- **Copier 3.0's menu is centered** on an 80-column screen, and so are its
  message boxes. T changes the Tone line itself (it wrote over the DOS Command
  line), F takes a whole device and drive such as `10,12` (it kept the last
  prompt's length, 2 or 3 characters after a Device or Drive prompt), and with
  no printer on, Read a File goes back to the whole menu.
- **`i.CP.v3.1` is `i.CP 128` now**, and `CP3` in `e.ecs.main` runs it by
  that name. On a BBS set up before this, copy `i.CP 128` to the Module
  drive, then in `IM`'s ECS editor: Find `CP3`, Edit its Filename to `CP 128`,
  Save. After that you can scratch `i.CP.v3.1`.
- **Setup checks for room before it copies:** a drive that's too small for
  its files is caught before anything is copied ("Copy anyway?" [No]), and
  once a drive fills up (72, disk full) the rest of its files aren't tried.
  Setup's own messages and `setup.log`'s lines wrap between words, and the
  boot frame no longer keeps "Insert All System Disks" when setup starts.
  Copy the new `im 128`, `sub.su.copy` and `sub.su.drives`.

## December 21, 2026

- **Cursor Down in the visual editor left the cursor where it was on the
  screen**, while the editor counted it a line lower, so what you typed next
  landed on another line than it showed. It moves now.
- **Posts written in the visual editor were filed blank.** After Ctrl-X the
  message base asked the loaded overlay who it was, and `++ visual`
  took the question for "start a new text": the editor opened again, empty,
  and that is what was filed. It answers the question now. Editing a post
  with E went wrong the same way: after the editor the message base didn't
  check which overlay was loaded, so the edit was saved blank. Copy the new
  `++ visual`, `i/MM.sb-edit` and `i/MM.sb-mail` to the Module drive.
- **Extra minutes in the message bases:** set them in `IM`, Base Editors,
  Editor Utils, Reledit, `M` (0 to 100; 20 until you do). They were
  always 20. `IM`'s Run Sigedit no longer has its unfinished message base
  part: add and edit message bases in Reledit. Copy the new `i.SB`,
  `i/SM.reledit` and `i/SM.sigedit` to the Module drive.
- **`IM`, Base Editors, Editor Utils, B Run Sigedit** runs the SIG editor
  (`i/SM.sigedit`). It used to say "This function for future use", as in
  Image 3.0. Copy the new `i.SM` to the Module drive.
- **`FG` is `GC` now** (force a garbage collection, a local command), in
  `e.ecs.main` and the local help menu (`s.menu 4`). On a BBS set up before
  this, `FG` keeps working until you change it in `IM`'s ECS editor (Find
  `FG`, Edit its command to `GC`, Save) and copy the new `s.menu 4`.
- **`FM`** (Forced Mail) works at the main prompt, as the local help menu
  said: it's in `e.ecs.main` now, for the sysop in pseudo-local mode, and runs
  `i.FM`. On a BBS set up before this, add it in `IM`'s ECS editor: Add, Command
  `FM`, Location 1 (File), Method 1 (GOTO), Filename `FM`, Access group 9,
  ZZ Locked yes; then Save.
- **`ME` is gone**: it was `SH` (switch to another handle or ID) under a
  second name. `e.ecs.main` no longer has it, and the local help menu
  (`s.menu 4`, `??`) lists `SH` instead. On a BBS set up before this,
  `ME` still works until you take it out: in `IM`'s ECS editor, use Find,
  Delete and Save. Copy the new `s.menu 4` to the System drive
  too.
- **Disk sets.** The build makes Image 128 on two 1581 disks or seven 1541
  disks (`image128-disk-1-of-2.d81`, `image128-disk-1-of-7.d64` and so on),
  the second 1581 disk and the last 1541 disks with Image BBS 3.0's System and
  Etcetera files. Setup copies each disk in turn and asks for the next
  (Setting up, "The disk sets").
- **The status area's Area field** shows a name with colors in it, such as
  the User List's or a U/D library's, up to its full 21 columns. The colors
  used to count as characters, so such a name was cut short.
- **The test modules** (`i.test calls`, `i.test clocks`, `i.test lightbar`
  and the pages of `i.test calls`) moved from `image128.d81` to
  `features.d81`, which leaves the BBS disk more room. Copy them to the Module
  drive to use them (Setting up, "Today in History" and "The test
  modules").

## December 19, 2026

- **Choosing files is the same everywhere.** Multi-Scratch in `CP`, the
  Lt. Kernal File Utility, a U/D library's `UM`, Image Terminal's
  Multi-Upload, `UX`'s Multi-Download and one version of `DE` (`i.DE2`) now
  share one file picker, in `sub.sysdos` (#180, #182, #183). Update
  `sub.sysdos` together with `i.CP`, `i/SM.lk util`, `i/MM.ud-local`,
  `i.t`, `i.UX` and `i.DE2`.
- **`CP`:** Multi-Scratch from the idle screen restarted the BBS at the 11th
  file. It takes up to 100 (#180).
- **Lt. Kernal File Utility:** Return by itself leaves the From and To
  prompts, which had no way out, and "Illegal Device" says which device to use
  (#181).
- **U/D library `UM`:** the files it has already are named after you've
  chosen, not beside each one. A full library says so before asking for a
  pattern. It offers PRG, SEQ and DEL files only (#182).
- **`UX` Multi-Download:** time and credits are checked once you've chosen,
  not at each file. Abort in A)dd keeps the files you had. Sizes are in blocks
  in every library (#183).
- **`CP.v3.1`** (Copier 3.0) lost some unused code; it works as before (#183).

## December 14, 2026

- **Known Issues:** a tab code printed as text was seen, once.

## December 10, 2026

- **The status area's colors** come from a color theme, which you choose in
  `IM` H.

## December 3, 2026

- **Image Terminal's phone book** shows its 20 entries in two columns, as a
  lightbar.

## December 1, 2026

- **Setting up:** REL files are copied too, a record at a time, as Copier 3.0
  does it.

## November 30, 2026

- **Idle screen:** `5` (Garbage Collect) goes on to show the memory figures.
- **80-column status area:** text a module puts there shows at once, and the
  `Swp` indicator, which never lit, does.

## November 27, 2026

- **Logging off:** what a caller sees is a list of modules you can edit in
  `IM`, Logoff Mods. `i/lo.logoff` had a fixed menu: the stats, then
  Disconnect, Feedback, Lotto and Return to BBS.
- **Status area:** a number shown in the window at the right of row 22 is
  readable; it was garbage.

## November 26, 2026

- **Idle screen:** `3` (View Blocks Free) lists the six system disks as the
  boot screen does, with the kind of drive each is on.

## November 23, 2026

- **Boot screen:** the blocks-free list shows each drive's kind.

## November 20, 2026

- **Transfer protocols:** Punter and Xmodem are built for the 128.

## November 18, 2026

- **Image Terminal's phone book** keeps a graphics mode and a speed for each
  entry (#12).

## November 17, 2026

- **Prime Time** can run past midnight. An End Time earlier than the Start Time
  never turned it on.

## November 15, 2026

- **Prime Time:** noon and midnight show as they should. They showed as `12AM`
  and `0AM`, and a typed `12P` never matched. The Misc. Features line shows the
  setting as it is now.
- **ANSI callers** get the Esc codes sent to them, for colors and moving the
  cursor (#11).

## November 14, 2026

- **[`LTK`](SYSOP_COMMANDS.md#ltk-lt-kernal-chat)** (Lt. Kernal Chat) is in the command set a new system starts with,
  `e.ecs.main`. A BBS set up before then needs the entry added in `IM`.

## November 11, 2026

- **Known problem:** the visual editor crashed starting from `WF`, once in two
  tries.

## November 8, 2026

- **The visual editor** came to the 128, with pages, word wrap and a help
  screen added.

## November 2026

- **Memory:** 30K for variables and strings; it was 20K, as on the C64.

## October 29, 2026

- **The login module `i/lo-question`** is now `i/lo-sysop info`. The release's
  `i/lo-sysop.quest`, an older copy with 12 fields (a "Board No." instead of the
  telnet address, and no network), is gone.

## October 28, 2026

- **Carrier detect:** the `Dcd` checkmark stays on once you set it. It went back
  off every few moments.
