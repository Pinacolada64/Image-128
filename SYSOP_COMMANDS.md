# Sysop Commands

Commands for the sysop and maintenance users of Image BBS 128, as they
work on the 128: what to type, what you'll see, and how to read it. How
they work inside is in `docs/prg-master.adoc`.

## The main prompt's commands

Everything you can type at the main prompt, and who can use it. Most
commands are entries in the Extended Command Set (`e.ecs.main`, on the
Etcetera drive): `IM`, then the ECS editor, changes who may use each one,
what it costs in credits, and whether it needs a password. A few are built
into the BBS (`O`, `Q`, `?`, `R`) and aren't in that file.

### Who can use them

Each entry lists the access groups that may use it. In the set the BBS
comes with:

- **Everyone**: groups 0-9, new users included.
- **Members**: groups 1-9.
- **Sysop**: group 9 only.

Many sysop commands are also **local**: they work only in pseudo-local mode
([`ZZ`](#pseudo-local-mode-zz)), even for the sysop, so a sysop account used from a modem
can't run them by accident. Type `ZZ` first, then the command. A local
command typed without it is an unknown command.

### Sysop commands

| Command | Does | Local |
|---|---|---|
| `IM` | the configuration editor: logon and logoff modules, the lightbar, alarms, Prime Time, the ECS editor and more ([`IM`: Configuration Editor](#im-configuration-editor)) | yes |
| `ED` | the user account editor (`i.ED`) | yes |
| `FM` | forced mail (`i.FM`): a message a user reads at their next logon (the login module `i/lo-fmail`), and what happens after: log them off, suspend the account, a new handle or access group; or erases it | yes |
| `UU` | a cursor-driven view of the user accounts (`i.UU`) | yes |
| `RS` | reserves an account for a new user (`i.RS`) | yes |
| `CP` | the file copier ([Cleaning up a disk: `CP`](#cleaning-up-a-disk-cp)) | yes |
| `PK` | installs, lists, removes and makes add-ons: games, utilities, login modules ([Packages: `PK`](#pk-packages)) | yes |
| `UP` | puts newer versions of Image's own files on their drives, and keeps the old ones ([Updating Image's files: `UP`](#up-updating-images-files)) | yes |
| `DE` | the Direct Download editor, for `DX` ([Leaving a file for one caller: `DE`](#leaving-a-file-for-one-caller-de)) | yes |
| `MU` | moves messages between message bases (`i.MU`) | yes |
| `RF` | reads a file of any type: SEQ, PRG, USR or REL (`i.RF`) | yes |
| `SF` | the sysop information file, `e.sysop` ([`SF`: Sysop File Maintenance](#sf-sysop-file-maintenance)) | yes |
| `VF` | feedback, new user applications and the system logs ([`VF`: View Feedback](#vf-view-feedback)) | yes |
| `VL` | the BASIC variables and their values ([`VL`: Variable List](#vl-variable-list)) | yes |
| `MM` | the memory left in each bank, after a garbage collection (`i.MM`) | yes |
| `WF` | writes a SEQ file with the text editor | yes |
| `MT` | a mini terminal program, straight to the modem | yes |
| `CP3` | Copier 3.0, the older file copier (`i.CP 128`): blocks free, copy, directory and more | yes |
| `VER` | the BBS's version, and when each overlay was built (`i.ver`) | yes |
| `SE` | SigEdit: the SIGs, the groups the message bases are in (`i.sigedit`) | no |
| `MENU` | the menu editor, for the `e.menu` files (`i.menuedit`) | no |
| `RELRD` | reads a relative (REL) file one record at a time (`i.relread`) | no |
| `STK` | lists what's on BASIC's stack, and offers to clear it (`sub.stack`): for module writers | no |
| `ZZ` | turns pseudo-local mode on and off ([Pseudo-local mode: `ZZ`](#pseudo-local-mode-zz)) | no |

### Local commands

These work only in pseudo-local mode. The ones marked *dv,dr* take a
drive after the command: a system drive 1-6 (`BF6`), or a device, a
comma and a drive (`DC10,3`). With nothing after it, the command asks.

| Command | Does |
|---|---|
| `??` | the help menu of local commands (`s.menu 4`) |
| `BF` *dv,dr* | blocks free on that drive |
| `DC` *dv,dr* | sends a DOS command to the drive and shows its answer |
| `DR` *dv,dr* | the drive's directory; it asks for a pattern (Return for all) |
| `RD` *dv,dr* | reads a SEQ file to the screen |
| `RP` *dv,dr* | reads a PRG file (`++ read`) |
| `GC` | forces a garbage collection, which tidies BASIC's string memory |
| `CA` | adds credits to the account you're logged on as |
| `SH` | logs you on as another user without hanging up |
| `R` | runs a module ([`R`: Running a module](#r-running-a-module)) |

The sysop and local commands that don't have a section of their own are
grouped here: [users' accounts](#users-accounts-ed-uu-rs-sh-and-ca),
[forced mail](#fm-forced-mail), [message bases and
menus](#message-bases-and-menus-mu-se-and-menu), [drives and
files](#drives-and-files-dr-bf-dc-rd-rp-rf-relrd-wf-and-cp3), [memory and
the system](#memory-and-the-system-mm-gc-stk-and-ver) and
[Mini-Term](#mt-mini-term).

### Everyone's commands

| Command | Does | Who |
|---|---|---|
| `BB` | the BBS list | members |
| `EM` | electronic mail | everyone |
| `GF` | the General Files directories | everyone |
| `NF` | news and information files | everyone |
| `NW` | the Net Wallwriter | members |
| `SB` | the message bases | everyone |
| `UD` | the upload/download directories | everyone |
| `UL` | the user list | everyone |
| `UX` | the user exchange: direct disk access ([Downloading several files from an exchange: `UX`](#downloading-several-files-from-an-exchange-ux)) | everyone |
| `VB` | the voting booth | everyone |
| `CM` | the Credit Mall | everyone |
| `DX` | Direct Download: files the sysop left for this caller | members |
| `JA` | the Jerk Award | members |
| `UB` | user biographies | everyone |
| `AT` | the translation: ASCII, Commodore graphics, ANSI | everyone |
| `BA` | the BBS activity register; the sysop sets its totals in [Edit B.A.R.](#f-edit-bar) | everyone |
| `C` | asks for a chat with the sysop | everyone |
| `CF` | reads the system configuration | everyone |
| `EP` | edits the caller's parameters or information | everyone |
| `F` | feedback to the sysop | everyone |
| `LD` | changes the message scan date | everyone |
| `LG` | the call log ([`LG`: Daily Logs](#lg-daily-logs)) | groups 3-9 |
| `LN` | lists the NetNodes and maps | everyone |
| `LTK` | Lt. Kernal Chat ([`LTK`: Lt. Kernal Chat](#ltk-lt-kernal-chat)) | everyone |
| `MN` | the cursor menu, on or off | everyone |
| `MP` | the More prompt: off, on, or for messages only | everyone |
| `MX` | makes and edits the caller's macros (`1` to `4` run them) | everyone |
| `NU` | reads the new user information | everyone |
| `PM` | prompt mode, on or off | everyone |
| `PR` | picks the transfer protocol | everyone |
| `PS` | personal signatures, up to 10 | members |
| `PW` | changes the caller's password | members |
| `QM` | quick mail to any user | members |
| `ST` | the caller's status | everyone |
| `SY` | reads a saying; the sysop writes them in [Edit Sayings](#g-edit-sayings) | everyone |
| `T` | the time and date | everyone |
| `TM` | SuperCPU turbo, on or off | everyone |
| `TT` | the top ten users | members |
| `TZ` | picks the caller's time zone | everyone |
| `XP` | expert mode, on or off | everyone |

Each of these has a section below: [messages and mail](#messages-and-mail-sb-em-qm-f-nw-and-ps),
[the file areas](#callers-file-areas-ud-gf-and-pr), [callers, the BBS and
the network](#callers-the-bbs-and-the-network) and [callers' own
settings](#callers-own-settings).

### Built into the BBS

| Command | Does |
|---|---|
| `?` | the help menu (`s.menu 1`) |
| `O` | logs off: asks "Logoff?", then whether to update the scan date |
| `O!` | logs off without asking "Logoff?" |
| `O%`, `O%!` | logs off without updating the scan date, so new messages stay new |
| `Q` | at the main prompt, logs off as `O` does; elsewhere, back to the main prompt |
| `1` to `4` | runs one of the caller's macros (`MX`) |
| `^?`, `^` and a number | the command history ([Stacked commands and the command history](#stacked-commands-and-the-command-history)) |

The main help menu also lists `JN` (Join Network Application), which
isn't in the command set yet, so typing it gives "Unknown Command".

## Pseudo-local mode: `ZZ`

Pseudo-local mode gives you the local commands (above) from wherever
you're logged on: at the console, or from a modem with a sysop account.
Type `ZZ` at the main prompt to turn it on, and `ZZ` again to turn it
off. While it's on, the main prompt shows the BASIC stack's free space
under the time left.

Who can turn it on:

- the sysop at the console, logged on with the `Loc` checkmark;
- an account whose access group has the Local Maintenance flag (`IM`,
  access groups). Give it only to users you trust: the local commands
  can read, copy and scratch any file.

Each time it's turned on, the BBS adds a line to `e.zz log` on the
Etcetera drive: who, and when. `VF` can read it.

## `R`: Running a module

`R` (in pseudo-local mode) runs a module by name, as the BBS would. Use
it to try a module you're writing, or one that has no command of its
own.

1. **Which Class (3-6):** the kind of module. Unless you're in expert mode,
   the line above the prompt reminds you:

   | Class | Name starts | What it is |
   |---|---|---|
   | 3 | `i.` | a BBS command, as the main prompt runs them |
   | 4 | `i/` | a command's sub-module |
   | 5 | `sub.` | a shared routine many modules call |
   | 6 | `i/lo-` | a login module, as the logon runs them |

2. **Run:** the rest of the name, after the part the class gives (`VL` for
   `i.VL`). Return goes back to the main prompt.

3. **Device, Drive:** where the module is: a system drive 1-6, or a device,
   a comma and a drive (`10,3`). Classes 5 and 6 always load from the
   Module drive: class 5 doesn't ask, and class 6 asks but uses the Module
   drive whatever you answer.

4. **Enter Value for mm** (`lm`, `im`): which part of the module to run.
   The *Programmer's Reference* lists the values each module takes.

If the module isn't there, you see `SYSTEM ERROR #29 (load error)`: the
BBS writes it to the error log (`e.errlog`, which `VF` reads) and comes
back to the main prompt.

Leave the left checkmark of `Prg` on the lightbar off. It's for Image
1.3's emulator, which Image 128 doesn't come with: with it on, `R` asks
for a `+.` file it can't run.

## Stacked commands and the command history

At most prompts you can type several commands at once, with `^`
between them. Each runs in turn, and each prompt on the way shows the next
one as if you'd typed it:

   SB9^RN^<^R3^UD^SA

| Command | Does |
|---|---|
| `SB9` | goes to message base 9 |
| `RN` | reads its new messages |
| `<` | goes back to message base 8 |
| `R3` | reads message 3 |
| `UD` | goes to the U/D directories |
| `SA` | scans them all for new files |

To stop them, hold down the space bar: the BBS says "Commands Stopped." and
drops the rest.

The BBS keeps the last ten commands you typed this call:

- `^?` lists them, numbered 0-9, and drops any stacked commands still
  waiting.
- `^` and a number (`^3`) runs that one again.

Stacked commands go into the history one at a time, as each runs; one
run from the history isn't added again. Each entry in the error log
(`e.errlog`) has the history too, which helps you see what a caller was
doing when something went wrong.

## Users' accounts: `ED`, `UU`, `RS`, `SH` and `CA`

All five are sysop commands that work only in pseudo-local mode ([`ZZ`](#pseudo-local-mode-zz)).
The accounts are in `u.config` on the User drive (drive 6).

### `ED`: the account editor

Every field of a user's account (their record in `u.config`), and
deleting, reserving and bringing back accounts (`i.ED`).

#### Running it

- Type `ED` at the main prompt, then a handle or an ID at
  `User Edit:`. It shows how many accounts there are and the next open one
  (the lowest deleted account, or a new one at the end).
- `ED5` goes straight to account 5. This needs "Ignore Extra" on for
  `ED` in the Extended Command Set (`IM` `B`): it's on in a new system's
  `e.ecs.main`; turn it on yourself in an older one.

#### Changing an account

The fields are on two pages: `N` shows the other one. Type a field's number
(from either page) to change it; Return when you're done, then `Y` at
`Save changes?`. Nothing is written before that, except when you delete an
account.

| Field | Changing it |
|---|---|
| 1 Handle | type a new one: their mail files and the user index follow. `^` and `RES`: below |
| 2 Password | shown and changed by ID 1 only |
| 6 Last Date, 22 Last Call | a date as MM/DD/YY, or a number of days to add or subtract; then a time as `920A` or `1123P`. Return keeps either. Last Call then asks whether the carrier was dropped. Times are the BBS's, not shifted to your own time zone |
| 7 Access Group | chosen from a list; the account gets the new group's access flags |
| 10 Computer, 12 Protocol | chosen from a list (the protocols in `s.m.protos`) |
| 11 Screen Size | columns, then lines |
| 13 User Flags | a list: linefeeds, the More prompt, cursor menus, the text editor and the time zone. Choosing one changes it to its next setting, or lists the time zones |
| 14 Expert Mode | on and off |
| 23 Access Flags | a list of the 19 flags: choosing a Yes or No changes it, the others ask for a number |

In a list, `Q` leaves it. If a change would make the record longer than the
254 characters `u.config` holds, it's refused, with how many too many.

#### Deleting, reserving, bringing back

- `^` as the handle deletes the account, at once, after
  `Are You Sure?`: its mail is scratched too.
- `RES` reserves it under a password (`PASS` if you just press Return): a
  new user who logs on as `RES` gets it with that password.
- A new handle for a deleted account brings it back with a new account's
  settings and the password `PASS`. Set its access group before you save.

The sysop's account (ID 1) and your own can't be deleted or reserved.

### `UU`: the account editor on cursor menus

`UU` shows the same account on five menu pages: User Information, User
Statistics, Terminal Parameters, User Flags and User Maint Flags. Move to
a field with the cursor keys and press Return to change it; a changed
field gets a `*`. Pick another page from the menu, or Quit, and the BBS
asks whether to save.

At its first prompt, type a handle, an ID, or `L` for a list of the users
(it asks where to start). `UU` with an ID (`UU12`) goes straight there.

`UU` can't delete or reserve an account: for that it sends you to `ED`.

### `RS`: reserving an account

`RS` keeps an account for a new user you're expecting, so they get the
number and access you choose:

1. **Start From What Account Number?** `RS` looks from there for an account
   that was deleted, to use again; `E` puts the new one at the end of the
   user file.
1. **Account *n* Is Open. Use?** `Y` takes it, `N` looks further on.
1. **Password?**, **Access?** and **Credits?** for the new account.

The handle is `RES` until the new user logs on with that number and
password, and fills in the rest.

### `SH`: switching to another account

Type `SH` when you're logged on as yourself and want to be somebody else,
such as your test account, without hanging up. It's for the sysop's access
group, in pseudo-local mode (`ZZ`).

It asks "Log Off, And Log On As Another User?". Say yes, answer the
question about your scan date, and your call is logged off as usual: your
account is saved, and the call is in the log. Then you're back at the start
of a logon, at the console or over the modem, wherever you were. Your own
password doesn't get you into another account: it asks for that one's.

If you logged on with Instant Login (`I` at the console), it's quicker. Give a
handle or an ID, and the rest of the call goes on as that account, with no
logoff and no password. Return by itself changes nothing. A deleted account
can't be picked. If the account is on at another Lt. Kernal station, it tells
you which.

### `CA`: adding credits

`CA` asks "Credits?" and adds that number to the account that's logged
on (a minus number takes them away), then shows the new total. In Instant
Mode, that's the caller's account.

## `FM`: Forced Mail

Forced mail is a message a user can't skip: they read it as soon as they
log on, before the main prompt. You can also decide what happens once
they've read it. It's a sysop command that works only in pseudo-local mode
([`ZZ`](#pseudo-local-mode-zz)).

### Sending it

1. Type `FM`, then `S` for Send.
1. Give the user's handle or ID, and say yes to "Is That Correct?".
1. Answer the questions about what happens after they read it:
   - **Auto-Delete Message after Read?** (otherwise they'll see it at every logon);
   - **Auto Logoff After Read?**;
   - **Delete User After Read?**;
   - **Suspend User's Account?**, and until when (*YYMMDD*);
   - **Change User's Handle After Read?**, and the new handle;
   - **Change Access Group After Read?**, and the new group.
1. Write the message in the editor, and save it.

Each user can have one forced mail waiting. It's kept on the E-Mail drive
(drive 2) as `f.` and the user's handle, and the login module
`i/lo-fmail` shows it.

### Taking it back

Type `FM`, then `E` for Erase, and give the user's handle or ID. The
BBS says "Mail Erased!".

## Message bases and menus: `MU`, `SE` and `MENU`

`MU` works only in pseudo-local mode ([`ZZ`](#pseudo-local-mode-zz)); `SE` and
`MENU` work anywhere, as long as you're the sysop.

### `MU`: moving messages

`MU` moves posts from one message base to another. It works like picking
things up and putting them down:

1. At **Which Sub**, pick the message base to take posts from (`L` lists them).
1. At **Which Message**, pick a post and say yes to "Grab". It leaves that base
   at once, and `MU` holds it. Grab as many as you like; `L` lists the posts.
1. Type `D` to drop, then pick the base the posts go to. At **Drop Which**,
   pick a grabbed post: it's added at the end of that base.

Return goes back a step. `MU` won't quit while it still holds posts, as
they'd be lost: drop them somewhere first. Press `?` at any prompt for help.

### `SE`: SigEdit

The message bases and the upload/download areas are grouped into SIGs
(special interest groups). `SE` lists the SIGs: pick one to edit, or
`A` to add one. For each SIG you can change:

1. its **Name**;
1. **Accs**, the access groups that can see it;
1. **Oper**, the user who runs it;
1. **Subs**, **U/Ds** and **U/Xs**: the message bases, the upload/download areas
   and the exchanges ([`UX`](#downloading-several-files-from-an-exchange-ux)) in it. For each of those, Add, Delete or Insert
   one by its number.

When you leave, it asks "Save changes?".

### `MENU`: the menu editor

`MENU` edits the BBS's menus, the `e.menu` files on the Etcetera drive
(drive 3). Give the menu's number. Then `L` lists its items, and `E`
and a number edits one:

1. **Access**, the access groups that see the item;
1. **Flags**;
1. **Text**, the words on the menu.

`Q` quits, and asks "Save?" if you changed anything.

**Making a menu file:** `MENU` edits an `e.menu` file that's already
there. To make one, write the menu's lines in an `s.menu` file (System
drive), and turn it into an `e.menu` file in `IM`: **N** Base Editors,
**G** Editor Utils, **C** Convert Menu
([Convert Menu](#c-convert-menu)).

## Drives and files: `DR`, `BF`, `DC`, `RD`, `RP`, `RF`, `RELRD`, `WF` and `CP3`

### Naming a drive

`DR`, `BF`, `DC`, `RD` and `RP` take the drive right after the
command:

- a number from 1 to 6 is one of the BBS's own drives: 1 System, 2
  E-Mail, 3 Etcetera, 4 Directory, 5 Module, 6 User. `DR5` lists the
  Module Disk, wherever it is;
- a device, a comma and a drive or partition: `DR8,0`, `DR10,3`. On a
  Lt. Kernal the drive is the LU: `DR8,5`.

If the drive isn't there, the BBS says so ([system message 6](#e-edit-text-msg-the-system-messages)) and goes back to the main prompt.
These five work only in pseudo-local mode ([`ZZ`](#pseudo-local-mode-zz)).

### `DR`, `BF`, `DC`, `RD` and `RP`

- **`DR`, the directory.** It asks for a pattern: Return lists every file,
  `i.*` only the modules.
- **`BF`, blocks free.** It shows the device, the drive and the free blocks.
- **`DC`, a disk command.** Type a DOS command (`s:old file`,
  `r:new=old`, `cp3`) and the BBS shows the drive's answer. Return by
  itself, or `@`, just reads the drive's status. Scratching (`s`) and
  formatting (`n`) ask "Are you sure?" first.
- **`RD`, read a SEQ file.** Give its name: it's shown on the screen.
- **`RP`, read a PRG file.** Give its name: a BASIC program is listed, as
  with `LIST`.

### `RF`: the file readers

`RF` reads any kind of file. Pick a reader from its menu:

- **Directory**, a drive's directory;
- **Program**, a BASIC program listed, with the control codes spelled out if
  you like, at the screen width you pick;
- **Relative**, a REL file, record by record: give a record number, or `A`
  for all of them, and you can edit the fields of a record;
- **Sequential**, a SEQ file;
- **Quit**.

Each asks for a filename (`$` gets a directory) and the drive. `RF`
needs pseudo-local mode ([`ZZ`](#pseudo-local-mode-zz)).

### `RELRD`: reading a REL file

`RELRD` is a quicker way to look into a relative file, such as
`u.config`. Give the filename, the device and the drive, then a record
number: it shows that record. It works without pseudo-local mode.

### `WF`: writing a file

`WF` opens the message editor with nothing in it, so you can write a SEQ
file: a screen, a help file, a note. In pseudo-local mode the editor has
some extra dot commands for files:

| Type | Does |
|---|---|
| `.g` | Get: loads a file into the editor |
| `.p` | Put: writes the editor's text to a file. If the file is there, it asks: Append, New Name, Replace or Quit |
| `.&` | reads a file to the screen |
| `.$` | a drive's directory |
| `.@` | a disk command |

Each asks for a filename. Save your text with `.p`: `.s` doesn't write
a file.

### `CP3`: Copier 3.0

`CP3` is the older file copier, kept for sysops who know it. Its menu:

| Key | Does |
|---|---|
| `B` | blocks free |
| `C` | copies files from one drive to another |
| `D` | a directory |
| `F` | counts the files on a drive |
| `H` | a hard drive or 1581 partition directory |
| `R` | reads a file |
| `S` | scratches files, several at once |
| `T` | turns the tone on or off |
| `@` | a DOS command |
| `Q` | quits |

For most jobs, [`CP`](#cleaning-up-a-disk-cp) is easier. `CP3` needs
pseudo-local mode ([`ZZ`](#pseudo-local-mode-zz)).

## Memory and the system: `MM`, `GC`, `STK` and `VER`

### `MM` and `GC`: memory

BASIC keeps the BBS's text in memory, and as it changes, old copies pile
up until BASIC clears them out: a *garbage collection*. That takes a
moment, so it's best done while no one's waiting.

- **`GC`** does a garbage collection now.
- **`MM`** does one, then shows how much memory is left in each bank:
  Bank 0 holds the program, Bank 1 the variables and text. Press a key to
  go on.

Both work only in pseudo-local mode ([`ZZ`](#pseudo-local-mode-zz)). In the message editor,
pseudo-local mode also shows the free memory along with the lines left.

### `STK`: the stack

`STK` is for module writers. It looks at BASIC's stack for `gosub` calls
and loops that were never finished. If there are none, it says "No Garbage on
the Stack". If there are, it says how many and how many bytes, and offers
to clear them by forcing an error: the BBS logs the error in `e.errlog`
and goes back to the main prompt. It works without pseudo-local mode.

### `VER`: the version

`VER` shows the BBS's version and when each of its overlays (the `++`
files) was built. An overlay that's missing shows as "Not on the disk".
It needs pseudo-local mode ([`ZZ`](#pseudo-local-mode-zz)).

## `MT`: Mini-Term

`MT` turns the BBS into a small terminal program, straight to the modem,
so you can talk to the modem or call another BBS. It works only at the
console: you need pseudo-local mode ([`ZZ`](#pseudo-local-mode-zz)), and the `Loc`
checkmark on the lightbar has to be on. Without it, `MT` shows a
message ([system message 3](#e-edit-text-msg-the-system-messages)) and goes back to the main prompt, so it can't be used from a
remote call.

When it starts, it sets the modem up (`ATE1V1M1`: echo on, word answers,
speaker on) and shows the speed and mode. Then:

| Key | Does |
|---|---|
| `T` | Term: whatever you type goes to the modem, and what comes back is on the screen. Hold C= and press Ctrl to go back to the menu. |
| `B` | Baud: picks the speed, 300 to 38400 bits per second |
| `M` | Mode: switches between C/G (Commodore graphics) and ASCII |
| `Q` | Quit: back to the main prompt |

To call another BBS, press `T` and dial (`ATDT` and the number). Hang up
before you quit, or the BBS will still be connected when it next waits
for a call.

## `VL`: Variable List

Shows the BBS's BASIC variables and their values as they are right now.
Use it to see what a module left behind, check a setting the BBS is
using, or look at the state after something went wrong.

### Running it

Type `VL` at the main prompt. It's a main prompt maintenance command,
set up in the Extended Command Set (`e.ecs.main`) to run the module
`i.VL`; who may use it is set in that entry (`IM`, then the ECS editor).

### What you see

The values here are only an example:

```
 Image 128 Variable List 1.0

Press any key to abort.
 Simple Variables:
A$ ="VL"
AC%= 10
BD = 2400
CM$="i.VL"
...

View Arrays? [No]
```

One line per variable: its name, then `=` and its value.

| Name ends in | Type | Value shown as |
|---|---|---|
| (nothing) | number | the number: ` 2400`, `-1.5`, ` 0` |
| `%` | whole number (integer) | ` 10`, `-2` |
| `$` | string | the text between quotes: `"VL"`, `""` |

In a string:

- control characters (colors, cursor moves, Return) show in reverse:
  codes 0-31 as the letter Ctrl types them with (Return, 13, is a
  reversed `M`), codes 128-159 as the shifted character 64 above them;
- a `£` shows as `£`;
- `(static string in program text)` instead of the text means the
  variable was set from text written in the program itself (`d1$="..."`)
  and still points there; it hasn't been changed since.

A name followed by ` ?` is a function made with `def fn`, which has no
value to show.

### Arrays

Answer `Y` to "View Arrays?" to list the arrays after the simple
variables. Each array shows its name and size as it was DIMmed, then only
the entries that hold something (not 0, not `""`), with their numbers:

```
 Arrays:
TT$(254)
 (0)="Welcome"
 (12)="a line of the message being written"
DV%(36)
 (1)= 8
 (2)= 8
ST(38)
```

An array with every entry 0 or empty shows just its name and size
(`ST(38)` above). An array with two or more dimensions shows each entry's
numbers separated by commas: `(1,2)`.

### Keys

- Any key stops the list, even partway through a long string (it ends
  with `Aborted!`).
- "Hit Any Key" at the end goes back to the main prompt.

### What to keep in mind

- `VL` uses some variables of its own while it works (`a`, `b`, `t`,
  `x`, `y`, and for arrays `e`, `i`, `j`, `k`, `n`, `p`, `q`, `s`, `w`),
  so those show `VL`'s working values, not what they held before.
- `VL` changes none of the BBS's settings: it only reads the variables.
- Numbers are shown the way BASIC's `str$()` writes them: positive ones
  with a leading space, very large or small ones as `1.5E+12`.

## `VF`: View Feedback

Reads the messages the BBS keeps for the sysop: feedback, new user
applications, the error log and Telecheck. In local maintenance mode it
also edits canned replies, archives new user applications, scratches the
message files and shows the WatchDog logs.

### Running it

Type `VF` at the main prompt (module `i.VF`), or press `F` at the idle
screen. From the idle screen, VF logs the sysop in locally, adds
`(M)ail Check` to its menu, and goes back to the idle screen when you
quit. From the main prompt, quitting goes back to the main prompt.

### Reading the files

VF says what it's reading as it goes, a line for each file:

```
* Reading Feedback (e.fback): 3
* Reading New Users (e.new): 0
* Reading Error Log (e.errlog): 15
* Reading Telecheck (e.telecheck): None
* Reading Access Groups (e.access): 10
* Reading Canned Messages (s.can msg): 4
```

A file VF reads shows a count that goes up as it reads: Error Log,
Telecheck, Access Groups, Canned Messages. `None` means the file isn't
there. Feedback and New Users are counted in the daily statistics, not
read from their files, so their counts appear at once.

### The menu

```
 (F)eedback   (3)   (N)ew Users (0)
 (E)rror Log (15)   (T)elecheck (4)
 (C)an Msg's  (4)   (A)rch. New Users
 (S)cratch Files    (W)atchDog Files
 (M)ail Check
```

| Key | Does | Who |
|---|---|---|
| `F` `N` `E` `T` | read that file's messages (Telecheck: the sysop only) | everyone who can run VF |
| `C` | canned replies: `(A)dd (E)dit (K)ill (L)ist (S)end`, up to 60 (`s.can msg`, `s.can msg1`...) | local maintenance |
| `A` | archive the new user applications: `e.new` is added to `e.nark` | local maintenance |
| `S` | scratch a file's messages, or `(X)` all of them: `(S)elective` (delete or keep each one) or `(A)uto` (all) | local maintenance |
| `W` | the WatchDog logs (below) | local maintenance, user #1 |
| `M` | mail check (`i.EM`; `Q` there comes back to VF) | from the idle screen |
| Return | quit | |

### Reading a message

`Start At (N=New)?` takes a message number, or `N` for the ones since
your last call. Each message shows its sender's handle, date, access,
e-mail, name, computer and subject, then the text, and then:

| Key | Does |
|---|---|
| a number | go to that message |
| Return, `N` | the next message |
| `O` | show this one over |
| `F` | forward it as e-mail to a user |
| `R` | reply: a subject, the editor, and it's sent as e-mail to the sender |
| `Q` | back to the menu |

In local maintenance mode, more, all about the sender's account:

| Key | Does |
|---|---|
| `A` | set their access group; on a new user's application, VF then offers the welcome message (`s.nu welcome` and the group, or `s.nu welcome`) |
| `C` | send them a canned reply |
| `CR` | set their credits |
| `D` | delete their account (and their `f.` and `m.` files) |
| `V` | their account at a glance: handle, name, e-mail, access, calls, credits, posts, uploads, downloads |
| `P` | print the message, with or without its header |

### Where feedback goes: the QuickList

When a caller leaves feedback (`sub.feedback`), the QuickList decides
who it's for and where it's kept. The QuickList is up to 15 accounts in
`e.sysoplist`, edited in `IM`, then `D` (Module Editors), then `D`
(Quicklist). Each entry has a handle, a description and eight Yes/No
flags:

| # | Flag | Does |
|---|---|---|
| 1 | In Feedback List | the account is offered at "Feedback To Whom", by its handle and description; `A` sends to all of them |
| 2 | Feedback To `e.fback` | feedback for this account is filed in `e.fback` (VF's Feedback); without it, it's sent to the account as e-mail |
| 3 | Feedback Shadow | not used: no module reads it |
| 4 | Remote Instant Logon | Instant Login offers the account to a caller |
| 5 | Console Instant Logon | Instant Login offers the account at the console |
| 6-8 | Flag #6-8 | not used |

So feedback ends up in VF's Feedback list when it's sent to an account
with flag 2, or to `A` (all), or when nobody has flag 1, or when there's
no `e.sysoplist`. With one account in the list, feedback goes to it
without asking.

### WatchDog files

Logs the BBS writes as it runs. Each one is shown, and then VF asks
whether to delete it.

| # | Log | File | What's in it |
|---|---|---|---|
| 1 | Network Error Log | `nm.errors` (NetMail drive) | NetMail's errors |
| 2 | E-Mail Sent Log | `e.em log` | e-mail sent |
| 3 | Netsub Tracking Log | `nm.P.count` (NetMail drive) | NetSub message tracking |
| 4 | Local Maint File | `e.zz log` | each time someone turned local maintenance mode on, with their handle and the date and time (`sub.local`) |

`e.zz log` shows who has used local maintenance and when. Delete it
when you've read it, or it keeps growing.

## `LG`: Daily Logs

Shows the BBS's daily logs: who called, what they did, and the day's
totals. The days are counted back from today, so you don't need to know
which weekday's file is which.

### Running it

Type `LG` at the main prompt. It's Extended Command Set entry #48: a
`GOSUB` to `im` line 511, which loads `sub.comm1` with `im=2`. As set
up, the entry has access 1016 (access groups 3-9: each group is a bit,
`2^ac%`), no password and no credits; change them with `IM`, then the
ECS editor. `LG` also needs flag 11 (BAR/Log View Access); without it,
it goes back to the prompt without saying anything.

### Picking a day

`LG` lists the last seven days, numbered back from today:

```
 [1] Tuesday
 [2] Monday
 [3] Sunday
 [4] Saturday
 [5] Friday
 [6] Thursday
 [7] Wednesday

 [T]his Week
 [L]ast Week
 [Q]uit

Which Log?
```

`1` is always today's log, `2` yesterday's, and so on back to `7`.
Return is the same as `1`. Any other key shows `Aborted.`

"Today" is the day of the log being written now, the date in `lt$`.
Auto-maintenance starts a new log each night, so after midnight and
until auto-maintenance runs, `1` is still the day before.

### Reading back, day by day

After a log, `LG` shows `End Of Tuesday's Log` and asks `More?`. Answer
`Y` or press Return and it shows the day before. Keep answering yes and
it goes back one day at a time, to `7`, the oldest; after that there's no
`More?`. Answer `N` and it asks `Another Log?`, which goes back to the
list.

If a day has no log, it shows `No Log For Friday`, then `Another Log?`.
Stopping the listing (`rc`) shows `Aborted.`, then `Another Log?`; with
`/` (`sh` 47) `LG` leaves straight away.

### This week and last week

`T` shows `e.logweek` and `L` shows `e.logweek.prev`. Each night
auto-maintenance (`i/lo.automaint`) adds the day's log to `e.logweek`.
Early Monday it first renames `e.logweek` to `e.logweek.prev` and starts
a new one, then adds Sunday's log to it. So a week in these files starts
with Sunday's log, and `L` is the week before this one.

### The files

The logs are on the Etcetera drive. There's one for each day of the week,
`e.log1` (Sunday) to `e.log7` (Saturday), named after the first digit
of the date (`d1$`). Auto-maintenance:

1. adds the day's totals (posts, responses, uploads, downloads, new
   users, calls, and how much of the day the system was used and idle)
   to the end of the day's log;
2. adds that log to `e.logweek`;
3. starts the new day's log over the one from a week ago, with a
   `START--` line and the date.

If your stations share a multiplexed Lt. Kernal, one of them does
auto-maintenance for all of them. A station that gets there meanwhile
says "Station #1 has already started Auto-Maintenance." (with the other
station's number), shows a reverse `L` on its status line, waits, and
carries on. A caller on another station can wait a minute or two then as
well, when the BBS goes to add something about them to the day's log.

So each `e.log` file holds one day, and `7` is as far back as the daily
logs go; `T` and `L` go further.

`LG` works out the file from the day it shows and the number you pick:
with today's digit `d` and choice `c`, it reads `e.log` digit `d+1-c`, or
`d+8-c` when `c` is more than `d`. On a Tuesday (`d` 3), `4` is
`e.log7`, the Saturday before.

`im` line 34 writes each call's lines to `e.log` plus the day digit only
while lightbar flag 46 is on (the `Xpr` left checkmark, by the
default labels; it also offers XPress login at logon). With it off,
they go to `e.log`, with no digit, which `LG` doesn't read.

## Other sysops: `i/lo-sysop info` and `SF`

Image keeps a file of what callers who run an Image BBS of their own say about
it: their name and address, the board's name, its Image serial number,
telnet address, network and node ID. It's `e.sysop` on the Etcetera
drive, a record for each user (the format is in docs/prg-master.adoc).

### The login module `i/lo-sysop info`

Add it to the login modules (`IM`, `D` Module Editors, `A` Login Mods)
as `sysop info`. As a caller logs in, it looks at their record:

| Record | What happens |
|---|---|
| empty (`^`) | asks them to fill it in: fields 1-3 come from their user record, then address to node ID; they check it and say if it's correct |
| `n` | nothing: they don't run an Image BBS |
| filled in | once a month, for callers above access group 3: shows it, asks "Is This Correct?", and lets them change any field |

Each time, it writes the record back with today's date. When the caller
has changed something, it also sends "Changed Sysop Data", with the new
information, to Feedback.

### `SF`: Sysop File Maintenance

`SF` at the main prompt (an Extended Command Set command) runs `i.SF`:

| Option | Does |
|---|---|
| 1. Create Sysop File | makes a new `e.sysop`, every record empty (`^`): it erases what's there |
| 2. Edit Sysop Record | by handle or ID: shows the fields, and changes one at a time |
| 3. Delete Sysop | by ID: the record becomes `n` |
| 4. Change File to `n` | the same, without asking |
| 5. Add Sysop | by handle or ID: asks for every field |
| 6. Quit | |

The new user application (`i/lo.new`) asks "Are You An IMAGE BBS
Owner?", and writes the new caller's record (or `n`); it creates
`e.sysop` if it isn't there.

## `PK`: Packages

Installs, lists and removes add-ons: games, utilities, login modules. An add-on
comes as one package file, `name.pkg`, made on a PC with `tools/mkpkg.py` (its
format: docs/packages.md). `PK` copies the files where they belong, and sets up
what the add-on needs: its command in the Extended Command Set, its place in the
login and logoff modules, its AutoMaint module. Only the sysop (ID 1) can run it.

### Installing: `I`

1. Say where the package is: one of Image's drives (1-6), or a device (8-30)
   and its drive, partition or LU. Pick it from the list.
2. `PK` shows what the package is, its files and the drive each goes to, what it
   needs, and what it will add. `Check it?` then reads every file in it against
   its checksum, writing nothing. A damaged package stops here.
3. Every question comes next, before anything is written. If a file of the same
   name is there already: `R` renames the old one (to the name the package
   gives, or one you type), `D` deletes it, `S` skips the new one, `A` aborts.
   Then it asks about each thing the add-on would add to the BBS: "Add the command
   PKDEMO (sysop only)?", a login or logoff module, an AutoMaint module. Say No to
   any you don't want; `IM` can add it later. `PK` also checks that the drives
   have room.
4. `Install?` copies the files, checking each copy. If the add-on's command is
   used already, `PK` asks for another.
5. Anything `PK` can't do yet (a General Files library entry) is shown as "To
   do by hand", then the add-on's own notes.

### Making a package: `C`

For an add-on whose files are on this BBS already. (On a PC, `tools/mkpkg.py`
makes the same packages.)

1. `PK` asks the add-on's short name (lowercase letters, numbers, `.` and `-`:
   `wordle` makes `wordle.pkg`), title, release number, version, author, and a
   line about it.
2. Then the first file. A pattern, such as `s.demo*`, offers every file that
   fits. The drive suggested goes by the name's prefix. Only PRG, SEQ and USR
   files can be packed: a game makes its own relative files.
3. The menu adds the rest, in any order:

| Key | Adds |
|---|---|
| `F` | another file, or several |
| `M` | a file the add-on makes itself, so removing it can clean up. Say Yes to "keep" for scores |
| `A` | what it adds to the BBS: a command, a login or logoff module, an AutoMaint module, a General Files entry. Pack its module first |
| `D`, `N` | a line about it, shown before installing; a note, shown after |
| `U` | another add-on it needs, and its lowest release |
| `O` | what to rename an old file of the same name to |

4. `S` shows it all, numbered; `C` changes a line and `X` deletes one.
5. `W` asks where to put it, reads every file for its length and checksum,
   writes the package, and checks it. If something's wrong (no room, a file gone)
   you're back at the menu with nothing lost. `Q` leaves without writing it.

### The other choices

- `V` shows a package and checks it, without installing it.
- `L` lists what's installed. "Not finished" is an install that stopped (a
  power cut, a full disk): remove it, then install it again.
- `R` removes an add-on: its files, and what it added to the BBS's lists, unless
  you've changed those since. It asks about scores and files you may have edited
  (Return keeps them), and whether an old file it renamed gets its name back. An
  add-on that another one needs can't be removed first.
- `S` shows `installer.log`: every install and removal, step by step.

### What to keep in mind

- A package is a program: it can do anything the BBS can. Install those you
  trust.
- Each add-on's receipt is `e.pk.<name>` on the Etcetera drive. Don't scratch it:
  it's how `PK` knows what to remove.
- On a Lt. Kernal shared by two systems, don't use `PK` on both at once.
- A login or AutoMaint module starts with the next call or the next AutoMaint;
  a new command works at once.
- If typing `PK` gives "Unknown Command", your BBS was set up before there was
  one. Add it with `IM`'s ECS editor, for the module `PK`; `UP` puts `i.PK` and
  the `i/PK.` files on the Module drive with the others.

## `UP`: Updating Image's files

Copies newer versions of Image's own files onto the drives they belong on,
and keeps each file it replaces so you can put it back. It's for the BBS
itself, not add-ons.

### Updating: `U`

1. Say where the new files are: one of Image's drives (1-6), or a device
   (8-30) and its drive, partition or LU.
2. Type a name (`i.CP`), a pattern (`i/MM*`), or Return for everything.
3. `A` takes all of them, `P` asks about each, `L` lists them with the drive
   each goes to.
4. If `im 128`, `boot 128` or the ML is among them, `UP` asks where the boot
   disk is. They can't be updated from the boot disk itself.
5. `Update 12 files?` starts it. A file that's the same already is left alone.

| File | Goes to |
|---|---|
| `s.` | drive 1, System |
| `i.`, `i/`, `sub.`, `++`, `t.`, `ml.rs232` | drive 5, Module |
| `im 128`, `boot 128`, the other `ml.` files | the boot disk |

It passes over everything else (`e.`, `u.`, `nm.`, `bd.data`...): those hold
your own settings and records. REL files are passed over too.

Each file is copied under another name and compared with the original first.
Only then is the old one renamed and the new one given its name, so a full
disk or a bad copy leaves the old file in place.

### Restoring: `R`

Type the file's name, or Return for all of them. Choose from the list, which
shows when each was replaced (1 is the latest; the last 99 that match are
shown). The file in use now is kept too, so a restore can be undone the same
way.

### The log: `V`

`update.log`, on the Etcetera drive, has a line for each file updated, added,
restored or failed:

```
updated  5 p up.2612171430.01 i.CP
```

That's `i.CP` on drive 5, a PRG file, whose old version is now
`up.2612171430.01` (2026, 12/17, 14:30, the first that time) on the same drive.

### What to keep in mind

- Don't scratch `update.log`: it's the only record of which `up.` file is which.
- The old files stay until you scratch them. `CP`'s Multi-Scratch with a
  pattern does it: `up.2612*` is December 2026's.
- Modules, `im` and the ML from one build go together. Update them all from the
  same disk, not some of them.
- After updating `im 128` or the ML, restart the BBS. Modules are used from the
  next time each is loaded.
- If typing `UP` gives "Unknown Command", your BBS was set up before there was
  one. Copy `i.UP` to the Module drive with `CP`, and add the command with
  `IM`'s ECS editor, for the module `UP`. Updates never touch your command set
  (`e.ecs.main`), so it stays added.

## `LTK`: Lt. Kernal Chat

A chat room for a BBS on a multiplexed Lt. Kernal hard drive, where up to
16 computers (stations) share one drive. Callers at different stations
talk to each other, and the sysop can come in at any station. It's a proof
of concept.

### What it needs

- The Lt. Kernal at device 8, with LU 10 (where the chat file goes; every
  station sees LU 10's user 0). Image finds the Lt. Kernal by itself at
  boot.
- `++ chatmode` and `i.ltk chat` on the system disk. `asm/build.sh` puts
  both on `build/image128.d81`.
- The `LTK` entry in the Extended Command Set. The `e.ecs.main` the build
  writes has it (any access group may use it). If `LTK` is an unknown command
  on your BBS, its `e.ecs.main` is an older one: add the entry with `IM`, then
  the ECS
  editor: command `LTK` (a long command), module `ltk chat`, and the
  access groups who may use it.

The first time anyone uses it, it makes `chatfile` on LU 10 (34 blocks).

### Running it

Type `LTK` at the main prompt. It tells you your station (the Lt.
Kernal's port number), lists who else is online, and offers a menu:

```
Lt. Kernal Chat: you're at station 1.

Online:
Port 00: IMAGE SYSOP (chat room)

C)hat, T)ranscript, W)ho, Q)uit:
```

| Key | Does |
|---|---|
| `C` | enters the chat room |
| `T` | shows the transcript, oldest first; a key stops it |
| `W` | lists who's online again |
| `Q` | back to the main prompt |

"Online" means logged on: a station shows as online, with its caller's
handle, from their logon until they log off (however they leave: `/G`,
the carrier dropping, their time running out), whether or not they've
typed `LTK`. "(chat room)" after a name means they're in the room; "with
SysOp" means the sysop is in the room at that station. A station that
crashed with a caller on stays listed until it boots again.

### One account, one station

An account can only be on at one station at a time. Somebody who logs on
with an account that's in use at another station sees:

```
That account is already on, at station 1.
```

and gets the login menu again. This needs `++ chatmode` on the Module
drive, and works whether or not anyone uses `LTK`.

At the console it asks "Log On Anyway?" instead, with No as the default.
Say yes if you know that station has crashed: its caller stays listed until
it boots again, and nobody can call in on that account until then. Being on
twice on purpose isn't a good idea: whichever logs off last saves its copy
of the account over the other's.

### In the chat room

```
Here: IMAGE SYSOP

* In the chat room. /x leaves.
* TEST ACCOUNT joined
IMAGE SYSOP: hello from zero
TEST ACCOUNT: hi from one
```

- Type a line and press Return to send it (78 characters at most; Delete
  works). It shows at every station in the room as `handle: text`.
- `/x` and Return leaves the room, back to the menu.
- Others coming and going show as `* handle joined`, `* handle left`, and
  `* handle timed out` (a station that stops answering for about 100
  seconds).
- A new line from another station shows within about half a second; a
  station coming into the room is seen within about 8 seconds.
- Up to 15 stations can be in the room at once. Past that: "The chat room
  is full."

### The sysop

At any station where a caller is in the room, turn `Cht` on (the
lightbar) to join: the room sees `* SysOp joined`, and while `Cht` is on
the keyboard at that station is the sysop's, and lines go out as
`SysOp: text`. Turn `Cht` off to leave (`* SysOp left`). A caller on the
modem at that station stays in the room and keeps typing on their own
line meanwhile.

### The transcript

Everything said in the room, joins and leaves too, goes into the
transcript: the last 8K or so (16 blocks of `chatfile`, the oldest
dropped as it fills). It's written by one station only (the
lowest-numbered one in the room), under the Lt. Kernal's lock 0 (`&,13`,
docs/prg-master.adoc), so two stations never write it at once. When that station
leaves, the next one takes over; a line can be lost or written twice at
that moment.

### Messages

| Message | Means |
|---|---|
| Sorry, the chat module isn't on the system disk. | `++ chatmode` is missing |
| This BBS has no Lt. Kernal hard drive. | no Lt. Kernal found at boot |
| The chat file isn't ready (error _n_): tell the SysOp. | 2: no room on LU 10 for `chatfile`; 3: no LU 10; 6: `chatfile` is an old, smaller one: scratch it (LU 10, user 0) and the next `LTK` makes a new one |
| The chat room is full. | 15 stations are in it already |

`LTK` also leaves at once when the caller's time is up or their carrier
drops.

## Booting: the boot screen

To boot it, and to choose 40 or 80 columns (the BBS runs in the mode
the 128 is in at boot, for as long as it runs): INSTALLING.md, "Booting
Image 128".

While Image 128 starts, a frame near the top of the screen shows two
lines: the step before on the first, and what it's doing now under it
(`im` 3404-3405: each new step moves the last one up). In order:

| Line | What's happening |
|---|---|
| _computer_ `System Detected.` | the computer and its screen |
| `Reading Drive Configuration...` | the drives' setup |
| `Reading System Info...` | the BBS's settings; then the number of users, e.g. `(12 Users)` |
| `Loading System Defaults...` | the lightbar, the Extended Command Set, the MCI print modes |
| `Setting Alarm Tables...` | the alarms, and the network's |
| `Enabling Function Keys...` | the sysop's function keys (`e.fkeys`) |
| `Reading System Configuration...` | the rest of the configuration |
| `Setting Clock...` | the clock read from its source (`IM` K); `Clock Set.` follows on the same line when it was |
| `Setting Default Checkmarks...` | the lightbar's checkmarks the BBS starts with (`e.lightdefs`) |
| `Reading Blocks Free...` | the drives' free space, listed below the frame |

### The blocks-free list

Each of the six drives gets a line: its name, its device and drive, the
kind of drive, and its blocks free. The drive is the drive
number on a dual drive, the partition on a CMD HD, FD or RAMLink, and
the LU (logical unit) on a Lt. Kernal:

```
 System Disk    8,0   1581       : 221
 E-Mail Disk    8,0   1581       : 221
 Module Disk   10,1   CMD HD     : 1,234
 User Disk      8,5   Lt. Kernal : 110922
```

The kind comes from the drive itself: `sub.sysdos` reads a few bytes of
each device's ROM (`m-r`: no reset, no disk access, so a drive in use
isn't disturbed), as the new-system setup's drive scan does. It knows a
1541, 1571 or 1581, a CMD HD or FD, a RAMLink or RAMDrive, and a Lt.
Kernal; a drive it doesn't know (an SD2IEC, say) shows `?`. Each line
clears the rest of its row (Esc Q), so a shorter count doesn't leave old
digits behind. A line fits 40 columns.

## The idle screen

What the BBS shows while nobody is connected (`i/lo.idle`). `?` lists
its keys. Most of them load another module, some as idle tools (the
sidebar below), which come back to the idle screen when they're done.
`5` (Garbage Collect) shows `Garbage Collecting` on the status line, then
the memory figures (`i.MM`, an idle tool; a key goes back).
These report on the status line's Area field instead, and their message
stays there for 30 seconds before `System Idle` comes back:

| Key | Message |
|---|---|
| `6` | `Resetting Modem`, then `Modem Reset`, or `No Answer From Modem` if it's off or not connected. The BBS runs without it, and tries again every 10 minutes |
| `+` `-` | `Default Color` and its number |
| `£` | `Answering Call` |
| `T` | the carrier detect setting (below) |

> **Sidebar: Idle tools**
>
> An *idle tool* is a module the idle screen runs for the sysop that comes
> back to the idle screen when it's done, not to the main prompt. The
> keys: `F` Feedback/Mail (`i.VF`), `C` Copy Files (`i.CP`), `D` Display
> Files (`i.RF`), `I` IM Configurator (`i.IM`), and `5`, after its
> garbage collection, the memory figures (`i.MM`).
>
> **How one starts.** `i/lo.idle` looks the key up in a few short strings
> (4222-4224), and the key's place in its string picks the line to run. A tool's
> line goes through 4890, which turns the SuperCPU off, takes the modem off hook
> (`ath1`), sets `tr%` to 101 so the module's carrier checks pass, turns
> the clock display off and sets `idletool` (2799) to 1; then it loads
> the module (`a$="MM":goto 70`). Those lines are run by GOTO
> (4224), not GOSUB: a module loaded from inside a GOSUB
> leaves the GOSUB's frame on BASIC 7's stack.
>
> **Writing one.** At the module's exit, `on peek({sym:idletool}) goto`
> a line that turns the mask back on and reloads the idle screen,
> `&,18,1:&,28,1:f1=3:a$="lo":goto 70` (`i.IM` 3042-3043, `i.MM`
> 3014); otherwise `goto 300`, the main prompt, as before. Check
> `idletool` at the start too, for what differs at the console: `i.MM`
> clears the screen first, `i.IM` sets a narrower line length. The idle
> screen clears `idletool` when it starts again (4200), so the same
> module run from the main prompt works as it always did.

### `r`: run a module

Unshifted `r` (shifted `R` is Reload LO) runs a module without logging
on, asked for as the main prompt's `R` does: its class (3 `i.`, 4 `i/`,
5 `sub.`, 6 `i/lo-`), name, device and drive (RETURN: the Module disk),
and a value for `mm`, `lm` or `im`. RETURN at the class or name goes
back. The idle screen comes back when the module is done, also after an `i.`
module that ends at the main prompt. Nobody is logged
on, so it isn't for modules that work on the caller's record.

### Your own keys: idle commands

Run `i.edit idlecmds` to give a key of your own to a module. Each command has
a key, a class (3 `i.`, 4 `i/`, 5 `sub.`, 6 `i/lo-`), a filename without the
class's prefix, a value and the text `?` shows. They're saved in `e.idle cmds`
on the Etcetera drive; the modules are on the Module disk. An `i/` or `i/lo-`
module waits for a key when it's done, so you can read its screen, and then
the idle screen comes back. As with `r`, nobody is logged on.

### `3`: blocks free

`3` (View Blocks Free) lists the six system disks as boot does (The
blocks-free list, above): one to a line, with the device and drive
(partition or LU), the kind of drive, and the blocks free:

```
  Blocks Free On System Disks

 System Disk    8,6   Lt. Kernal : 114214
 Mail Disk      8,5   Lt. Kernal : 110922
 Etc. Disk      8,6   Lt. Kernal : 114214
 Dir. Disk      8,5   Lt. Kernal : 110922
 Module Disk    8,5   Lt. Kernal : 110922
 User Disk      8,5   Lt. Kernal : 110922
```

The kinds come from `sub.sysdos`, the same scan of the drives' ROMs as at
boot, run again each time, so a drive added or switched since boot shows
as it is now. The counts aren't read again: they're the ones the BBS
keeps (`bf()`), read at boot and updated when a module reads the free
space on one of those drives (the Copier does, with `dr=0`: `im` 65 then
updates every system disk on that device and drive). So a count can be
older than the disk. The list stays on the screen until something
redraws it.

### Every 10 minutes

The idle screen does two things every 10 minutes: 36,000 jiffies of
`ti`, counted from the start of its loop (`i/lo.idle` 4200-4202 set
`ti$` to `000000`).

- It checks Prime Time again (4204, then 4540): the hours from IM's
  Misc. Features and the lightbar's `Tsr` right checkmark. Then it draws
  `PRIME` down the screen's right edge, or clears it.
- It resets the modem (4205: `i.lo` 3040, logged as "modem reset"). That
  sets `ti$` back to `000000`, which starts the next 10 minutes.

So a change to Prime Time's hours, or to the `Tsr` checkmark, can take up
to 10 minutes to show at the idle screen. Going back to the start of the
idle loop (4200), for instance after the `1`, `7` or `8` key, starts the
10 minutes again. In x128's warp mode the BBS clock runs about 10 times
as fast: about a minute.

### `T`: carrier detect (DCD)

The modem tells the BBS a caller is connected with its DCD (carrier
detect) line. Two lightbar checks, both on the page with `DCD` and `DSR`,
decide how the SwiftLink driver (`rs232_swift.asm`, `setcarr`) reads it:

| Check | Flag | Means |
|---|---|---|
| `DSR`, left | 60 (`$3c`) | which 6551 status bit is the carrier: on = DSR (bit 6), off = DCD (bit 5) |
| `DCD`, left | 58 (`$3a`) | invert the carrier ("Invert DCD Signal"): on = inverted |
| `DCD`, right | 59 (`$3b`) | "Carrier Present": shown by the BBS, not a setting |

(`DSR`'s right check, flag 61, turns the status line's RX/TX windows on;
it has nothing to do with the carrier. The user port driver,
`rs232_user.asm`, reads the carrier from the user port and ignores
`DSR`; `DCD`'s inversion, done in the IRQ, applies to both drivers.)

**In VICE (`start-image-128.sh`), DSR on, DCD off, and tcpser without
`-I`.** A SwiftLink cartridge wires the modem's DCD to the 6551's DSR
pin, and VICE does the same for the C64 and C128 (`aciacore.c`): the
carrier tcpser sends shows in status bit 6, and bit 5 never changes.
With `DSR` off the BBS reads that unchanging bit 5, and no setting of
`DCD` gives a working carrier: not inverted, it sees a caller all the
time; inverted, it never sees one. The second is the easy one to miss.
The idle screen looks right, the BBS even answers a call (tcpser rings,
the BBS sends `ATA`), but the caller gets only `AT` and no logon prompt,
and the BBS goes back to idle. tcpser's
`-I` (invert DCD) isn't needed: with `DSR` on, the carrier comes through
the right way round.

On real hardware, set `DSR` the way the cartridge is wired (a SwiftLink:
on), then use `DCD` for a modem that gives its DCD the other way round.

`T` turns the `DCD` inversion on or off (not `DSR`), waits a moment for
the BBS to read the carrier again, and says which setting it's on and
whether it's right:

| Message | Means |
|---|---|
| `DCD Normal: OK` | not inverted; no carrier, as there shouldn't be at the idle screen |
| `DCD Inverted: OK` | inverted; no carrier |
| `DCD Normal: Wrong` | not inverted, but the check mark shows with nobody connected: press `T` again |
| `DCD Inverted: Wrong` | inverted, but the check mark shows: press `T` again |

"OK" and "Wrong" are judged by the idle screen itself: nobody is
connected there, so a carrier means the setting is the wrong way round.
Pressing `T` while a call is coming in can give `Wrong` when the setting
is right; press it again when the line is quiet. Set `DSR` first: with
it off in VICE, `T` says `DCD Inverted: OK`, but only because the bit it
reads never changes, and no call gets through. With `DSR` on, the right
answer in VICE is `DCD Normal: OK`.

The settings are the lightbar checkmarks themselves, so they can be
changed there too.

**To keep them:** `T` and the lightbar change the checks only until the
BBS restarts, which sets them from `e.lightdefs` (`im 128` line 3250).
Once a call gets through, set the `DSR` and `DCD` left checkmarks the
same way in `IM`: **H** Lightbar/Alarms, **A** Lightbar Defs, then save;
`i/IM.lightbar` offers to make the saved table active. (Modem Config has
no carrier setting: its flag 9 is DTR, the BBS's own line to the modem,
and flag 11 picks the driver, User Port or SwiftLink.)

## `IM`: Configuration Editor

The BBS's settings, in one module (`i.IM`) and the `i/IM.*` modules it
loads for each part.

### Running it

- Type `IM` at the main prompt (a maintenance command in the Extended
  Command Set, `e.ecs.main`; who may use it is set in that entry).
- Or press `I` (IM Configurator) at the idle screen: the local sysop, no
  login. `Q` then goes back to the idle screen.

Each menu is a lightbar menu: press an item's letter, or move to it and
press Return. Every submenu's last item goes back to the main menu.

### The main menu

| Key | Item | What it does | Module |
|---|---|---|---|
| `A` | Macros Editor | the macros (`e.macros`) | `i/IM.macros` |
| `B` | Command Set | the Extended Command Set: the main prompt's commands, the modules they run and who may use them | `i/IM.ecs` |
| `C` | Payroll Editor | the users paid credits at AutoMaint, each an ID and an amount (`u.payroll`) | `i.IM` |
| `D` | Module Editors | a menu: `A` Login Mods, `B` AutoMaint Mods, `C` Wall Ads, `D` Quicklist, `E` Logoff Mods | `i/IM.logon` |
| `E` | Access Groups | the access groups' names and what each may do | `i/IM.access` |
| `F` | File Lists | the lists of files the BBS shows | `i/IM.filelist` |
| `G` | Function Keys | what the function keys type (`e.fkeys`) | `i/IM.macros` |
| `H` | Lightbar/Alarms | the lightbar's checkmarks, labels, alarms and color theme: below | `i/IM.lightbar` |
| `I` | Misc. Features | the settings below | `i/IM.misc` |
| `J` | Modem Config | the modem's profile (`nimodem.dat`). With no modem, choose **B** Setup/Import, then **5** No Modem: the BBS then starts without waiting for one | `i/IM.modem` |
| `K` | Set Time | sets the clock: from the clock source chosen (CMD, Lt. Kernal, DS12C887, Ultimate, TeensyROM, or the last AutoMaint date), by hand, or chooses another source | `sub.clocks` |
| `L` | System Drives | each of Image's six drives (System, E-Mail, Etcetera, Directory, Module, User): its device and drive (or Lt. Kernal LU), e.data records 52-57 | `i.IM` |
| `M` | Netmail Config | a menu: local info, modem specs, calling hours, `nm.create`, connections, the forward list, Netwall/Grf | `i/IM.netmail` |
| `N` | Base Editors | System Maintenance's editors; Fix BA Count is below | `i.SM` (if it's on the Module drive) |
| `Q` | Quit | back to the main prompt, or the idle screen | |

### `D`, `E`: Logoff Mods

The modules a caller gets at logoff, edited as the Login Mods are (the
same editor: Add, Delete, Edit, Insert, Move, Options) and saved as
`e.logoffmods` on the system drive. Each entry is an `i/lo-` module with
the access groups it runs for, and either Forced (it runs) or Optional
(the caller is asked "Launch ...?", or picks it from a menu: Options,
Use Menu, with menus on).

`i/lo.logoff` runs the list when the lightbar's `Sc2` right checkmark
(page 4, check 51) is on; with it off, or with no `e.logoffmods`, logoff
goes straight to "Leave Feedback?" and Bye, as it does after the list.
Some modules to start with:

| Module | What it does |
|---|---|
| `stats` (`i/lo-stats`) | the caller's activity this call: feedback, mail, posts, responses, uploads, downloads |
| `Lotto` (`i/lo-Lotto`) | Last Chance Lotto: guess 1-4 digits for credits |
| `online` (`i/lo-online`) | how long the caller has been connected: "1 hour, 4 minutes and 9 seconds" |

A module that sets `f1` to
anything but 1 ends the list; 5 takes the caller back to the BBS.

### `I`: Misc. Features

Each line shows the setting as it is; choose it to change it. Most are
e.data records, written as soon as they're changed; Return at a prompt
keeps what's there.

| Key | Item | Setting |
|---|---|---|
| `A` | Lt. Kernal Device | the Lt. Kernal's device number: 7-32, or 0 for none (e.data 38) |
| `B` | Autoweed Cutoff | months without a call before AutoMaint weeds an account: 0-48 (39) |
| `C` | Default Color | the text colour, 1-15, from a list (40) |
| `D` | Printer Address | the printer's secondary address (41) |
| `E` | Printer Linefeeds | whether the printer gets a linefeed after each Return (42) |
| `F` | Password Masks | the characters shown in place of a password as it's typed (43) |
| `G` | Time Zone | the system's time zone, from a list; with DST, its alarms are set too (Daylight saving time, below) |
| `H` | DST Rules | when DST starts and ends: below |
| `I` | Main Prompt | the main prompt's text (`bd.data`, on the boot disk) |
| `J` | BBS Name | (47) |
| `K` | System ID | two characters (51) |
| `L` | New User Credits | the credits a new account starts with: 1-65000 (58) |
| `M` | Prime Time | below |
| `N` | Chat Messages | the messages shown as the sysop enters and leaves chat (48, 49) |
| `O` | Main Menu | back to `IM`'s menu |

### Misc. Features `M`: Prime Time

Prime Time is the busy part of the day, when each call is kept short so
more callers get on. In it, a caller's time is cut to the Prime Time
minutes when they log on ("Please Note: It is now PRIME TIME."), the
idle screen shows `*PRIMETIME*`, and the status line `PRIME`.

The Misc. Features line shows it as the minutes and the hours: `Not Set`,
or `60, 12P-11P`. Choosing it shows:

```
1> Minutes/Call: 60
2> Start Time  : 12PM
3> End Time    : 11PM
```

| Key | Sets |
|---|---|
| `1` | Minutes/Call, 0-999: the time each call gets in Prime Time. 0 is no Prime Time |
| `2` | Start Time: the hour it starts |
| `3` | End Time: the hour it ends |
| Return | leaves ("Changes Saved.") |

Each change is saved as it's made (e.data record 20). Type an hour as
12-hour, `A` or `P` after it (`12A` is midnight, `12P` noon, `4P` 4:00
PM), or as a 24-hour number without either (`16`); only 0-23 are taken.

Prime Time runs from the start of the Start hour **until** the End hour:
`12P` to `11P` is noon to 11:00 PM. An End Time earlier in the day than
the Start Time runs past midnight: `12P` to `12A` is noon until midnight,
`10P` to `2A` is 10:00 PM to 2:00 AM. The same Start and End Time is no
Prime Time. (`im 128` line 84.)

The lightbar's `Tsr` right checkmark ("Prime Time Enabled", flag 7)
turns Prime Time the other way while it's set: on outside the hours, off
in them (30 minutes a call, if Minutes/Call is 0).

**When it's checked.** Prime Time isn't watched all the time:

- At logon (`i/lo.on` 4162). This sets the call's time, and the logon
  draws `PRIME`.
- During a call, whenever `sub.display` draws the caller's status area.
- At the idle screen, every 10 minutes ("Every 10 minutes", under "The
  idle screen").

So after the hours or the `Tsr` checkmark change, the idle screen's
`PRIME` can take up to 10 minutes to appear or go.

### `J`: the modem's escape character (S2)

`IM` J's flag 13 sets the Hayes escape character, the modem's register
S2, which Image sends in the modem's init string (`s2=`) at boot. A Hayes
modem goes back to command mode on a guard time with no data (S12,
normally a second), three escape characters in a row, then another guard
time; any other use of the character passes through as data.

| Flag 13 | S2 | Effect |
|---|---|---|
| not set (`00`, older configurations) | 27, Esc | what Image has always sent: a caller typing `+++` can't take the modem to command mode |
| `43` | `+`, the Hayes default | `+++` with the guard times takes the modem to command mode |
| another 0-255 | that character | |

The hang-up method (flag 2): `E`, ESCape Code Hang-Up, sends three escape
characters with the guard times, then (flag 4) `ATH`; `D`, DTR Hang-Up,
drops DTR instead.

ANSI callers get Esc through (`Esc[2J`, `Esc[1;1H`,
colour codes). That's safe with S2 at 27: each Esc is followed at once by
`[` and the rest of its sequence, never three Escs on their own with
silence around them. A module sending raw Escs (`&,51`) should do the same.

### `N`, `B`: Fix BA Count

Image keeps running totals of posts, uploads and mail (the `BA` command and
the idle screen show them) and the ID number the next new user gets.
After a crash, or files deleted or copied by hand, they can be wrong.
"Fix BA Count" (`i/SM.fixer`) counts again and stores what it finds.

From `IM`'s main menu choose `N`, Base Editors, then `B`, Fix BA Count:

| Key | Item | What it stores |
|---|---|---|
| `1` | Count Posts/Resps | the posts and responses on all the subs (e.stats 26, 27) |
| `2` | Count Uploads | the files in all the U/D directories (28) |
| `3` | Count User Mail | the letters waiting for all users (25) |
| `4` | Count Sysop Mail/Feedback/New Users | each of the three (24, 23, 29) |
| `5` | Scan User List for First Empty Slot | the next new user's ID (e.data record 31) |
| `A` | Do ALL of the above | all of them |
| Return | Back to Base Editors | nothing |

Each count is shown as it's made. Type `BA` at the main prompt to see the
new totals. To set a total by hand instead, use
[Edit B.A.R.](#f-edit-bar) on Editor Utils.

**When a new user's ID is refused.** If `NEW` gives out an ID higher than the
number of users, logging on with that ID number says "Login is not valid."
before it asks for a password. The stored next ID is wrong.
(`NEW` itself could do this: it stored a screen row, 17 to 21, instead of the
ID. Where `sub.display` doesn't have its own `l` yet, choose `5` after every
new user.) Choose `5`: the next ID becomes the first
deleted account's, or, with none deleted, one more than the number of users
(with 2 users, 3). It takes effect at once, without a reboot.

`5` only sets the ID for the *next* new user: an account already made with
too high a number keeps it.

### `N`, `G`: Editor Utils

From `IM`'s main menu choose `N`, Base Editors, then `G`,
Editor Utils: the editors for the BBS's setup files.

| Key | Item | Edits |
|---|---|---|
| `A` | Run Reledit | the message bases, U/D and U/X areas, SIGs and NetSubs ([below](#a-reledit)) |
| `B` | Run Sigedit | the SIGs: the same SIG editor as [`SE`](#se-sigedit), from `IM` |
| `C` | Convert Menu | makes an `e.menu` file from an `s.menu` file ([below](#c-convert-menu)) |
| `D` | Edit Menus | the `e.menu` files, as [`MENU`](#menu-the-menu-editor) |
| `E` | Edit Text Msg | the system messages callers see when they're turned away ([below](#e-edit-text-msg-the-system-messages)) |
| `F` | Edit B.A.R. | the activity totals `BA` shows ([below](#f-edit-bar)) |
| `G` | Edit Sayings | the sayings `SY` shows ([below](#g-edit-sayings)) |
| `H` | Quit | back to Base Editors |

#### `A`: Reledit

Reledit edits the settings of every message base, U/D library, U/X
area and SIG in one place. It first says how many of each there are, then
asks which kind: `S` Sub, `U` U/D, `X` U/X, `G` SIG, and `N`
NetSubs if the BBS is on a network. Give a number, or `L` for a list.

**`M`, Minutes,** sets the extra minutes a caller gets in the message
bases: going into `SB` adds them to the time left, and leaving takes
them back, so reading messages doesn't use up a call. Give 0 to 100 (0 for
none); Return keeps what's there. With none set, it's 20. They're kept in
`e.Sub`.

- **A message base, U/D or U/X:** 1 Title, 2 Access (the groups that can
  use it), 3 SubOp, 4 Device, 5 Drive, 6 Status (open or closed), 7 Type, 8
  Password, 9 Screens.
- **A SIG:** 1 Title, 2 Access, 3 SIGOp, 4-6 whether it has Subs, U/Ds and
  U/Xs, 7-9 which ones, 10 Screens.

These are the same settings the SubOp changes with `Z` inside the area.
They're kept in `e.Sub`, `e.U/D` and `e.U/X` on the Etcetera drive
(drive 3). Reledit's SIGs are in `e.Sig` there; `SE` keeps its SIGs in
`e.Siglist`.

#### `C`: Convert Menu

Convert Menu makes the menu files that [`MENU`](#menu-the-menu-editor)
edits. Give a menu number at "Menu #:".

It reads `s.menu` and that number from the System drive (drive 1), up to
60 lines, and writes `e.menu` and the number to the Etcetera drive
(drive 3): one item a line, which every access group can see. Then edit the
items' access, flags and text with `MENU`, or with `D`, Edit Menus.

An `e.menu` file with that number is scratched first. So convert a menu
once: converting it again throws away what you changed in `MENU`. Press
Return at "Menu #:" to go back.

#### `E`: Edit Text Msg, the system messages

When the BBS turns a caller away, it shows one of six short messages from
`e.text` on the Etcetera drive. You can reword them, up to 254
characters each. Its menu: **1** lists them, **2** edits one (give its number,
type the new text, and say Yes to "Ok?"), **3** quits. Back up `e.text`
first.

| # | Shown when |
|---|---|
| 1 | an area is closed: the message bases, U/D or U/X areas, or General Files (the lightbar's checkmarks, or a closed base or library) |
| 2 | there isn't room on the disk: for a post, mail, an upload, news |
| 3 | something is for the sysop only, such as a password in `ED`, or `MT` away from the console |
| 4 | the caller hasn't the access flag for it, such as `UL` or mail |
| 5 | a command in the command set can't run |
| 6 | a drive isn't there (`DR`, `RF`, `WF`) |

#### `F`: Edit B.A.R.

Sets the activity totals that [Fix BA Count](#n-b-fix-ba-count) and the
`BA` command show: feedback, mail, posts, responses, uploads,
downloads, new users, calls, and the time used and idle, for the last
call, the log, today and all time. The table shows each total with its
number: type the number, see the value, and type the new one. Return by
itself ends. They're in `e.stats` on the Etcetera drive.

#### `G`: Edit Sayings

The sayings `SY` shows are four lines each, in `e.say` on the
Etcetera drive. `L` lists them (from the number you give), `A` adds
one, `R` replaces one, `D` deletes one, `E` edits one line of one,
and `Q` quits. To add or replace one, give a border character for each
side, then up to four lines: they're centred, with the borders filling
out each line to 38 characters.

## `IM` H: Lightbar/Alarms

`IM`, then `H`. `i.IM` draws the menu; each choice but the last loads
`i/IM.lightbar` and runs its part.

| Key | Item | Edits | File |
|---|---|---|---|
| `A` | Lightbar Defs | the checkmarks the BBS starts with | `e.lightdefs` |
| `B` | Alarms | the alarm table | `e.alarms` |
| `C` | NetMail Alarms | the network alarm times | `nm.times` |
| `D` | Lightbar Labels | the lightbar's 64 labels | `e.lightbar` |
| `E` | Color Theme | the status area's colors | `e.data` record 22 |
| `F` | Main Menu | back to `IM`'s menu | |

Lightbar Defs reads the lightbar help text (`s.lightdefs`, a line for
each checkmark) when it starts, the first time in each visit to this
menu ("Reading Lightbar Help Text..."). A checkmark with no line there shows
"(missing text)"; if they all do, copy `s.lightdefs` to the System
drive (drive 1).

### `B`: Alarms

Image keeps 16 alarms. Each one sets a lightbar checkmark at one time of
day and clears it at another; modules and the idle screen act on those
checkmarks. The list:

```
 ##  OnTime OffTime Check Active?

  1) 12:00A 12:00A  At1-R if At1-L
  9)  2:00A --:--   DST-L  Yes *
 16)  4:00A  5:00A  Res-R  No
```

- **OnTime:** at this minute the checkmark is set (if the alarm is active)
- **OffTime:** at this minute it's cleared
- **Check:** the checkmark the alarm sets and clears
- **Active?:** `Yes` (always on), `No` (off), or `if` and a checkmark: on
  only while that checkmark is set (alarms 1-8 come that way, each switched
  on by one of page 8's `At1`-`At8` left checkmarks)
- **`*`** at the end: this alarm runs on specific days only (option 5)

Checkmarks are shown by their label as the lightbar has it, and the side:
`At1-R` is `At1`'s right checkmark. A label renamed in Lightbar Labels
(`D`) shows here at once.

The BBS checks the alarms once a minute, so an alarm acts on the minute it
names, not over a range: 2:00 to 3:00 means "set at 2:00, clear at 3:00".

**`--:--` means never.** As an on time, the alarm never sets its
checkmark. As an off time, it never clears it: the checkmark stays set
until something else clears it. That's how the daylight saving time alarm
works: it sets `DST` (checkmark 64) at 2:00, and the idle screen clears it
when it has run the check, even if a call was on at 2:00 and the check had
to wait for it to end. To enter `--:--`, type `-` for the time.

**Days.** An alarm can run on certain days of the week only: at its on
time, it sets its checkmark only on those days. Its off time clears the
checkmark on any day, so an alarm on at 10 PM Saturday and off at 2 AM
still clears on Sunday. The DST alarm runs on the days its rule changes
the clock: Sundays, for every rule shipped in `s.dstrules`.

Pick an alarm by number. Its screen shows the checkmarks with their labels:

```
Alarm #9:

 1) On Time:   2:00A
 2) Off Time: --:--
 3) Enabled
 4) Checkmark 64 (DST-L) is Triggered
 5) Days: S------
```

Then:

| Key | Changes |
|---|---|
| `1` | the on time (`h:mm` and `A` or `P`, e.g. `2:00 A`; `-` for `--:--`) |
| `2` | the off time, the same way |
| `3` | active: `E` always, `D` never, `C` while a checkmark (its number) is set |
| `4` | the checkmark it sets |
| `5` | the days it runs: digits `1`-`7` for Sunday to Saturday (`17` is weekends), `0` every day, or `?` to answer Yes or No for each day in turn |

Return at the list asks to save the table to `e.alarms`, and then whether to
make it active now (otherwise it's loaded at the next boot).

### `D`: Lightbar Labels

The lightbar has 8 pages of 8 labels, three characters each (`Sys`,
`Acs`, `Loc`...), and each label has two checkmarks, a left and a right.
This edits the labels themselves.

It starts with "Copying Lightbar Labels...Done", then shows page 1:

```
Lightbar Labels: Page 1

1) Sys  Checks 0/1
2) Acs  Checks 2/3
...
8) U/D  Checks 14/15

Load/Save/Next/Prev/#/Quit:
```

`Checks` are the label's two checkmark numbers, its left then its right
(label 1 on page 1 is 0 and 1, label 1 on page 2 is 16 and 17): the
numbers modules use for the flag (`&,52,`*number*`,`...).

| Key | Does |
|---|---|
| `1`-`8` | edit that label on this page |
| `N`, `P` | next or previous page (page 8 wraps to 1) |
| `L` | load the labels from `e.lightbar` again, dropping unsaved changes |
| `S` | save them to `e.lightbar` |
| `Q`, Return | back to the menu |

**Editing a label:** it shows the label and asks for a new one; type up
to three characters, in upper and lower case as they should show (`DSR`,
`Dbg`). A shorter one is padded with spaces; Return alone leaves it as it
was. The lightbar shows the new label at once, so you can see it before
saving.

**Saving:** `S` saves the labels to `e.lightbar` on the system drive
(drive 3); `im 128` loads that file at boot, so saved labels come back
after a restart. Leaving with changes not saved asks "Save Changes?": No
puts the labels back as they were ("Restoring Lightbar Labels..."), as
they were when the editor started or were last loaded or saved.

On the release's `e.lightbar`, page 5's first label is `DST` (checkmark
64, the daylight saving time alarm's; 65, its right, is free), and the
rest of pages 5 to 7 have placeholder labels: the left checkmark's number
in hex (`$42`, `$44`...). Naming one changes only its label, not what
uses the checkmarks.

### `E`: Color Theme

The status area's colors: the screen mask's values and its labels, and
the lightbar's background and highlight, which also colors the status
line's white bars (rows 22-24). The chat page window's flash cycles
through the same four. It shows each color, four themes to start
from and a preview:

```
Color Theme

1) Mask values      Gray
2) Mask labels      Light gray
3) Lightbar         Light gray
4) Highlight        White

5) Gray & White  6) The Blues
7) Monochrome    8) High Contrast

Preview:
User Pinacolada
 Sys  Acs  Loc  Tsr  Cht

#/Activate/Chat/Save/Quit:
```

| Key | Does |
|---|---|
| `1`-`4` | that color: a number 0-15, or `?` for the list of them |
| `5`-`8` | start from that theme's four colors |
| `A` | activate: the lightbar and the chat page flash change at once; the mask changes the next time it's drawn |
| `C` | the chat page window's flash, as when a caller pages you, in these colors: the screen mask shows while it flashes; any key stops it, and the mask and the colors go back as they were (activated only for the test) |
| `S` | save to `e.data` record 22 (then "Activate Saved Theme?") |
| `Q`, Return | back to the menu ("Save Changes?" if there are any) |

The four themes to start from (5-8):

| Theme | Mask values | Mask labels | Lightbar | Highlight |
|---|---|---|---|---|
| 5 Gray & White | gray | light gray | light gray | white |
| 6 The Blues | blue | light blue | cyan | white |
| 7 Monochrome | green | light green | green | light green |
| 8 High Contrast | light blue | orange | light blue | orange |

Picking one only fills in 1-4: change any of them after, then `A` to try
it and `S` to keep it.

High Contrast is orange and light blue, which colorblind callers can tell
apart: orange labels and highlight, light blue values and lightbar. `im
128` reads record 22 at boot; without one (as setup leaves it, `^`) the
colors are Image's own grays. The theme changes `&,69`'s colors 15 (the
labels), 12 (the values) and 1 (the white bars) in rows 16-24, so
modules that draw in the mask (`i/lo.idle`, `sub.display`...) need no change.

In 80 columns the VDC shows each VIC color as the 128's screen editor
does, and it has no orange: orange (8) is the VDC's dark purple. So
High Contrast is purple and light blue there.

## Debug mode: `Dbg`

Check the lightbar's left `Dbg` checkmark (page 4, check 56) to turn debug
mode on, and uncheck it to turn it off. It's for module writers: a module
can show its variables while it's on. The one that does now is `i.test calls`, on
`features.d81`, which says "Debug Mode: On" or "Off" when it starts.

## The border color on events: `Dbg`

The lightbar's right `Dbg` checkmark (page 4, check 57, "Border Color on
Event") lets Image change the 40-column screen's border to show what
happened since you last looked. With it off, nothing changes the border,
so there's nothing to set back by hand afterwards (`$d020` from a
monitor, as before 3.1).

| Border | Means | Where to look | Set by |
|---|---|---|---|
| Black | nothing new: the BBS started, or `VF` was run | | `im 128` 3001 (boot), `i.VF` |
| Red | a BASIC error: Image trapped it, logged it (`e.errlog`) and carried on | `VF`, Error Log | `im 128` 4034 |
| Green | a caller started the new-user application | `VF`, New Users | `i/lo.new` |
| Blue | a caller left feedback, or the sysop information was changed (logged as feedback) | `VF`, Feedback | `sub.feedback`, `i/lo-sysop info` |
| Light blue | a login failed its security check ("Login is not valid": the password, or the first name, last name or e-mail address it asked for at random, didn't match) | `VF`, Telecheck | `i/lo!telecheck` |

The border keeps the last event's color, so a red border may have been
turned blue by feedback since. Reading feedback (`VF`) sets it back to
black, with the checkmark on or off, so a color set before you turned the
checkmark off is cleared too. The 80-column screen has no border; the
colors show on the 40-column screen only.

Modules set it with `a=`*color*`:gosub 24` (`docs/prg-master.adoc`), using the
VIC-II's color numbers: 0 black, 2 red, 5 green, 6 blue, 14 light blue.

## Daylight saving time

The BBS can move its clock forward and back for daylight saving time by
itself, and show each caller their own local time, DST included.

**Turning it on.** Choose the system's time zone, during setup (Part II,
after the clock) or in `IM`, Misc. Features, `G` (Time Zone). The list
has the places that don't use DST as zones of their own (Arizona,
Saskatchewan, Puerto Rico, Queensland...). Choosing a zone with DST:

- notes whether the clock is on daylight time now, taking it as right
- adds an alarm (or two) that sets the `DST` checkmark (64, page 5) at the
  minute the clock changes, on the weekday it changes (Sundays, for every
  rule shipped)

At that minute, the idle screen sees the checkmark, clears it, and checks
the clock: on the change days it moves it an hour, on other days nothing.
If a call is on then, the check waits until the call ends. The BBS also
checks at boot, in case it was off at the change.

**Turning it off:** choose a zone without DST; its alarm is taken out.

**Callers** choose their own zone (Personal Information), and times are
shown to them in it, with their own DST: a caller in Arizona or in Europe
sees the right time all year, and the zone's name follows (`PST`, `PDT`).
A caller whose zone was chosen before this is asked to choose again, once.

**Clocks.** A CMD or DS12C887 clock is set too when the BBS's clock moves.
A clock the BBS can't set (Lt. Kernal, TeensyROM) is taken to
keep standard time: the BBS adds the hour when it reads one on daylight
time. The Ultimate is kept on standard time too: when the BBS sets it
(`K`, Set Time, after setting the clock by hand), it takes the hour off.

### `IM` Misc. Features `H`: DST Rules

From `IM`'s main menu: `I` (Misc. Features), then `H`.

The rules say when DST starts and ends; each zone names its rule by letter.
The screen starts with the system's zone and where its clock stands, then
lists each rule in words, with this year's dates (`*` marks the system's):

```
DST Rules: MST/MDT, rule U
Clock: MDT, daylight; set back: not yet

1) U US and Canada (since 2007) *
   Starts Mar 2nd Sun, 2:00 AM
   Ends   Nov 1st Sun, 2:00 AM
   2026: Mar 8 to Nov 1
```

`Clock` says whether the BBS has its clock on daylight time (the zone's
daylight name) or standard time, and whether the set-back at the end of DST
has been done: after the clock goes back, `set back: done` until it goes
forward again when DST next starts, so the hour that comes twice isn't set
back twice. (In the north that's from autumn to spring; for Australia and
New Zealand, whose DST ends in April, from April to the spring in October
or September.) They're e.data record 46's flags (docs/prg-master.adoc).

If `Clock` is wrong (the clock was set by hand across a change, say), set
the flags right with `F`, then check with `C`: with the flags right, `C`
moves the clock to match the rule if it needs it.

| Key | Does |
|---|---|
| `1`... | edit that rule, a field at a time (Return keeps each): its letter, its description, then for the start and the end the month, the week (1-4, or `L` for the last), the weekday (1 = Sunday), the time and whether it's local (`L`) or UTC (`U`) |
| `A` | add a rule, starting from the US one |
| `D` | delete a rule, after saying how many time zones use it (they'd have no DST) |
| `S` | save; if the BBS's zone has a rule, its DST and alarms are set again by the rule as saved |
| `F` | the flags by hand: is the clock on daylight time, and (on standard time) has it been set back this year. Only the flags: the clock isn't moved (use `K`, Set Time, for that, or `C`) |
| `C` | check the clock by the rule now, as the DST alarm does: if it's on the wrong side, it's moved an hour forward or back (and a CMD or DS12C887 clock with it), and the flags with it |
| `Q` | back (offering to save changes) |

A local end time is asked and shown as the clock reads it then, on daylight
time (2:00 AM for the US). When a country changes its dates, this is where
to change them.

## Messages and mail: `SB`, `EM`, `QM`, `F`, `NW` and `PS`

### `SB`: the message bases

`SB` shows `s.SB` (System drive) and asks "Which Sub?"; `SB3` goes
straight to base 3. If you keep SIGs ([`SE`](#se-sigedit)), the caller
picks a SIG first, and `SB>>` and `SB<<` step through them. In the list
of bases, `>` marks one the caller is SubOp of, `*` one they haven't
joined, and `+` a network base.

Going into a base shows its number and name, its entry screen
(`s.Sub` and its number; skipped in expert mode), and how many bulletins
are new and how many have new responses. A base can be standard,
anonymous (every post anonymous), non-anonymous (none can be), or have a
password; a closed base lets in only its SubOp and the sysop. **The SubOp**,
and callers with the Submaint or Remote Maintenance flag, see "You Have
SubOp Access Here" and get the commands marked *SubOp*.

| Command | Does |
|---|---|
| `R` *n*, Return | reads bulletin *n* and its responses |
| `S` *n* | lists the titles, from *n*: \*NEW*, \*NRB* (new responses) and \*FZN* (frozen) mark them |
| `RN`, F7, `SN` | reads, or lists, what's new on this base |
| `RA`, `SA` | reads, or lists, what's new on every base the caller has joined. With prompt mode on (`PM`), "[P]ost [N]ext [Q]uit" comes after each base |
| `A` *n* | one bulletin at a time: `N` next, `L` last, `R` read, `M` mail the poster |
| `P` | posts a bulletin: a title (it must differ from the others in its first 14 characters), on a standard base "File This Anonymously?", then the editor |
| `E` *n* | edits the caller's own post (any post, for the SubOp): its text, or its responses one by one. The SubOp can also delete responses older than their last call |
| `K` *n*, `KA` | kills the caller's own bulletins from *n* on, asking at each one (`S` to start, `A` to stop); `KA` all of them |
| *n*, `>`, `<` | goes to base *n*, the next one, the one before |
| `L`, `N` *n* | lists the bases; shows base *n*'s name |
| `J` *n* | joins a base, or leaves it (without SIGs) |
| `LD` | sets the date "new" counts from |
| `V`, `M`, `AS` | shows who the SubOp is; mails them; applies to be SubOp |
| `MS`, `VS`, `ID` *n* | mails the SIG's operator; shows them; a user's details |
| `Q`, `O` | back to the main prompt; logs off |
| `AC` | *SubOp:* gives a user up to 500 credits |
| `Z` | *SubOp:* the base's settings. The sysop can change every base's in `IM`: **N** Base Editors, **G** Editor Utils, **A** Reledit |

**After each bulletin,** with prompt mode on, "End Of Bulletin. Command?":

| Key | Does |
|---|---|
| Return | the next bulletin |
| `R` | responds (not to a frozen bulletin) |
| `P`, `P` *n* | replies privately, by mail, to the poster, or to the writer of response *n*. Not to an anonymous poster, except for the SubOp. On a network base it goes as net mail |
| *n*, `O` | reads the responses again, from response *n* |
| `F` | freezes the bulletin, or thaws it: no more responses. The poster can while it has none; the SubOp always |
| `K` | *SubOp:* kills it |
| F2 | the menu, `s.menu 8` |
| `Q`, `/` | stops reading |

A base holds 60 bulletins, and a bulletin 512 responses. Posting needs the
Post/Respond access flag and 35 blocks free; a post or response earns
credits for its length (a credit a line, times the caller's credit ratio).

The bases are set up in `e.Sub`, and the SIGs in `e.Siglist`, on the
Etcetera drive; each base's list is `d.sub` and its number on the
Directory drive, and the posts themselves are on the base's own drive.

### `EM`: E-mail

`EM` shows `s.EM` and counts the caller's mail. At its prompt:

| Command | Does |
|---|---|
| Return, *n* | reads the next message, or message *n*. After it: [A]gain, [F]orward (as e-mail or net mail), [R]eply |
| `A` | reads them all |
| `L` | lists them: number, from, ID, date sent, subject |
| `S` | sends: to a handle or ID, a subject, one carbon copy if you like, the editor, and "Return Receipt?" |
| `R` *n* | replies to message *n* |
| `V`, `VE` | says how many messages another user has, and how many are from the caller; `VE` lets the caller edit their own in that mailbox |
| `FR` | the caller's file storage: messages they've filed away, to read or delete |
| `D` | deletes mail: all, some (one at a time, with `F` to file one away), or none |
| `Q`, `O` | asks the same, then leaves; logs off |
| `NS`, `NM`, `NL`, `NA`, `NI` *n* | on a network: sends net mail; the map; the active nodes; all of them; one node |
| `SM` | *sysop, in pseudo-local mode:* forced mail, as [`FM`](#fm-forced-mail) |
| `VT`, `SL` | *sysop, in pseudo-local mode:* the network's transfer log and sysop log |

A return receipt goes back when the message is deleted without a reply.
Sending needs 20 blocks free on the E-Mail drive (drive 2). Each user's
mail is `m.` and their handle there; mail is logged in `e.em log`
(Etcetera drive). If a user's mail is forwarded to another BBS
(`nm.forward`), `EM` says so.

### `QM`: Quick mail

`QM`, or `QM` and an ID, writes a note to one user: their handle or ID,
a subject (Return: "Note"), the editor. Then "Send to another user?"
sends the same note to someone else. It needs the EMail flag, and logs the
note as "Local QuickMail".

### `F`: Feedback

`F` asks "Would You Like To Leave Feedback?", and then, if you have more
than one sysop in `e.sysoplist` ([`SF`](#sf-sysop-file-maintenance)),
which one, or `A` for all. After a subject, the caller writes it in the
editor. Feedback to one sysop goes to their mailbox; feedback to all of
them, or to a sysop whose entry says so, goes to `e.fback` on the
Etcetera drive, where [`VF`](#vf-view-feedback) reads it. It needs 35
blocks free on the Etcetera drive.

### `NW`: Net Wallwriter

The Net Wallwriter is a wall callers write on, shared over the network.
`NW` asks "View Netwall?" and shows what's been written since the caller's
last call, then offers "Add your comments?" (10 lines, if their access
group may write: `nm.config`). The wall is `nm.wall` on the E-Mail
drive; a header for each entry can go in `nm.wall header`.

In pseudo-local mode the sysop gets "(E)dit (K)ill (V)iew (W)eed": go
through the entries deleting or keeping, erase the wall, or weed out
everything older than so many days.

### `PS`: Personal signatures

`PS` keeps up to ten signatures for each caller, 0 to 9: view one, view
all, or create or edit one in the editor. Callers put one in a message
with the editor's `.u` command. They're `ps.` files (the number and
the handle) on the Etcetera drive, and `s.ps` is `PS`'s screen.

## Callers' file areas: `UD`, `GF` and `PR`

### `UD`: the U/D libraries

The upload/download libraries are where callers swap files. `UD` shows
`s.UD` (System drive), then the libraries the caller's access group can
use, and asks "Which U/D?". If you keep SIGs ([`SE`](#se-sigedit)),
the caller picks a SIG first. With the `U/D` checkmark on the lightbar,
`UD` is closed and callers see a message saying so.

Going into a library shows its name, its entry screen (`s.U/D` and its
number; skipped in expert mode), how many files are new and how many there
are, the caller's protocol, their credits and the blocks free. A library
can be:

- **closed:** only its SubOp and the sysop get in;
- **password:** the caller has to know it, once a call;
- **credit** or **free:** in a credit library a download costs a credit a block;
- **download only:** no uploads, except from its SubOp.

**The SubOp** of a library, and callers with the Submaint or Remote
Maintenance flag, are told "You Have SubOp Access Here", and get the
commands marked *SubOp* below.

| Command | Does |
|---|---|
| `S`, `S` *n*, Return | lists the files (from number *n*): blocks, times downloaded, name. Files not yet validated show as "(Unvalidated)" |
| `SN`, F7 | the files new since the caller's last call |
| `SA` | the new files in every library the caller can use |
| `SU` | the files waiting to be validated |
| `A` *n* | a file's details: who sent it, when, the computer, the transfer time, its description and comments. There, `N` and `L` move on and back, `D` downloads, `M` mails the uploader, `C` reads or adds comments, `R` reads it |
| `R` *n* | reads a file on the screen (SEQ as text, PRG as a BASIC listing) |
| `D` *n*, `DM` | downloads one file, or several in a batch |
| `U`, `UM` | uploads one file, or several |
| `E` *n*, `K` *n* | edits or kills an entry: the caller's own, or any for the SubOp. Killing takes back the uploader's credits, and can scratch the file |
| `SS` | sorts the list by name, size or times downloaded |
| *n*, `>`, `<` | goes to library *n*, the next one, the one before |
| `L`, `N` *n* | lists the libraries; shows library *n*'s name |
| `LD` | sets the date "new" counts from, as at the main prompt |
| `V`, `M`, `AS` | shows who the SubOp is; mails them; applies to be SubOp |
| `MS`, `VS`, `SG` | mails the SIG's operator; shows them; picks another SIG (`>>` and `<<` step through) |
| `ID` *n* | a user's details |
| `Q`, `O` | back to the main prompt; logs off |
| `V` *n*, `VN`, `VA` | *SubOp:* validates files, here or in every library. The uploader is paid their credits then, if the lightbar says to wait for validation |
| `M` *n* | *SubOp:* moves a file to another library |
| `AC` | *SubOp:* gives a user up to 500 credits |
| `Z` | *SubOp:* the library's settings: its entry screens, name, access groups, open or closed, type, password, SubOp, and where its files are (device and drive). The sysop can change every library's in `IM`: **N** Base Editors, **G** Editor Utils, **A** Reledit |

**Downloading** checks the caller's credits (one a block, unless the library
is free or they have Unlimited D/Ls), their time, and how many downloads
they have left this call. A file meant for another computer asks "Do You
Still Wish To Download It?". Batches (`DM`) work with the Punter
protocols, not Xmodem.

**Uploading** needs 250 blocks free on the library's drive, and the library
holds 60 files. The caller gives a name, PRG or SEQ, which computer it's for
(Return: any), and a description; then they send it. A new upload waits
to be validated before other callers can download it. The uploader is paid
in credits, blocks times their credit ratio: when it arrives, or when it's
validated, as the lightbar's checkmark says.

**At the console** the `Copier` protocol ([File
transfer protocols](#file-transfer-protocols)) copies files between drives instead, and `UM`
lists files already on the library's disk
([`UM`](#putting-files-in-a-ud-library-um)).

The libraries are set up in `e.U/D` on the Etcetera drive; each one's file
list is `d.u/d` and its number on the Directory drive, and the files are
on the library's own drive. Comments on a file are `e.ss.` files on the
Etcetera drive.

### `GF`: General Files

General Files is a menu of things to read, run or look at: text files,
movies, pictures, programs, and menus within menus. The main menu is
`d.GF.Main` (Directory drive) with its screen `s.GF.Main` (System
drive). A caller with Cursor Menus on, in Commodore graphics, gets a
lightbar menu; anyone else a list.

| Command | Does |
|---|---|
| *n* | opens item *n* |
| `L`, Return | lists the items |
| `S` | lists them with their credits, how often they've been used and when |
| `B`, `<` | back to the menu before |
| `M` | the main menu |
| `Q` | quits |
| `Z` | maintenance, for the menu's SubOp or a caller with Files Maint or Remote Maintenance |

An item can cost credits (not for a caller with Unlimited D/Ls); what's
spent goes into a pool, `e.cr.pool 1` on the Etcetera drive. Movies need
Commodore graphics. The lightbar menu's Other Options set the movie
speed and write a note to the sysop (with the EMail flag).

**Maintenance** (`Z`) adds items (up to 60 a menu), edits one (its title,
type, access, credits, filename, device and drive), kills one (and can
scratch its file), and sets the menu's own screen, prompt, name, SubOp and
drive. The types are Dir (another menu, a `d.GF.` file), Prg (runs an
`i.` module), Mod (an `i/GF.` module), Txt, Mov (a movie) and RLE (a
picture). With the `Sub` right checkmark on the lightbar, `GF` is closed.

### `PR`: picking a protocol

`PR` lists the transfer protocols in `s.m.protos` and asks "-->"; `?`
shows `s.protos`, a screen about them. The choice is kept in the
caller's account. It's the same as Terminal Parameters' U/D Protocol
([`EP`](#callers-own-settings)). At the console `PR` does nothing. What
the protocols are, and which to use: [File
transfer protocols](#file-transfer-protocols).

## Callers, the BBS and the network

Some of these need an access flag (set per access group in `IM`, or per
account in [`ED`](#ed-the-account-editor)); without it the command
says so, or just goes back to the prompt.

### `UL`: User List

`UL` needs the User List access flag. It asks:

- **F, Fast:** ID numbers and handles, in number order (from an ID you pick)
  or in handle order (from the first letters you type). Deleted and
  reserved accounts are marked.
- **R, Regular:** everything, for the users you search for. Pick from the
  list (handle, computer type, email address; with the Remote Maintenance
  flag or at the console also first name, last name and access group) and
  type what the field starts with; Return starts the list. The space bar
  stops it.

It reads `u.config` and `u.index` on the User drive (drive 6).

### `UB`: User Biographies

`UB` asks for a handle or ID and shows that user's town, state and a
line about themselves (and their real name, to a caller with the Remote
Maintenance flag). Callers write their biography at logon: the login
module `i/lo-UB.update` asks anyone who hasn't for their city, state and
up to 80 characters. A caller with the Remote Maintenance flag can edit their own.

The biographies are in `u.biographies` on the User drive. If it's not
there, the first caller with Remote Maintenance to use `UB` makes it.

### `BB`: BBS List

`BB` is a list of other BBSes that callers keep up. At "BBS Lister":

| Key | Does |
|---|---|
| `L` | the long list: name, number, speed, sysop, program, fees, games, comments |
| `N` | the normal list: name, number and speed, with tags for fees, U/D and games |
| `F` | the quick list: names and numbers only |
| `A` | adds a BBS (access group 2 and up): name, number, speed, sysop, program, comments and three yes-or-no questions. It won't take a name that's there already |
| `E`, `K`, `R` | the sysop (access group 9): edit an entry, kill one, or start the list over |
| `Q` | quits |

`L` and `N` ask first whether to list everything or only one speed,
whether to start at the top, and whether to pause after each one. The list
is in `e.nubbslist` on the Etcetera drive (drive 3); the first time,
`BB` makes it with room for 150 BBSes. Its menu is `s.nubbslist` on the
System drive.

### `BA`: BBS activity

`BA` (with the B.A.R./Log View flag) shows the BBS's statistics: feedback,
mail, posts, responses, uploads, downloads, new users, calls, time used and
time idle, for this call, the log, today and all time, and the date they
were last started over. They're kept in `e.stats` on the Etcetera drive.
In `IM`, **N** Base Editors, **B** Fix BA Count counts them again, and **G**
Editor Utils, **F** Edit B.A.R. sets them by hand.

### `TT`: Top ten

`TT` shows `e.top ten` (Etcetera drive): the ten users with the most
calls, downloads, uploads, blocks each way, credits, posts and responses.
The list doesn't change on its own: the maintenance module `i/lo.tt maint`
makes it, when it runs.

### `JA`: Jerk Award

A light-hearted vote. `JA` shows the nominees and their votes:

- **V** votes for one, once a caller (`e.jvoters`);
- **A** nominates a user (up to about 15 nominees), who gets mail from the
  "JERK AWARD NOMINATION COMMITTEE". The sysop can't be nominated;
- **Q** quits.

A caller with Remote Maintenance can then restart the award or delete a
nominee; restarting is also how the award's file, `e.jerks` (Etcetera
drive), is made the first time.

### `ST`: Status

`ST` shows the caller their own account over three pages: handle, email,
real name, last call, ID, access group, editor lines and calls; then
downloads allowed, files and blocks each way, credits, the credit ratio and
posts; then the access flags they have.

### `NU`, `CF` and `SY`: screens

- **`NU`** shows `s.new user`, and **`CF`** shows `s.config`, both on
  the System drive: write in them what new users should know, and what the
  BBS runs on. If the file isn't there, nothing is shown.
- **`SY`** shows a saying, picked at random from `e.say` (Etcetera drive),
  in four colours. Sysops write them in `IM`: **N** Base Editors, **G**
Editor Utils, **G** Edit Sayings (`i/SM.sayedit`).

### `T`: Time

`T` shows when the caller logged on, the time now, and the minutes they
have left ("Infinite" for more than 99).

### `NF`: News

`NF` lists the news items the caller's access group can read, with their
dates; type a number to read one, `L` to list again, `Q` to quit.

At the console in pseudo-local mode ([`ZZ`](#pseudo-local-mode-zz)), a sysop with the
Remote Maintenance and File Maintenance flags also gets:

- **A** to add an item: a title, the access groups that can read it, then the
  text in the editor (it needs 35 blocks free on the System drive);
- **E** and a number to edit one, and choose whether to give it today's date;
- **K** and a number to kill one.

The list is `d.n.Main` on the Directory drive (drive 4), and each item is
an `n.` file on the System drive.

### `LN`: Net nodes and maps

`LN` is about the network:

1. list all the nodes;
1. list the active ones;
1. one node's details: its name, sysop, number, whether it's active, and
   which nodes it calls;
1. the net map (`nm.map`, or `nm.map 80` on a wide screen);
1. the menu again.

At the console, **6** to **9** read the network's logs: the month's transfer
log, the sysop log, the error log and the NetSub tracking numbers, and
offer to delete them. Its menus are `s.netmenu` and `s.netmenuzz`
(System drive); the node files and logs are on the E-Mail drive (drive 2).

### `VB`: Voting Booth

At "Vote!":

- a topic's number (or `V` and the number) to vote on it: the topic is
  shown, then its choices; after voting, the caller sees the results and can
  leave an anonymous reason;
- `L` to list the topics (a `*` means there are reasons to read);
- `R` and a number to read a topic and its reasons;
- `Q` to quit.

A caller who has voted on a topic goes straight to its results. At the
console in pseudo-local mode, **A** adds a topic (its name, the access
groups, the text, and up to nine choices) and **D** deletes one. The list of
topics is `d.votes` on the Directory drive; each topic's text and votes
are `v.t.` files and its reasons `v.r.` files on the Etcetera drive.

### `CM`: Credit Mall

The Credit Mall trades credits, time and calls:

| # | Trade |
|---|---|
| 1 | time for credits: a minute for a credit |
| 2 | credits for time: five credits a minute, up to 60 minutes |
| 3 | calls for credits: today's calls left, five credits each |
| 4 | calls for time: ten minutes a call, up to 60 |
| 5 | gives credits to another user (up to 1000), who gets mail saying so |
| 6 | quits |

Access group 0 can't use it, and a caller who has downloaded much more than
they've uploaded (more than three times their credit ratio allows) is
turned away. Time for credits is closed to a caller with more than 101
minutes left, more than 1000 credits, or the Unlimited Credits flag.

### `C`: Chat with the sysop

`C` asks "Reason For Chat?" (Return cancels). The reason goes in the
day's log, and in the sysop's status window, and the chat page flashes on
the status line; it beeps too if the lightbar's background chat page
checkmark is on.

- **If the sysop is there** (the "sysop available" checkmark on), the caller
  sees "Paging Now!". **To answer,** turn on the `Cht` checkmark on the
  lightbar: the caller sees the BBS's "entering chat" message, and you type
  to each other until you turn it off.
- **If not,** the caller sees `s.chat 1` and is offered feedback
  ([`F`](#f-feedback)). Asking again shows `s.chat 2`, then `s.chat 3`
  and so on. With the "excessive chat logoff" checkmark on, a caller who
  asks once more than there are `s.chat` files is logged off.

## Callers' own settings

These are the commands a caller uses to set the BBS up the way they like
it. Most of what they change is kept in their account, in `u.config` on
the User drive (drive 6), and written there when they log off. The
exceptions are said below.

### `EP`: Edit Parameters

`EP` asks "Edit (I)nfo or (P)arameters?".

**Info** shows the menu in `s.m.info` (System drive, drive 1). Pick a number:

1. first name;
1. last name;
1. email address;
1. time zone, as `TZ`;
1. password, as `PW`.

**Parameters** shows "Terminal Parameters". Type a number to change one, and
Return when they're right:

| # | Setting | Choices |
|---|---|---|
| 1 | Computer Type | a list: Commodore 64, Commodore 128, Amiga and more. Then it offers that computer's usual settings: screen size, line feeds, translation and U/D protocol |
| 2 | Translation | the same menu as `AT` |
| 3 | Screen Columns | 22 to 80 characters a line; `?` shows a ruler to count with |
| 4 | Screen Height | 1 to 255 lines; `?` shows a ruler counting down, and asks the top number you can see |
| 5 | Line Feeds | on or off |
| 6 | Expert Mode | on or off, as `XP` |
| 7 | U/D Protocol | the transfer protocols in `s.m.protos`, as `PR` |
| 8 | "More?" Prompt | the same menu as `MP` |
| 9 | Cursor Menus | on or off, as `MN` |
| 10 | Text Editor | the line editor or the visual one. A caller using ASCII gets the line editor only |
| 11 | C128 Esc Codes | for a Commodore 128 in 128 mode, in Commodore C/G: the visual editor inserts and deletes lines quicker. Turning it on shows a test and asks whether it worked |

### `PW`: Password

`PW` asks for the old password first (it doesn't show as it's typed).
Then:

- **A** to type a new one, up to 14 characters. The handle isn't allowed.
- **B** for a random one the BBS makes up from syllables (like `STAFLIBON`);
  it shows it and asks "Is this ok?".
- **C** to keep the old one.

An account with no password, such as a new user's before they've set one,
goes straight back to the prompt.

### `TZ`: Time zone

`TZ` lists the time zones in `s.timezones` (System drive) and asks
"Which One?". Return keeps the one there is. The BBS then shows times to
that caller in their own zone, with its daylight saving rule. A caller
whose account has a zone in an older, shorter form is asked again at
logon.

### `AT`: Translation

`AT` picks how the BBS sends text to the caller's terminal:

| # | Mode |
|---|---|
| 1 | Commodore C/G (PETSCII, colours and graphics) |
| 2 | ASCII |
| 3 | ASCII and IBM graphics (the PC's line-drawing characters) |
| 4 | ASCII and ANSI colour |
| 5 | ANSI C/G |
| 6 | ATASCII (Atari 8-bit computers) |

`AT` by itself shows the menu and the current mode. `AT3` picks a mode
straight away; `AT+` or `AT-` steps to the next one or
the one before. The mode lasts for the call: it isn't kept in the account.

### `XP`, `PM`, `MN` and `MP`: on and off

- **`XP`, expert mode,** turns the menus shown at each prompt off or on
  (kept in the account).
- **`PM`, prompt mode,** shows or hides the prompts between messages in
  the message bases: "End Of Bulletin. Command?" after each bulletin, and
  "[P]ost [N]ext [Q]uit" after each base in a scan of new messages. It's on
  at the start of every call.
- **`MN`, cursor menus,** turns the graphic menus on or off (kept).
- **`MP`, the More prompt,** offers **1** Off, **2** On, **3** Messages Only.
  "...More? (Y/n)" stops the text after each screenful; Messages Only does
  that only while reading messages (kept). If the sysop has turned the More
  prompt off for the whole BBS, the caller sees "Sorry, More Prompt
  Disabled".

### `MX`: Macros

Each caller has four macros: a line of commands each, typed for them when
they press `1` to `4` at the main prompt. `SB^RN` in macro 1, for
example, reads new messages with one key (see [Stacked commands](#stacked-commands-and-the-command-history)).

`MX` shows the four. Type a number to change one (up to 62 characters;
Return keeps it), and Return by itself to save and leave. An empty macro
shows as "Use 'MX' Command To Configure".

The macros are in `e.macs` on the Etcetera drive (drive 3), four records
for each account, and they're saved when the caller leaves `MX`. The
BBS makes the file the first time anyone uses `MX`.

### `LD`: Last date

`LD` sets the date the BBS counts "new" from: new mail, and new posts on
the Net Wallwriter and in Net Graffiti. It shows the date of the last call
and offers:

1. **Add/Subtract Days:** a number from -999 to 999 moves the date (`-7`
   is a week back; `@YYMMDD` sets a date).
1. **Enter New Date:** MM-DD-YY; the dashes are typed for you.

Both then ask whether to change the time too, as `920A` or `1123P`.
The date is kept in the account.

### `TM`: SuperCPU turbo

`TM` turns a SuperCPU's turbo mode on or off. It works only if the sysop
has turned on the `Scp` checkmark (lightbar page 4) to say there is one;
otherwise the caller sees "This computer is not SuperCPU equipped". It
doesn't change the 128's own 2 MHz mode.

## Working with files

Sooner or later you'll want to tidy up a disk, put some new files in a
library, or leave a program for one caller. Each has its own command, but
they all let you choose files the same way, so learn it once and you know
it everywhere.

| You want to | Use | Module |
|---|---|---|
| scratch files you don't need | `CP`, Multi-Scratch | `i.CP` |
| add files on a library's disk to its list | `UM` in a U/D library | `i/MM.ud-local` |
| send several files to another system | Image Terminal, Multi-Upload | `i.t` |
| download several files from a U/D exchange | `DM` in `UX` | `i.UX` |
| leave a file for one caller | `DE` | `i.DE`, `i.DE2` |
| copy, scratch or read files on a Lt. Kernal | `SM`, Lt.K Utils | `i/SM.lk util` |

### Choosing the files

First you're asked for a pattern. Type the start of the names you're after,
and Image adds the `*` for you: `s.` finds every file starting with `s.`.
Press Return by itself to see everything.

The files then come up one at a time, with their size in blocks, name and
type, and Image waits for you at each one:

```
Pattern: zq0
 [Y]es [N]o [S]tart [A]bort

    1: "zq01,s"              ?: Yes
    1: "zq02,p"              ?: No
    1: "zq03,s"              ?: Yes
    1: "zq04,p"              ?: Start

 1-zq01
 2-zq03
Correct?:
```

| Key | What it does |
|---|---|
| `Y` | takes this file |
| `N` | skips it (so does any other key) |
| `S` | you've got what you came for: stop looking and carry on with the files you took |
| `A` | forget the whole thing; you'll see `>>Canceled!` |
| `E` | takes this one and all the rest. Image Terminal and `UX` offer it. Changed your mind? Press a key while they go by, and it starts asking again |

Where a list comes up with "Correct?", nothing has happened yet: say No and
your files are just as they were.

The choosing itself is done by `sub.sysdos`, on the Module drive. If you
update one of the modules in the table above, update `sub.sysdos` along
with it, since they're made to work together.

### Cleaning up a disk: `CP`

Type `CP` at the main prompt, or press `C` at the idle screen, then `M`
and Return for Multi-Scratch. At `Device, Drive:` type where the disk is,
such as `8,0`. On a Lt. Kernal the second number is the LU, and a number
from 1 to 6 by itself means one of Image's own drives (3 is Etcetera).

Choose the files, look over the list, and answer Yes to "Correct?". They're
scratched one by one, with the drive's answer after each:
`01:files scratched` is what you want to see. There's no undo, so it's worth a
second look at that list.

### Putting files in a U/D library: `UM`

This is how you fill a library from your own disks, with no modem involved.

1. Get the files onto the library's own drive first. `CP`, Copy Files, will
   do it.
2. At the console, choose `Copier` as your U/D protocol (Terminal Parameters,
   option 7). It's only in the list at the console. With any other protocol,
   `UM` waits for files from the modem.
3. Go to the library (`UD`) and type `UM`.
4. Choose the files. Ones the library has already are left out, and named with
   "Exists".
5. Answer Yes to "Correct?", then pick how to describe them: `A` (Auto) asks
   once and gives them all the same description, `M` (Manual) asks for each.

A library holds 60 files. When it's full it says "Sorry, Library Full", and
you'll need to kill a few entries before adding more. The library's list is
kept on the Directory drive. While it's being saved, the new one is called
`d.temp` with the library's number; if you ever find one of those left
over, the save was interrupted.

### Sending several files: Image Terminal

When you're calling another system with Image Terminal (`i.t`, the idle
screen's `←`), `8` on its menu is Multi-Upload. Choose the drive they're on
first: `2`, DOS Options, then Set Device/Drive.

Once you've chosen your files you'll see "Ready To Send 9 Files". Get the
other end ready to receive several, then press Return to start. Both ends
need the same protocol, and one that can send a batch, which means Punter;
Xmodem sends one file at a time.

### Downloading several files from an exchange: `UX`

Your callers can do this one too, with a protocol that sends batches (Punter,
not Xmodem). In the U/D exchange, `DM` lets you choose
a batch of files from the library's disk and then shows what they add up
to, with the time they'll take:

```
 1-zq01,s
 2-zq03,s
2 Blocks Total, Transfer Time: 00:19

S)can C)lear D)load K)ill A)dd Q)uit:
```

`A` adds more files to the batch, and if you change your mind halfway, Abort
leaves the ones you had. `K` takes one out, `C` starts over, `S` shows the
list again, and `D` sends them.

A caller needs enough time and credits for the whole batch. If they're short,
Image says so and keeps as many files as they can have, from the top of the
list.

### Leaving a file for one caller: `DE`

Have a program for just one person? `DE`, the Direct Transfer Editor, puts
it aside for them with no library involved.

Press `A` to add a record and give the caller's handle or ID. Then say which
device and drive the file is on, and go through the files until you reach the
right one: the first `Y` is it, and Image takes it from there. The caller
gets e-mail with the file's name and password, telling them to type `DX` at
the main prompt to fetch it.

The records are in `e.direct`, on the Etcetera drive, which has room for 20.
`L` shows who has picked theirs up. `W` weeds out the finished ones, and
asks whether to scratch each file from the disk too.

### Lt. Kernal files: `SM`

On a Lt. Kernal, the files can belong to different users (0-15) on each LU.
The Lt. Kernal File Utility works with any of them: type `SM`, then `F`
(Lt.K Utils) and `B` (Lt.K File Utils).

Multi-File Copy, Multi-File Scratch and the two Read choices ask for the
user number first, then `Device, Drive:` (the device and the LU), and then
you choose the files as above.

The two copy choices also ask where the files go `To`, and Copy File asks
for `From` the same way. Type the device, LU and user together: `8,6,0` is
device 8, LU 6, user 0. Each is a single digit except the user, so this
works with LUs 0 to 9. The Lt. Kernal copies within itself, so it has to be
the same device throughout; with another you'll see `Illegal Device (use 8)`, naming the one it wants. If you'd rather not go on, Return by itself
takes you back to the menu.

## File transfer protocols

A caller chooses a protocol in Terminal Parameters, option 7 (`U/D
Protocol`); going to a transfer area loads the one chosen (`sub.param1`
61102), or the list's first, Punter, for a caller who hasn't chosen. The
list is `s.m.protos` on the System drive (its format: DATA_FILES.md, "Transfer
protocols"); each line loads an overlay, `++ punter` or `++ xmodem`:

| Line | Protocol | Use it for |
|---|---|---|
| `punter00` | Punter | Commodore terminals (CCGMS, Novaterm...): the usual choice for them. Sends the file's type (PRG/SEQ) first |
| `punter20` | Image 1.3 Punter | Commodore terminals that expect Image 1.3's Punter, which sends no file type block for a single file |
| `xmodem01` | Xmodem/CRC | PC and Mac terminals (SyncTERM, Qodem, Tera Term...); 128-byte blocks with a CRC |
| `xmodem21` | Xmodem-1K | the same terminals, faster: 1K blocks. If the caller's end asks for checksums instead of CRC, Image sends 128-byte blocks, since 1K blocks go with CRC only |
| `punter10`, `xmodem11` | Relaxed Punter, Relaxed Xmodem/CRC | the same with longer timeouts: for a link that pauses (telnet over the internet, a busy WiFi modem) |

Xmodem-1K is new with Image 128: on the C64 its 1K block wouldn't fit
the overlay's memory. Only one file goes at a time with Xmodem; Punter
can send several (multi-Punter). At the console, the list also offers
`Copier`, which copies files between two of the BBS's drives (`++
copier`) instead of over the modem.

To leave a protocol out, take its line out of `s.m.protos` (a SEQ file:
copy it off with c1541, edit it, and write it back as `s.m.protos,s`).

## Image Terminal: the phone book

The idle screen's `←` loads Image Terminal (`i.t`), for calling out with
the BBS's modem. Its phone book (`e.phone` on the Etcetera drive) holds
20 entries, shown in two columns as a lightbar, as in CCGMS's dialing
directory: entries 1-10 on the left, 11-20 on the right, an
arrow (`<-` or `->`) between the columns pointing at the highlighted one,
and its number, graphics mode and BPS rate below them.

| Key | Does |
|---|---|
| CRSR up/down | the entry above or below: down from 10 is 11, from 20 is 1 |
| CRSR left/right | the entry beside it, in the other column |
| CLR | the first entry |
| Return | dial the highlighted entry |
| `E` | edit it: its name, number and settings (below) |
| `D` | dial an address that isn't in the phone book |
| `L`, `S` | load or save the phone book |
| `Q`, `←` | back to Image Terminal's menu |

After dialing or editing, the highlight is where it was. In 80 columns
the entries stay in the left half; the rows of keys and the entry's
details are 80 wide.

## Image Terminal: phone book settings

Each phone book entry keeps, with its name and number, a graphics mode
and a speed:

- **Edit** (`E` at the phone book's prompt) asks, after the number, for
  the graphics mode (`0` not set, `1` PETASCII, `2` ASCII, `3` ANSI) and
  the BPS rate (`0` not set, `1` 300, `2` 1200, `3` 2400, `4` 4800, `5`
  9600, `6` 19200, `7` 38400). Return keeps the one shown.
- **Dialing** the entry sets that graphics mode before the modem is used
  and dials at that rate, instead of the modem's own (`IM` J). Not set
  dials as before, so an older `e.phone` works unchanged.

The two settings are kept in the last two bytes of the entry's 50-byte
record (the mode + 16 times the rate), as in Image BBS 3's `i.t`, so an
`e.phone` file works on both. Built, but not yet tried on a call.

## Running the BBS in VICE

On a PC, Image BBS 128 runs in VICE's C128 emulator, x128 (VICE 3.8),
with tcpser as its modem: callers telnet in, and tcpser answers them
like a Hayes modem on the BBS's SwiftLink. `start-image-128.sh` starts
both. What each x128 switch it uses does for the BBS is below; the
debugging ones are in `DEBUG_TECHNIQUES.md`, "Using features in VICE".

### Starting it

```sh
sh start-image-128.sh
```

It starts tcpser, then x128, which boots the BBS from `boot 128`.
Callers telnet to port 6128 (`telnet your.host 6128`). Quitting x128
stops tcpser too. tcpser's log is `build/tcpser.log`.

To change what it uses, set these before the command, e.g.
`TELNET_PORT=6400 sh start-image-128.sh`:

| Setting | Default | Is |
|---|---|---|
| `TELNET_PORT` | `6128` | the port callers telnet to |
| `MODEM_PORT` | `25232` | the port between x128 and tcpser (this computer only) |
| `BAUD` | `19200` | the SwiftLink's speed, as IM's "tcpser (VICE)" modem profile |
| `TCPSER` | `~/bin/tcpser/tcpser` | where tcpser is |
| `JIFFYDOS` | `~/Documents/c64/JiffyDOS` | where the JiffyDOS ROMs are |
| `TCPSER_TRACE` | (off) | `sS` also logs the AT commands the BBS sends and tcpser's replies |

### The x128 switches, and what to set in Image to match

| Switch | For the BBS |
|---|---|
| `-ntsc` | an NTSC C128 |
| `-80col` | starts on the 80-column screen |
| `-kernal` | `JDOS128.rom`: JiffyDOS in the 128 |
| `-dos1581` | `Jiffy1581.rom`: JiffyDOS in the 1581s |
| `-drive8type` | `1581`: drive 8 is a 1581, with the system disk (`build/setup-test.d81`) |
| `-drive9type` | `1581`: drive 9 is a 1581 |
| `-9` | `build/s_files.d81`: the disk in drive 9 |
| `-ds12c887rtc` | a DS12C887 clock cartridge, so the BBS knows the time at boot |
| `-ds12c887rtcbase` | `0xd700`: the clock's address |
| `-ds12c887rtcrunning` | the clock is running |
| `-ds12c887rtcsave` | the clock keeps its time between runs |
| `-acia1` | a SwiftLink cartridge, the BBS's modem port |
| `-acia1base` | `0xde00`: at `$de00`, where Image looks for a SwiftLink |
| `-acia1mode` | `1`: a SwiftLink (not a Turbo232) |
| `-acia1irq` | `1`: on NMI, as a real SwiftLink |
| `-myaciadev` | `2`: its line goes to RS-232 device 3, below |
| `-rsdev3` | `127.0.0.1:25232`: device 3 is tcpser (`MODEM_PORT`) |
| `-rsdev3ip232` | so tcpser can tell the BBS about a caller (DCD) and hang up (DTR) |
| `-rsdev3baud` | `19200` (`BAUD`) |
| `-userportdevice` | `0`: no user-port modem, so only the SwiftLink has the line |
| `-autostart-warp` | loads at full speed, then runs at 1x (a modem needs 1x) |
| `-autostart` | `"build/setup-test.d81:boot 128"`: runs `boot 128` |

In Image, to match:

- **Clock:** `IM`, **K** Set Time, *Choose Different Clock Source*,
  **D** *DS12C887 Clock Chip*, base address `d700` (it offers `$D500`,
  where the chip is on a C64; on the 128 that's the MMU).
- **Modem:** `IM`'s modem configuration: the RS-232 interface (flag 11)
  is the SwiftLink, and the modem profile is "tcpser (VICE)".
- **Carrier:** tcpser runs without `-I`, and VICE's SwiftLink puts its
  DCD on the 6551's DSR bit: set the lightbar's `DSR` left check on and
  `DCD` left off; `T` at the idle screen then says `DCD Normal: OK`.
  Save it in Lightbar Defs ("`T`: carrier detect (DCD)", above).
- **Drives:** the new-system setup's Drives part, for drives 8 and 9.

### Trying the setup

`start-setup.sh` boots a fresh, unconfigured copy of the system disk
(`build/setup-try.d81`, copied from `build/image128.d81` each time), to
go through the new-system setup (press 1 at the start-up menu). Same
JiffyDOS and DS12C887 clock, without saving the clock's time, and no
modem.

| Option | Does |
|---|---|
| (none) | 80 columns, a fresh copy |
| `-40` | 40 columns |
| `-9 1571` | a drive 9 of that model (1541, 1571, 1581...) with no disk, for the setup's drive scan |
| `-hd` | a CMD HD as drive 9 (`-drive9type 4844`), its partitions 1-6 named for Image's drives |
| `-k` | keep the copy as the last setup left it, to boot that again |
| `-- ARGS` | more switches for x128 |

### Calling it

From another window: `telnet localhost 6128`. For a Commodore terminal,
`start-desterm.sh` runs DesTerm 128 in a second x128 with its own tcpser:
dial `atdt127.0.0.1:6128` in its terminal. Both can run beside the BBS:
each x128 and tcpser has its own ports.

### If it doesn't start

| Message | Means |
|---|---|
| `port 25232 is already in use (is another tcpser running?)` | a tcpser (or another BBS) is still running: quit it, or use other ports |
| `tcpser not found` | set `TCPSER` to where it is |
| `moved a stray "127.0.0.1:25232" file to build/` | x128 had left a file named like the modem's address; it would have taken the modem's data. Moved aside, and the BBS starts normally |
| `an x128 has build/setup-try.d81 open` (`start-setup.sh`) | quit the x128 using it first, or `-k` |

Change a disk image (copying files onto it with another program) only
with x128 quit, or the disk detached in x128: x128 writes its own copy
of the disk back.
