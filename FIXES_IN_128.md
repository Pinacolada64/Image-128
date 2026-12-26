# Fixes in Image 128

Bugs fixed while porting Image BBS 3.0 to the 128. Those marked **(3.0)**
are in Image BBS 3.0 for the C64 too, so a 3.0 system has them unless it was
fixed there as well. Problems of this alpha itself, and the ones still open,
are in Known Issues. A number such as #135 is the pull request a fix came
from (PULL_REQUESTS.md).

## Message bases, mail and NetMail

- **NetWall's weed kept too few entries** **(3.0).** Taking the days to keep
  from today's date went back one month at most, so a weed of more than
  about a month worked out a date that doesn't exist and deleted entries it
  should have kept: of seven entries, a 60-day weed kept two, not five. It
  now goes back as many months as it takes, and February has 29 days in a
  leap year. In both `i.NW` and `i/lo-netwall` (#168).

- **Posts showed no text with NetMail on** **(3.0)** when the E-Mail disk
  had no `nm.origin` file: the drive's "file not found" was taken for the
  post's. NetSub posts also got three stray characters for an origin line.

- **A post's responses were never shown** **(3.0):** their count was in a
  variable `im` didn't set up at boot, so `&,28` dropped it.

- **P, M, Q, RA and SA in the message bases** went back to the prompt and
  did nothing.

- **Mail for a handle of 14 or more characters** went to a file the other
  modules didn't read: some kept 14 characters of the handle and some 13.
  All keep 14 now; `i.rename mail` renames 3.0's files.

- **A missing `++ path` wasn't noticed** **(3.0)** by NetMail's `i.EM` and
  `i.NM_utils`, which then called whatever was at the overlay's address: a
  second read of the drive's status hid the error (#20).

- **The 60th sub-board in a NetSub list** **(3.0)** lost half of its number:
  `++ netlist` saved one byte too few.

- **NetMail calls could fail** **(3.0)** when the files were on a slow
  drive, such as a 1581: the caller got its files ready after connecting,
  about 30 seconds' work, and the other node hung up first. It does that
  before dialing now.

- **The NetSub list** (`i/lo/ns`) showed the wrong nodes: it read their IDs
  from where they are on the C64.

- **Posts written in the visual editor were filed blank,** and so were edits:
  after Ctrl-X the message base asked the loaded overlay who it was, and
  `++ visual` took that for "start a new text" (#202).

- **`IM`'s Run Sigedit** **(3.0)** only said "This function for future use".
  It runs the SIG editor (#200).

## Logging on and off

- **New users got an ID the logon then refused**, such as 19 with two users:
  `i/lo.new` keeps the next free ID in `l` while `sub.display` draws the status
  area, which used `l` for the screen row and left 19, 21 or 22 there, to be
  saved as the next ID. `sub.display` has its own `l` now. On a BBS that has
  had it, run Fix BA Count's `5` once (`IM`, `N`, `B`).

- **Login modules were all skipped** **(3.0)** when the `s.welcome` screen
  was missing: its disk error was taken for that of `e.loginmods`.

- **The More prompt never came up for callers,** even with More on: the
  height of the caller's screen was stored in the wrong place (#151).

- **The minutes a call used** **(3.0)** came out wrong when the call went
  past midnight.

- **The caller's computer type** was blank in the status window after logon:
  `&,9` showed a different variable (#34).

- **A new account got the idle screen's settings:** cursor menus on, More
  off and the BBS's time zone, whatever the caller had. A last name that
  wasn't accepted also asked for the first name again (#164).

- **New users never saw the thank-you screen** **(3.0)** on a BBS where no
  one had used `MX` yet: without its file, `e.macs`, the screen was skipped
  (#164).

- **"Leave Feedback?"** asked "Are You Sure" as well, with No as the default.
  It's one question now, and Return means Yes (#100).

## Extended commands and modules

- **A 7-character password on an extended command** **(3.0)** was refused
  when it was typed correctly, if the command had a credit charge: the
  charge was read as an eighth character (#135).

- **An extended command that runs a line number** divisible by 256 (256,
  512, 768…​) went to line 0 **(3.0)** (#135).

- **`R`, run a module,** stopped with `?undef'd statement` for any `i/lo-`
  module.

- **A number at the main prompt** **(3.0)** that wasn't one of your macros ran
  itself again for ever: 5 and up, or 1 to 4 with no macro set. It says
  "Unknown Command" (#166).

## `VF`: feedback and canned messages

- **A canned message** **(3.0)** got an empty line longer each time it was
  saved (#99).

- **Sending a canned message** **(3.0)** to a deleted account wasn't
  stopped: the check was true for any handle (#99).

- **Credits and View** **(3.0)** split a user record's field at a comma, so
  the fields after it were out of place (#99).

## Dates and times

- **Prime Time at noon** **(3.0):** `12P` was stored as hour 24, which never
  comes, and noon was shown as 12AM. `12A` and `12P` are typed and shown
  right (#2).

- **A boot at noon** showed 12:52 AM: writing hour 12 to the clock chip
  flips its PM bit only when the byte changes (#68).

- **A DS12C887 at noon** (in VICE) read as 12 AM for the hour: `sub.clocks`
  writes register B back, so VICE reads the hour in the chip's own mode
  (#108).

- **The idle screen's Off time** is in the BBS's time zone; after a caller
  in another zone it was shown in theirs (#97).

- **`IM`'s DST Rules:** `C` (check the clock by the rule) after Time Zone
  stopped with `?illegal quantity`: the rules' list is cleared before
  they're loaded, so the time zone list left in `tt$()` isn't read as rules
  (#98).

- **Today in History** **(3.0):** the Ides of March (3/15) never showed, Lea
  and Perrins was filed under August 38th, and Rudi Gernreich's line (8/8)
  was a character too long to read.

- **Alarms** (`IM` H) **(3.0):** a time entered as `-`, for never, was taken
  as 12:00 AM, and Off Time was asked without its own prompt.

## Setting up, files and drives

- **A modem that didn't answer stopped the BBS** **(3.0)**: it tried for ever,
  at startup or after a call, and never got to the idle screen. It gives up
  after five tries now, says `No Answer From Modem`, and tries again every 10
  minutes, so you can still log on at the console.

- **The Copier** (`&,16,0`) wrote one byte too many to a file 254, 508, 762…​
  bytes long; it checks for the end of the file first now (#45).

- **`CP`'s Multi-Scratch**, run from the idle screen, restarted the BBS at the
  11th file picked: it kept the files' sizes in an array that isn't set up
  there, and never used them (#180).

- **`setup.log` was never written:** it was opened to append to a file that
  had just been scratched (#122).

- **`IM`'s modem settings:** flags 1 to 12 asked for the Hayes escape
  character, which is flag 13's question (#14).

- **A 128 without a Lt. Kernal** was taken to have one at boot, because of a
  branch too long for C64List, which gave no error.

- **Setup's Drives part** took a device number out of range as the boot
  device. It keeps the one shown.

- **The Lt. Kernal File Utility's device prompts** **(3.0)** couldn't be
  left: Copy File's From and To and Multi-File Copy's To repeated "Illegal
  Device" until the current device's number was typed. Return alone goes back
  to the menu, and the message says which device to use (#181).

- **The boot screen** counted "15 User"; it says "15 Users".

- **Return at Copier 3.0's Device prompts** **(3.0)** picked device 0, the
  keyboard, so Blocks Free stopped with "not output file error". Return
  takes the default shown, and a device that can't be used asks again (#204).

- **Copier 3.0 with a system drive (1-6) as the target** copied to the system
  drive's number, not to the drive number it's set to (#204).

- **Copier 3.0's menu:** `T` wrote the Tone line over DOS Command's, and `F`
  cut off a device and drive such as `10,12` (#204).

- **A drive that filled up during setup** was tried again for every file left.
  Setup stops at the first "disk full" for that drive, and checks for room
  before it copies (#203).

- **`UX`'s Multi-Download:** Abort in A)dd dropped the files picked before it.
  In a library that counts in Kbytes, the sizes were wrong **(3.0)**; they're
  in blocks (#183).

## The console

- **Function key macros** **(3.0, fixed in 3.1)** could type the wrong text:
  their variables were read from the wrong addresses. The 128's own function
  key text ("graphic" on f1) no longer gets into Image's input either.

- **The Area field** on the status area kept the end of the name or message
  before it when the new one was shorter: after a name with color codes in
  it, such as the User List's, and after "System Idle".

- **C= + Ctrl** leaves Image Terminal's terminal mode again (#141).

- **The boot frame** after "Clock Set." is in its own colour again (#31).

- **`++ visual`:** the cursor keys at the top and bottom of the screen
  printed random characters, and text could be typed past the editor's line
  limit (#102).

- **Keys pressed at the idle screen** were mostly lost: the clock and the
  messages drawn there took them first.

- **The Net Log's "Scan Another?"** **(3.0):** No went back to a menu where
  N started another scan. It goes back to the idle screen.

- **`VL`** couldn't be stopped: Space or `/` ends the list.

- **A name with colors in it** was cut short in the Area field: the colors
  counted as characters (#189).

- **Cursor Down in `++ visual`** could leave the cursor where it was on the
  screen, so what you typed landed on another line than it showed (#202).

- **The boot frame** kept "Insert All System Disks" when setup started (#203).

## Programming

- **`&,20` and `&,21`** **(3.0)** read and write the interface table as
  documented: 3.0's jump table sent `&,20` to the copyright notice (#27).

- **`&,26`** finds an extended command's name; it always answered 0 (#27).

- **`&,9` with a number variable** **(3.0, fixed in 3.1)** showed garbage;
  it shows the number (#68).

- **`&,70`** to a row below the console's window scrolled the sysop's screen
  (#152, #161).

- **A value typed at a prompt** could change later: after `c$=an$`, the next
  input changed `c$` too. `an$` is a string of its own now, so `c$=an$` is
  enough.
