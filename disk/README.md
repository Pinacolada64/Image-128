# disk/

Data files `asm/build.sh` writes to `build/image128.d81` as they are
(Empire 6's `s.emp6.*` to `build/features.d81`).

| File | On the disk as | From | What it is |
|---|---|---|---|
| `e.lightbar.prg` | `e.lightbar` | Image BBS 3.0 release, D2 (2023-12-31) | the lightbar's 64 three-letter labels, loaded by `im` line 3110 (`&,7,dv%,8`, into `bartbl`) |
| `e.ecs.main.prg` | `e.ecs.main` | Image BBS 3.0 release, D2 (2023-12-31), with `LTK` added (11/14/2026), `ME` taken out, `FM` added and `FG` renamed `GC` (12/21/2026), `CP3` running `i.CP 128` (12/22/2026), and `UP` and `PK` added (12/23/2026) | the Extended Command Set's main definitions, loaded by `im` line 3106 (`&,42,4`) |
| `e.printmodes.prg` | `e.printmodes` | Image BBS 3.0 release, D2 (2023-12-31) | the MCI print modes, line 3108 (`&,7,dv%,7`, into `pmodetbl`) |
| `e.alarms.prg` | `e.alarms` | Image BBS 3.0 release, D2 (2023-12-31) | the alarm table, line 3112 (`&,7,dv%,9`, into `alarmtb`) |
| `nm.times.prg` | `nm.times` | Image BBS 3.0 release, D2 (2023-12-31) | the network alarm table, line 3116 (`&,7,dv%,12`, into `netalrm`) |
| `e.fkeys.seq` | `e.fkeys` (SEQ) | Image BBS 3.0 release, D2 (2023-12-31) | the sysop's function key macros (`f1$`-`f8$`), lines 3118-3126 |
| `e.lightdefs.seq` | `e.lightdefs` (SEQ) | Image BBS 3.0 release, D2 (2023-12-31), with 56 (`Dbg-L`, debug mode) off (12/23/2026) | the checkmarks the BBS starts with: 8 lines (pages) of 16 digits, read by `im` lines 3250-3258 |
| `s.visual.seq`, `s.visual 80.seq` | `s.visual`, `s.visual 80` (SEQ) | new (11/11/2026) | ++ visual's help (Ctrl-H): its keys, and the line editor's dot commands. sub.editor 60154 shows `s.visual 80` in 80 columns (ll%=80), else `s.visual`; the 80-column one is a copy of the other for now. Setup copies them to the System drive with the other `s.` files |
| `s.emp6.win1.seq` ... `s.emp6.win8.seq`, `s.emp6.zircon.seq`, `s.emp6.rage.seq` | the same, SEQ | Empire Deluxe (Centipede 128 BBS), `_WIN1`-`_WIN8`, `_ZIRCON`, `_RAGE`, from `game11.zip` at snowpig.org/centipede (11/22/2026): Centipede's clear-screen MCI (`£d1`) made `{clear}`, paragraphs rewrapped to 39 columns, win4's and win6's amounts set to what the game pays (30,000 bushels, 20 tons) | Empire 6's quest texts, shown by `i/emp.quests` (`games/empire6/centipede-to-image.md`, section 7) |
| `s.emp6.h.*.seq` | the same, SEQ | new, made by `tools/emphelp.py` from `games/empire6/help.txt` | Empire 6's help, a file for each prompt (EMPIRE.md, "Help"). Edit `help.txt`, not these |
| `s.emp6.tourney1.seq` ... `s.emp6.tourney12.seq` | `s.emp6.tourney1` ... `s.emp6.tourney12` (SEQ) | Empire Deluxe (Centipede 128 BBS), `_TOURNEY 1`-`_TOURNEY 12`, as the user corrected them in 2014 (`games/empire6/tourney N.txt`: typos, extra commas), made with `tools/centseq.py --text` (11/24/2026): each paragraph coloured in turn as the Centipede texts colour theirs, the result line purple with its amounts white, wrapped to 39 columns | the tournament's stories, shown by `i/emp.tourney` |
| `s.m.protos.seq` | `s.m.protos` (SEQ) | Image BBS 3.0 release, D2 (2023-12-31), with a line added (11/20/2026) | the U/D protocols `sub.param1` and `sub.protos` list (DATA_FILES.md, "Transfer protocols"): the release's five, then `xmodem21 Xmodem-1K` (`++ xmodem` with 1K blocks), last so that the numbers users have chosen stay the same. Setup copies it to the System drive with the other `s.` files |
| `s.menu 4.seq` | `s.menu 4` (SEQ) | Image BBS 3.0 release, D2 (2023-12-31), with `ME` changed to `SH` and `FG` to `GC` (12/21/2026) | the local commands' help menu, which `??` shows (`sub.local` im=2). `ME` and `SH` were one command under two names; `ME` is gone from `e.ecs.main`. Setup copies it to the System drive with the other `s.` files |
| `s.lightdefs.seq` | `s.lightdefs` (SEQ) | Image BBS 3.0 release, D2 (2023-12-31), with `Trb`'s two lines changed to `Dbg`, and `Dcd` and `Dsr` to `DCD` and `DSR` (12/23/2026) | the help text for each checkmark, a line each (128), which `IM` H's Lightbar Defs shows. `Dbg-L` turns debug mode on; the release's line said it disabled it. Setup copies it to the System drive with the other `s.` files |
| `today.Jan.seq` ... `today.Dec.seq` | `today.Jan` ... `today.Dec` (SEQ) | Image BBS 3.0 release, D2 (2023-12-31), with three fixes (below) | Today in History: the facts `i/lo/today` picks today's from (format: docs/prg-master.adoc, "Today in History files"; edit them with `tools/today.py`) |

The 3.0 originals are on `master d2 2023-12-31.d81` in the ImageBBS3
repo (`Larry Hedman/master-release-2023-12-31/`).

Fixed in `today.*` (`tools/today.py check` finds them in the originals):

- `today.Mar`: `R0315` (Beware the Ides of March!) had `S` in column 10,
  which isn't a weekday, so it never showed; now a space.
- `today.Aug`: `S0838` (Lea and Perrins begin making Worcester Sauce),
  no such day; now `S0830`, where it sits in the file (between the 29th
  and the 30th).
- `today.Aug`: `B0808` (Rudi Gernreich) was 81 characters, one more than
  `&,2,2` reads; now wrapped onto a `C` line.
- `today.Dec` keeps the zeros the original has after its `^` line (the
  maker stops at the `^`).
