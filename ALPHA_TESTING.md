# Alpha Testing: What Needs Trying

Thanks for helping test Image BBS 128! Most of it has only ever run in
VICE, the emulator, on one or two test systems, with nobody but us calling.
This chapter lists what hasn't been tried yet, so you can pick something
that suits the equipment you have.

You don't have to do it all, or in order. One item, tried properly and
reported, is a real help, and "it worked" is worth telling us too: that's
how an item comes off this list.

## Before you start

- **Test on copies.** Several of these checks scratch files, copy whole
  disks or change accounts. Use a spare disk, or a copy of your disk images,
  and never the only copy of a BBS you care about.
- **Leave some room on your disks.** A 1581 disk with only about 80 blocks
  free has hung in VICE when a relative (REL) file, such as `u.config`, had to
  grow. A few hundred free blocks is safe.
- **Note which build you have.** It's on the first line of the boot screen:
  `Image BBS 128 v1.0`, then a date and time.
- **Make a test account** for calling in, as well as the sysop's, so you see
  what a caller sees.

If you only have a few minutes, boot it on a real 128 (H1), or call it with
your favorite terminal program and look around (C1).

## Telling us what happened

Look in Known Issues and at
https://github.com/Pinacolada64/Image-128/issues first, in case somebody
has seen it already. Then go to
https://github.com/Pinacolada64/Image-128/issues/new/choose and pick a
form: _Alpha test result_ for a check from this chapter, whether it worked
or not, or _Bug report_ for anything else that went wrong. There are two
bug reports, one for sysops and one for callers. For a typo or a mistake in
the manuals, there's _Documentation_. You'll need a GitHub account, which is
free.

If your callers find something, send them there too. Their form doesn't ask
about your drives or your build, only for the first line they see when they
connect (such as "image bbs 128 v1.0 alpha 1") and when it happened, so you
can look for the error in `VF`.

The form asks for what we need. If you'd like to write it down while you're
at the 128, this is what to note:

    Test:      T2, Punter upload
    Result:    failed
    Build:     v1.0 and the date from the boot screen
    Computer:  real 128 (or VICE and its version), 80 columns
    Drives:    1581 as 8, SD2IEC as 9
    Modem:     SwiftLink and a WiFi modem at 9600
    Caller:    CCGMS on a C64, 40 columns, Commodore graphics
    What I did, what I saw, what I expected

Leave out the lines that don't matter for your test. If you saw an error,
copy its number and line, and look in the error log: `VF` reads it, and it's
the file `e.errlog`. A photo of the screen is fine. Take out your callers'
names, passwords and phone numbers before you post anything.

## Real hardware

Hardly any of Image 128 has been checked on a real Commodore 128, so
everything in this section is wide open. "It works in VICE" doesn't promise
much about timing, disk drives or modems.

| Test | Try this | You should see |
|---|---|---|
| H1 | Boot on a real 128, in 40 columns, then in 80 (choose with the `40/80 DISPLAY` key before you boot) | the boot screen, then the idle screen, with the clock running |
| H2 | Log on at the console and wander: read messages, `VF`, `IM`, log off | no errors, no stray characters, and the idle screen again after |
| H3 | Leave it at the idle screen overnight | it's still running, on the right day, and it answers a call |
| H4 | In 80 columns, read something long, so the screen scrolls, and write a message | clean scrolling, and the cursor where you're typing |
| H5 | Set up a new system from start to finish on real drives; if you can, once more onto a disk that's too small | every file copied and checked; `setup.log` names any that failed, and `R` tries them again. A disk that's too small is caught before anything is copied: "Copy anyway?" |
| H6 | Boot with a CMD hard drive, FD or RAMLink connected, and with an SD2IEC | the blocks-free list shows each drive with its device number and type |
| H7 | On a spare 1581 disk with under 100 blocks free, let new users sign on until `u.config` has to grow | we don't know! In VICE it can hang. Tell us how many blocks were free |
| H8 | `IM`, `K` Set Time, with a clock you own: CMD, DS12C887, Ultimate or TeensyROM | the right date and time, now and after the next boot. Setting a CMD clock from the BBS has never been tried on a real one |
| H9 | Set up a new system from a disk set: the two 1581 disks, or the seven 1541 disks (Setting up, "The disk sets") | setup asks for each disk by number, refuses a wrong one, asks for disk 1 again at the end, and the BBS boots from it |
| H10 | The clock test: from the idle screen, `r`, 3, `test clockrate`, then `T` (copy it from `features.d81` to the Module drive first) | "The clock keeps real time.", or "The clock and the machine agree." without a DS12C887 |

## Modems and calls

| Test | Try this | You should see |
|---|---|---|
| M1 | Take calls through a SwiftLink with a real or WiFi modem | it answers, the caller gets the logon, and it hangs up at the end. The section on `T`, carrier detect, in Sysop Commands helps if it doesn't |
| M2 | The same through the user port | the same |
| M3 | Hang up in the middle of things: while reading, at a prompt, in a transfer, and while the output is paused | the BBS notices, and is back at the idle screen, ready for the next call |
| M4 | Call and type nothing until you're thrown off | "Sorry, Idle Time Exceeded.", not "Time Limit Exceeded" |
| M5 | Set Prime Time (`IM`, `I`, `M`) to run past midnight, such as 10P to 2A, and call on both sides of midnight | the Prime Time notice and shorter time both times, and neither after 2 AM |
| M6 | Image Terminal: dial phone book entries that have different graphics modes and speeds | each one connects at its own speed, in its own mode |
| M7 | Setup's Modem part, with your modem on the user port or a SwiftLink | it finds the modem and says it answered; the BBS then takes calls with it. With the modem off or unplugged, setup says it didn't answer, and lets you go on |
| M8 | Read a long message or two with commands stacked, such as `SB1^R1^R2^R3`, and hold the space bar down, calling from your usual terminal program | "Commands Stopped.", and a clean prompt |
| M9 | Start the BBS with the modem switched off, then switch it on | the idle screen, with `No Answer From Modem` for a while, and you can log on at the console. Within 10 minutes of switching the modem on, or as soon as you press `6`, it takes calls |

## Callers' terminals

Our own calls were mostly 80-column ones, in Commodore graphics and ANSI.

| Test | Try this | You should see |
|---|---|---|
| C1 | Call with your usual terminal program, log on, read and post, send mail, log off | nothing garbled, and lines that fit your screen |
| C2 | Call as plain ASCII, no colors | no stray codes; lists you'd pick from with a highlight bar are numbered instead |
| C3 | Call in 40 columns | menus and lists that fit, with no words cut at the edge |
| C4 | Turn on the More prompt in Terminal Parameters as an ASCII caller, and read something long | "...More?" at each screenful, and `N` skips the rest |
| C5 | Sign on as `NEW`, pick your computer from the list, then log on again with the ID number you were given | the usual settings for that computer, or yours if you say so; then your password is asked for, and you get in |
| C6 | Write and edit a message in the visual editor (Terminal Parameters, 10), in Commodore graphics and in ANSI | your text comes out as you typed it, both when you post and after you edit |
| C7 | In Terminal Parameters, 7, look through the transfer protocols and pick one | a list that fits your screen, and your choice is remembered next call |
| C8 | Log off the ordinary way | "Leave Feedback?" is asked once, with Yes as the default |
| C9 | Sign on as `NEW` from an Atari 8-bit computer or its emulator: press your Delete/Back Space key when asked | ATASCII: the text, graphics and reverse video look right, and Return works at every prompt |
| C10 | The same from an Atari ST, an Amiga, or anything else that isn't a Commodore or a PC | the usual settings it offers for your computer suit it |
| C11 | Log on as the sysop from another computer and edit an account with `ED` (in pseudo-local mode, `ZZ`): in Commodore graphics, ANSI and ASCII | both pages fit, the lists you pick from work, and the change is there when you look again |
| C12 | Call from a Commodore 128 in 128 mode, in Commodore graphics, and turn on C128 Esc Codes (`EP`, 11). If your terminal program doesn't let the codes through, tell us its name | the test's line 2 vanishes and line 3 moves up under line 1; say Yes, and the option says On. In an ordinary terminal it doesn't, and No leaves it Off |
| C13 | In the visual editor, insert a few lines (Esc, then `I`) and delete some (Esc, then `D`), in Commodore graphics and in ANSI; on a 128, with C128 Esc Codes on and off | the screen matches your text: `Ctrl-L` draws it again, and nothing changes |
| C14 | In the visual editor, split a line (Return in the middle) and join it again (Delete at its start), and try `Ctrl-O`, `Ctrl-K` and `Ctrl-U` from your usual terminal program | the text moves as the help (`Ctrl-H`) says, and `Ctrl-X` saves what you see. Tell us which keys your program keeps for itself |

## File transfers

The transfer protocols have been tried between two emulated 128s, or with a
PC, but not in a whole session on a BBS. Please compare the file you get with
the original: its size, and that it runs or reads properly.

| Test | Try this | You should see |
|---|---|---|
| T1 | Xmodem/CRC and Xmodem-1K, both ways, with SyncTERM or another PC terminal | the same file at both ends |
| T2 | Punter, both ways, with a Commodore terminal such as CCGMS or Novaterm | the same, with the right type (PRG or SEQ) |
| T3 | Any of them over the user port, and over a SwiftLink at its top speed | no more than the odd retry |
| T4 | The Relaxed protocols over telnet or a slow WiFi link | the transfer survives the pauses |
| T5 | A batch from an exchange: `UX`, then `DM`, with Punter | every file you chose arrives |
| T6 | A batch with Image Terminal's Multi-Upload | the same, at the other end |
| T7 | Leave a file for a caller with `DE`, once with Graphic Menus on and once with them off (two different modules, `i.DE` and `i.DE2`), and fetch it with `DX` | the caller's e-mail has the password, and the file arrives |

## At the console

You can do these without a modem.

| Test | Try this | You should see |
|---|---|---|
| S1 | Go through the menus you use most and press each letter | every letter does what the menu says. Many menus were rewritten to read their keys a new way |
| S2 | `UM` in a U/D library: add several files | they're in the list with the right size and type |
| S3 | `RF`, `CP` and `DX`: show a directory with odd names in it (spaces, commas) | whole names |
| S4 | `CP3`: read a file and send it to a printer | it prints. Lower case (`L`) may drop you back at the menu; tell us if it does |
| S5 | `CP3`: print with no printer on, and use `H` with a CMD drive | the whole menu again; the partition list |
| S6 | `IM`, `N`, `B` Fix BA Count: do them all, then `BA` | totals that match what's on the BBS |
| S7 | `IM`, `N`, `G` Editor Utils, `B` Run Sigedit | the SIG editor, and a way back |
| S8 | `FM`: send Forced Mail to your test account | it's shown at that account's next logon, before the main prompt |
| S9 | Add a few Logoff Mods (`IM`, `D`, `E`), turn on the `Sc2` right checkmark, and log off | each one runs, then the goodbye |
| S10 | Run the BBS in 40 columns for a while: `IM`, the editors, a pause with `NO SCROLL` | everything fits, and the pause shows on the status line |
| S11 | `VER` in pseudo-local mode (`ZZ`) | a build date for every overlay |
| S12 | `ED`: on a test account, change the computer type, a date, the flags and the access group; then delete, reserve and bring back an account | each change is kept, and the account logs on afterwards with the new settings |
| S13 | The idle screen's `r`: run a module, and have somebody call while it's running | the module finishes, the idle screen comes back, and the BBS takes the next call |
| S14 | Sign on as `NEW` at the console | the same questions as a caller gets, and an account that works |
| S15 | Pick a section of Sysop Commands about a caller's command, such as `UD`, `EP` or `PF`, and follow it as you use the command | the BBS does what the manual says. Those sections were written from the program, not by trying each command, so tell us about anything that differs |
| S16 | On a copy of your system, `UP`: update from a disk of newer files, then `R` puts one of them back. A real CMD drive or SD2IEC is a good one to try | each file on its own drive, 0 failed, and the old version back after `R` |
| S17 | On a copy of your system, `PK`: install an add-on, use it, then remove it with `R` | it works; afterward its files and command are gone, except scores you chose to keep |
| S18 | On a copy of your system, `PK`: install `today-hist.pkg` from a real 1541 with JiffyDOS (`image128-today.d64`) | it copies all 14 files without stopping. If it freezes, tell us which file it was on |

## Lt. Kernal hard drives

We've only had VICE's Lt. Kernal. If you have a real one, back it up first.

| Test | Try this | You should see |
|---|---|---|
| L1 | Boot and run the BBS from a real Lt. Kernal | as on any other drive |
| L2 | `SM`, `F`, `B` Lt.K File Utils: Multi-File Copy and Multi-File Scratch | the right files, and only those, copied or scratched |
| L3 | The same with files that belong to a user other than 0 | the same |
| L4 | Two or more stations on a multiplexer, with callers on both; try `LTK` | each keeps its own call, and they can chat |
| L5 | Run setup from the Lt. Kernal, with its Modem part, and once from a disk set | each LU gets its files, and the BBS boots from the Lt. Kernal |
| L6 | `IM`, `J` Modem Config, `B`, then `5` No Modem on one station only | that station starts without waiting for a modem; the others keep theirs |
| L7 | Edit accounts with `ED` | as on any other drive |
| L8 | Two stations on a multiplexer: log on at one, then with the same account at the other, once at the console and once by modem | "That account is already on, at station ..."; the console is asked "Log On Anyway?", the caller gets the login menu |
| L9 | Start two stations on a multiplexer at the same moment, on a day neither has been on yet | both reach the idle screen: one does auto-maintenance while the other says "Station #... has already started Auto-Maintenance." and waits, and the day's totals are in the log once |
| L10 | Two stations on a multiplexer, up at midnight, one idle and one with a caller who posts, uploads and logs off around then | neither locks up; one does auto-maintenance; the caller's entries are all in the log of the day they logged on |

## NetMail and the NetWall

These need NetMail set up, and most test systems don't have it.

| Test | Try this | You should see |
|---|---|---|
| N1 | Exchange mail with another board, both ways | it arrives whole, at the right user |
| N2 | At "Destination Node", type a board that isn't in your node list | "No Node Found.", and nothing sent |
| N3 | Weed the NetWall further back than a month, such as 60 days | only the older entries go. Keep a copy of `nm.wall` |
| N4 | Send files to another board with `IM`, `N`, `J` Netfiles. At the other end, take one whose name is already on the disk, and choose 1, Change Name | the files arrive whole, the renamed one under its new name |

## Already on our list

No need to report these; they're known:

- Everything under _Open_ in Known Issues.
- `UX`'s Multi-Download counts credits twice, so a caller gets to choose
  about half the files they could pay for.
- The screen can't be switched between 40 and 80 columns while the BBS runs.
- `image128.d81` alone doesn't have the `s.` screens or the shipped `e.` files;
  the disk sets do ("Setting up a new system").
