# Empire 6

## Introduction

Empire is a game of ruling a medieval realm, a year a turn: buy and sell
land and grain, feed the people and the army, build markets, mills and
palaces, raise soldiers, sail to colonies, and attack the other rulers on
the board, until one is Emperor. Empire 6 is the Image BBS version, and
this is its port to Image BBS 128 (the `empire` branch, 11/2026; work in
progress, not yet in `master`).

**Where it came from.** Empire 5.1 ran on Image BBS 1.2. Empire 6.0 is
its rework for Image 1.2 (2010-2014, the changelog below), kept in
[Pinacolada64/ImageBBS](https://github.com/Pinacolada64/ImageBBS)
(`v1.2/games/empire6`), and copied unchanged into `games/empire6/` here
as the starting point. The port brings in ideas and texts from Empire II
("Empire Deluxe", the Centipede 128 BBS game): its quests, its stats for
horses, timber, spices, cannons and forts, and its stories
("Appendix: Centipede to Image").

## Playing

The sysop puts `i.empire` on a menu command (or runs it with `R`, class
3, `empire`). It offers the Empire wall ("Read Empire wall?"); a new
ruler is asked their name. Then:

1. **The menu** (`i/emp.startturn`): `H` Hold a Tournament, `I`
   Instructions, `N` Empire News, `O` Other Rulers, `P` (or `C`) Play
   Empire, `T` Town Activities, `Y` Your Stats, `Q` Quit; `M` Maintenance
   for the sysop.
   **A tournament** (`H`), before the year, with a noble to ride, a
   horse and 900 serfs to watch: a **Royal tournament** (`R`,
   `i/emp.royal`), the ruler's champion jousting in a bracket of four, or a
   **Wager joust** (`W`, `i/emp.tourney`), Empire II's: one of twelve
   stories and stakes (100 acres, 1,000 gold, a noble, 7,000 bushels, a
   shipyard and 100 acres, 2 tons of timber, won or lost).

### The royal tournament

The ruler sets the purse (1,000-10,000 gold: the more, the better the
knights who come), names a champion the first time, and may take Baron
Graznick's wager (one of Empire II's stakes, won if the champion wins
the tournament). Then a semifinal and a final, each three passes: aim at
the **H**elm, **S**hield or **L**ow, and **C**harge or ride **S**teady.

- A helm strike is the hardest to land and likeliest to unhorse (3
  points); a shield strike lands most and can shatter the lance (2); low,
  between (1). Charging hits more often, and is hit more often; riding
  steady defends.
- The champion's skill, the realm's horses (the more, the better the
  mount) and the rival's skill decide the odds. Unhorsing the other ends
  the match; otherwise the most points after three passes (level: more
  passes).
- Won, the champion's skill rises 3 (lost, 1), and a beaten knight may
  swear loyalty (a noble). Unhorsed, a champion may be hurt and rest three
  days. The final won keeps the purse at home, wins the wager, and makes
  the news.
2. **The year** (`i/emp.trading`): the weather (poor to fantastic), land
   and grain to buy or sell at the year's prices, the harvest, the season
   (from Image's clock), feeding the people and the army (Return gives
   what they need, or all there is), the census, and investments:
   soldiers, markets, mills, palaces, foundries, shipyards, nobles,
   diplomats, ships.
3. **The colony** (`i/emp.colony`), with ships: serfs, grain and exports
   carried, the colonists fed, storms, pirates and the natives.
   On the way out a ruler may find an uncharted island and claim it (1 in
   20, and 1 in 100 more for each ship, up to 1 in 5: `ix`, the islands).
   Then **the island** (`i/emp.island`, Empire II's), with ships and an
   island: grain,
   serfs, nobles with their soldiers, navigators and spices out; spices
   traded for timber or exports, ships and forts built, the island fed;
   grain, serfs, soldiers, horses and exports home, the exports sold to
   the market master or held in the dry dock (a $100-a-ton storage fee,
   and 20 tons or more may spoil). Pirates, storms, winds, shipworms and
   mutiny at sea both ways, and Empire II's finds: uncharted islands
   (treasure, a lost colony, wild horses; an eruption, pirates, cannibals)
   and wreckage (survivors, exports, spices, a rescued prince; a sea
   serpent, a waterspout, fog), each with its story (`s.emp6.isle1-6`,
   `s.emp6.wreck1-7`) and in the news. With no find, another ruler's
   island may be sighted (a fort and 3 cannons), or Lord Randall's: attack
   it round by round, ships, nobles and soldiers against forts, cannons and
   its garrison; win a fort and a share of its serfs, grain, horses,
   spices, exports and cannons, or lose ships and cargo
   (`{:sub.island_raid}` in `i.empire`).
4. **Combat** (`i/emp.combat`): attack another ruler, soldiers and
   nobles against theirs.
5. **A quest** (`i/emp.quests`), each turn after combat, as in Empire
   II: nine of them,
   each with its story and payout: Raid the Pirates' Camp, Mystery of the
   Haunted Cave, Rescue the Maiden's Sister, The Quest of the Gods,
   Eradicate the Evil Cult, Search for the Island of Spice, Quest for the
   Legendary Bird City, Look for the Mountain Side Ship, Seek Arch-Mage
   Zircon's Help.
6. **The end of the year** (`i/emp.endturn`): taxes, pay, the rank
   (Lord, Prince, King, Emperor), and another year or not.

**Help**: `?` at a prompt explains it: what is being asked, and what each
answer does. Where `?` lists the choices instead (the menu, investments,
the battle, the quests, the Town...), `??` is the help. The questions
answered with one key, `Y` or `N`, have none.

The Town (`T`) has Lucifer's Den, Warrior Promotion, the Realtor's
Advice, the Slave Market, the tax rate, Utopia's Auction, warriors to buy
and train, and Your Status. A ruler has a few turns a call; the game
remembers them across the call (`emp6mem`, below).

**Your Status** (`Y`) shows the 22 stats, one column on a 40-column
screen and two at 80 (`ll%`). A ruler with an island sees what it holds
next: serfs, soldiers, horses, grain, timber, spices, exports, forts and
cannons, and the exports in the mainland's dry dock. In one column, it
waits for a key before the island. During the island trip it shows the
island as it stands, without what's aboard the ships.

## Changes from Empire 5.1

### In Empire 6.0 (Image 1.2)

From `games/empire6/changelog.txt`:

- Numbers with commas (`{:sub.comma_value}`), an integer `a%` for MCI
  output (`&"... {pound}%a ..."` instead of `str$()`), and
  `def fn r(x)` for the random numbers (79 `rnd`s)
- Return at the feeding prompts gives the amount needed
- The game split into modules ("mini-plus" files, `+.emp6.*`), loaded
  and run by `{:sub.load_lmp}`, each ending in `return`; trading split
  from the turn's start (it was too big)
- The wall writer moved to `startup`, its file renamed (`e.emp6.wall`
  in the code; the changelog says `e.emp6wall`) so an Empire 5.1 wall
  isn't overwritten; `e.emperor` renamed `e.emp6 config`;
  new players made in `startup`
- Maintenance reached in local mode too (not only access level 9); the
  reset moved into it
- In combat, a dropped carrier saves both rulers' stats
- "This year's harvest is ... bushels"; "Colonies", not "Colonys"

### In the Image 128 port (11/2026)

- **Image 128's module scheme**: `i.empire` resident at lines 3000-3999,
  its modules `i/emp.*` at 4000, loaded by Image (`im` line 72) when
  needed; a module that needs another returns a request in `tw`
  (Programming, below)
- **The player file** grows from 100-byte records of 16 numbers (which
  big values overran) to 200 bytes: a name and 21 numbers, with Empire
  II's **horses, timber, spices, cannons and forts** (fields 17-21)
- **Quests** from Empire II, with the payouts its code gives (not its
  docs'), and its stories as `s.emp6.*` files
- **Your Status** formatted with `PRINT USING` (through `&,15,9`), in one
  or two columns by the caller's width
- **The season** at the feeding, from Image's clock, turned around south
  of the equator (the BBS's DST rule)
- **Plurals** done once (`{:sub.plural}`, `{:sub.count_noun}`): "1 ship
  is", "3 ships are"
- **40/80 columns**: the text word-wraps (`lp=1`) instead of the 1.2
  version's `l$` line breaks
- **Debug mode**: the lightbar's `Dbg` checkmark (`db`)
- **The tournament** reached at last (`H`, as in Empire II), with all
  twelve outcomes, Empire II's amounts, a horse needed, and its stories
- **The royal tournament**: an interactive joust, a champion who improves
  (`i/emp.royal`)
- **"Wait til ... hears about this!"** names the sysop again (`i1$`, read
  from `u.config`)
- About 70 fixes, each marked `' 128:` in the code, among them: the
  year's weather (`wc`) was never set, so prices divided by zero; an
  investment's number was never kept, so anything bought gave free
  soldiers; `tr` (the tax rate) was used for `tr%` (the time left), so at
  0% tax the game ended; `on -(tr%<1) goto` gave ?illegal quantity;
  losses could come out negative (`fn r()` is at least 1); `a%` overflowed
  past 32,767; a module's `goto` into `i.empire` leaked the BASIC stack;
  `{:sub.comma_value}` dropped a minus sign; a short ration read as a
  full one

## Modules

| Module | Lines | Does |
|---|---|---|
| `i.empire` | 3000-3999 | the resident part: the turn loop, the shared subroutines (below), stats in and out, ranks, Your Status, the news |
| `i/emp.startup` | 4000- | the wall and the news, a new ruler's realm, the sysop's first run |
| `i/emp.startturn` | 4000- | the turn's menu |
| `i/emp.trading` | 4000- | the year: weather, prices, land and grain, harvest, season, feeding, census, investments |
| `i/emp.colony` | 4000- | the colony: cargo, colonists, exports, the voyage's dangers |
| `i/emp.island` | 4000- | the island trip (Empire II's): the fleet's cargo both ways, trading and building on the island, feeding it, the market master; `Dbg` picks the sea's event |
| `i/emp.combat` | 4000- | attacking another ruler |
| `i/emp.quests` | 4000- | Empire II's quests, after a battle |
| `i/emp.endturn` | 4000- | the year's end: taxes, pay, rank |
| `i/emp.town` | 4000- | the Town's shops and services |
| `i/emp.maint` | 4000- | the sysop's maintenance: rulers' stats, the config, the reset |
| `i/emp.tourney` | 4000- | the wager joust (`H`, `W`): Empire II's tournament, one of twelve stakes won or lost |
| `i/emp.royal` | 4000- | the royal tournament (`H`, `R`): the champion's joust, pass by pass |

Sources: `modules/i.empire.lbl`, `modules/i_emp.<name>.lbl` (`_` for
`/`); the Image 1.2 originals in `games/empire6/` (`Empire6.lbl`,
`plus_emp6_<name>.lbl`).

## Data files

| File | Drive | Kind | Holds |
|---|---|---|---|
| `e.empire6` | 3 | REL, 200 bytes | records 1-24, a ruler each: name, land, soldiers, serfs, nobles, grain, tax rate, money, palaces, markets, mills, foundries, shipyards, diplomats, ships, colonies, training, horses, timber, spices, cannons, forts, islands (field 22, 12/08/2026: a record without it is read as 1 island if the ruler's island record is theirs, else 0). Records 25-48, each ruler's island (record = the ruler's + 24), the same fields in the same order (the island's exports where the colonies are; the exports held in the mainland's dry dock where the training is): `{:sub.island_load}`, `{:sub.island_save}` |
| `e.emp6 config` | 3 | SEQ | the land an Emperor needs (`ln`), the auto-reset (`mp`), the BBS credit exchange and its rate (`en`, `nn`) |
| `e.empnews6` | 3 | SEQ | the news (`{:sub.log_event}` appends) |
| `e.emp6.wall` | 3 | SEQ | the Empire wall |
| `s.emp6.win1`-`win8`, `s.emp6.zircon`, `s.emp6.rage` | 1 | SEQ | the quests' stories (from Empire II, rewrapped for 39 columns: `disk/README.md`) |
| `e.emp6.champs` | 3 | REL, 40 bytes | a ruler's champion (record = the ruler's): name, skill, wins, the day a hurt champion may ride again |
| `s.emp6.h.<topic>` | 1 | SEQ | the help, a file for each prompt (Help, below) |
| `s.emp6.tourney1`-`tourney12` | 1 | SEQ | the tournament's stories (Empire II's, as corrected in 2014, coloured and wrapped by `tools/centseq.py --text`) |

`asm/build.sh` puts Empire's modules and the `s.emp6.*` files on
`features.d81`: there's no room for them on `image128.d81`. Copy the modules to
the Module drive (5) and the texts to the System drive (1).

## Programming

### Lines, modules and jumps

`i.empire` is at 3000-3999 and stays in memory; a module (`i/emp.*`) is
loaded at 4000 by `{:sub.load_lmp}` (`a$="name":gosub` it: `im` line 72
loads `i/emp.name` unless it's there already) and returns. A module
can't load another (Image 128's nested reload: `modules/TODO.md`), so it
returns with a request in `tw`: from `startturn`, 1 the Town, 2 quit, 3
maintenance, 5 the wager joust (`{:sub.tourney}`), 6 the royal
tournament (`{:sub.royal}`), each then the year; `i.empire` acts on it.

The modules jump to `i.empire`'s lines by number, so **those lines can't
move**. `modules/emp6-includes.lbl` names them (each is its Image 1.2
number plus 3000); C64List 4.04 can't name a line in another file, so the
modules write the number with its first digit as a raw byte, `{$33}010`
for 3010. After changing `i.empire`, build and run
`tools/empcheck.py`: it checks each named line is still where the table
says (43 of them), and exits 1 if one moved. Room to grow is between
them (Your Status has 3071-3089). After changing any module,
`tools/empvars.py --write` brings "Variables by module and routine"
(below) up to date.

### C64List and BASIC 7.0

`i.empire` is built with C64List 4.06 (`{include:..\Basic70.bas}`), so
it uses BASIC 7.0 (`instr`, `do`/`loop`, `print using`). The modules use
the preface (4.04); one that uses a BASIC 7.0 keyword is built from a
4.06 copy automatically (`tools/basic7.py`, docs/prg-image128.adoc). To move a
module to 4.06 for good: `tools/to406.py`.

### Shared subroutines in `i.empire`

| Line | Name | Does |
|---|---|---|
| 3005 | `sub.load_lmp` | load and run `i/emp.<a$>` |
| 3010 | `sub.comma_value` | print `x` with commas, through PRINT USING (`z$ l`; `j` right-justifies in 11) |
| 3015 | `sub.str_to_int` | `an`, `an$` as a whole number without its sign |
| 3020 | `sub.any_key` | "(Press any key)" |
| 3025 | `sub.open_playerlog` | open `e.empire6` |
| 3030 | `save_stats_quit` | save, then quit (`goto`) |
| 3035 | `sub.save_your_stats` | write the ruler's record (`g3`) |
| 3040 | `sub.load_your_stats` | read it |
| 3050 | `sub.other_rulers` | the list of rulers |
| 3060 | `sub.rank` | the rank's name in `d2$` |
| 3070 | `sub.request_your_status` | Your Status if `an$` is `Y` |
| 3071 | `sub.your_status` | Your Status, and the island's (`status_island`, 3270). It reads the island's record into `il()`, except while `i/emp.island` runs (`n8$`), when `il()` is ahead of the record |
| 3090 | `sub.log_event` | `tt$` to the news |
| 3092 | `sub.read_config` | `e.emp6 config` into `ln`, `mp`, `en`, `nn` |
| 3115 | `sub.title` | the rank's title in `d2$` (from `tz`), as `sub.rank` |
| 3200 | `sub.plural` | `a$` ("ship" or "colony/colonies") for `pz` items, with `vb$`/`hv$` ("is"/"are", "has"/"have") |
| 3210 | `sub.count_noun` | the count and the noun: "3 ships" |
| 3220 | `sub.island_load` | the ruler's island (record `g3`+24) into `il$`, `il(1)`-`il(21)`; a new one if there's none |
| 3223 | `sub.island_save` | the island's record written |
| 3230 | `sub.island_raid` | another ruler's island (or Lord Randall's) sighted and raided, for `i/emp.island`; `h7` 0 none, 1 won, 2 lost |
| 3380 | `sub.show_text` | the text `a$` from the System drive, word-wrapped to the caller's width |
| 3390 | `sub.help` | the help on topic `a$` |

### Help

A prompt's help is a file of its own on the System drive (1),
`s.emp6.h.<topic>`. The topic is 7 characters at most, so the name fits
in 16. A module shows it after its input, then asks again:

```
if left$(an$,1)="{f2}" then a$="feed":gosub {$33}390:goto {:_220}
```

A typed `?` arrives as `{f2}` (`chr$(137)`). Where `?` alone lists the
choices, test for `"{f2:2}"` (`??`) before it. The input has to allow 2
characters. The investments' "Buy how many?" has a file for each,
`inv1`-`inv9`. With no file, it says there's no help yet.

`{:sub.help}` changes `a$`, `dr`, `e%` and `l9`, and closes file 2: the
player editor (`i/emp.maint`) opens the player file again after it.

The texts are written in `games/empire6/help.txt`, a section for each
topic. After changing it, run `tools/emphelp.py`, which writes the files in
`disk/`. `tools/emphelp.py --check` tells whether every topic the modules
ask for has a text, and every text is asked for.

### Variables and memory

`games/empire6/variables.txt` lists the game's variables:

| Variable | Purpose |
|---|---|
| `la` | land |
| `pn` | money |
| `gr` | grain |
| `sf` | serfs |
| `wa` | soldiers |
| `nb` | nobles |
| `tr` | tax rate |
| `f%(1-6)` | the buildings |
| `yc` | ships |
| `i8` | colonies |
| `z9` | training |

Table: Existing Player Data from v5.1

| Variable | Purpose |
|---|---|
| `hs` | horses |
| `tb` | timber |
| `sp` | spices |
| `cn` | cannons |
| `fo` | forts |
| `ix` | islands (field 22: found on a colony voyage; the island trip and harvest need one) |

Table: Added in the Image 128 port

New code uses names ending in 9 (`k9`, `c9$`...), which the game doesn't, and `tt$()`, Image's scratch
array.

> This is quite likely going to be converted over to Image 3.0 structs.

`db` is debug mode (`if db then ...`).

`emp6mem` (`$0a6e`, 2670-2686, `asm/equates.asm`) keeps what lasts
across a call: +0 the turns played, +1 the ruler they're for, +2 how many
rulers they've attacked, +3 on their numbers (up to 14, `emp6max`). On
the C64 this was the cassette buffer (899-915); on the 128 899-901 are
CHRGET's, so it moved.

### Variables by module and routine

<!-- empvars begin -->
This is generated by `tools/empvars.py` (`--write` puts it here): don't
edit it by hand. For each module, its routines (where it's entered from
outside: a label something reaches with GOSUB, a `sub.` name, a line of
`i.empire`'s the modules jump to, a label jumped to from elsewhere, or the
module's start; a label only its own routine jumps to, a loop's, is part of
it) and the variables each **sets** and **reads**, as
BASIC sees them (a variable both set and read is listed under **sets**
only): two characters and the type (`a$`, `f%`, `tt$()` an
array). A variable set by an `&` call or a GOSUB into `im` (`a$` from
`&,2,2`, `an$` and `tr%` from an input) shows only as read. Use it to pick
a free name (no `?9` is free in every module: `i_emp.royal` uses most) and
to see what a routine leaves changed for its caller.

#### `i.empire`

57 routines, 109 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `sub.load_lmp` | `n8$` `x9` | `a$` `g3` `lk%` |
| `lmp_load` | `a$` | `n8$` |
| `sub.comma_value` | `l` `z$` | `j` `x` |
| `sub.str_to_int` | `an` | `an$` |
| `sub.any_key` | - | `tr%` |
| `sub.open_playerlog` | `a$` `dr` | - |
| `sub.save_your_stats` | `w$` `x` `x9` | `cn` `f%()` `fo` `g3` `gr` `hs` `i8` `ix` `la` `na$` `nb` `pn` `r$` `sf` `sp` `tb` `tr` `wa` `yc` `z9` |
| `sub.load_your_stats` | `cn` `f%()` `fo` `g3` `gr` `hs` `i8` `ix` `la` `nb` `pn` `sf` `sp` `tb` `tr` `wa` `x` `x9` `yc` `z$` `z9` | `a$` |
| `quit_game` | `ap` `lp` | - |
| `sub.other_rulers` | `j` `sh` `x` | - |
| `_58` | `an` `b$` `n$` `x` `x%` | `na$` |
| `_64` | `x` | `rc` `sh` |
| `sub.rank` | `d2$` | `tz` |
| `sub.rank_2` | `d2$` `tz` | - |
| `_484` | `d2$` `tz` | - |
| `_486` | `d2$` `tz` | `la` `ln` |
| `sub.request_your_status` | - | `an$` |
| `sub.your_status` | `a%` `c9$` `f9$` `i9` `k9` `l9$` `u9$` `x` | `cn` `f%()` `fo` `g3` `gr` `hs` `i8` `ix` `la` `nb` `pn` `sf` `sp` `tb` `tr` `wa` `yc` `z9` |
| `status_show` | `c9` `h9$` `i9` `r9` `w9` | `k9` `ll%` `tt$()` |
| `sub.status_item` | `f9$` `k9` `tt$()` `u9$` | `c9$` `l9$` `v9$` `x` |
| `sub.tourney` | `a$` `tw` | - |
| `sub.royal` | `a$` `tw` | - |
| `sub.log_event` | `a$` `b$` | `d1$` `e%` `tt$` |
| `sub.read_config` | `a$` `dr` `en` `ln` `mp` `nn` | - |
| `init` | `a` `bn` `cm$` `db` `e9` `g3` `ix` `k$` `l$` `ty` `z9` | `a%` `co%` `dl()` `e0()` `ei()` `il()` `ll%` `x` `xd$()` `zz` |
| `_startup` | `a$` | `tr%` `tw` |
| `start_turn` | `a$` `j` `tw` | `tr%` |
| `_351` | - | `a` `yc` |
| `_352` | `a$` | `tr%` |
| `_353` | `a$` | `tr%` `tw` |
| `sub.title` | `d2$` | `tz` |
| `_412` | `d2$` `tz` | - |
| `_414` | `d2$` `tz` | - |
| `_416` | `d2$` `tz` | `la` `ln` |
| `_422` | `a$` `g3` `gm` `x` | - |
| `_700` | `a$` `b$` `bn` `dr` | `d1$` `e%` `la` `ln` `mp` `na$` |
| `sub.plural` | `a$` `hv$` `pw` `vb$` `vs$` | `pz` |
| `sub.count_noun` | `pz` | `a$` `x` |
| `sub.island_load` | `i9` `il$` `il()` `x` `x9` | `a$` `g3` `na$` |
| `sub.island_save` | `i9` `w$` `x` `x9` | `g3` `il$` `il()` `r$` |
| `sub.island_trip` | `a$` | `a` `ix` `tr%` `yc` |
| `sub.island_raid` | `h7` `j7` `l7` | `an$` `db` `ei$` `ei()` |
| `raid_found` | `a$` `c7()` `cn` `dl()` `ei()` `h7` `i9` `j9` `l7` `nm$` `o7` `tt$` `v7` `w7` `x` `x9` `z7` | `an$` `db` `e0()` `ei$` `j7` `n7$()` `na$` `tr%` |
| `randall_isle` | `ei$` `ei()` `h7` `i9` `j7` | - |
| `raid_read` | `e0()` `ei$` `ei()` `i9` `x` | `a$` `g3` `j7` |
| `status_island` | `a$` `c9$` `f9$` `i9` `k9` `l9$` `u9$` `x` | `c9` `d9` `il()` `ix` `n8$` |
| `sub.ruler_change` | `dl()` `i9` `j8` `k9$` `w$` `x` `x8$` | `a$` `a9$` `ap` `e0()` `j7` `na$` `nm$` `r$` `x9` |
| `court_read` | `a9$` `ap` `k9$` `n9$` `x` | `a$` `j8` |
| `sub.at_play` | `a8` `ap` `j8` `k9$` `w$` `x` | `d1$` `g3` `n9$` `na$` `r$` |
| `sub.dispatch` | `cn` `d9` `dl()` `f%()` `fo` `gr` `hs` `i8` `i9` `il()` `j8` `la` `nb` `pn` `sf` `sp` `tb` `w$` `wa` `x` `yc` | `a$` `a9$` `ap` `g3` `na$` `r$` `x9` |
| `dispatch_show` | `i9` `x` | `dl()` `k9$` `x9` |
| `stat_noun` | `a$` `c8` `c8$` `j8` | `i9` |
| `sub.no_negatives` | `cn` `f%()` `fo` `gr` `hs` `i8` `i9` `la` `nb` `pn` `sf` `sp` `tb` `wa` `yc` | - |
| `sub.who_plays` | `ap` `j8` `lp` `n9$` `x` `x9` `z8$` | `a$` `g3` |
| `court_mark` | `j8` `x` | `a$` |
| `sub.show_text` | `a$` `dr` `l9` `lp` | `e%` `rc` `tr%` |
| `sub.help` | `a$` | `e%` |

#### `i/emp.colony`

30 routines, 44 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `msg.colony` | `a$` `pz` `z$` | `i8` `vs$` |
| `colony_start` | `in$()` `lp` `x8` | - |
| `_25` | `a$` `a%` `in` `x` | `an$` `tr%` |
| `_40` | `a$` `bn` `x` `y7` | `an$` `in` `in$()` `tr%` |
| `max_grain` | `y7` | `gr` `yg` |
| `max_serfs` | `y7` | `i8` `sf` `yc` `ys` |
| `max_nobles` | `y7` | `nb` |
| `max_navigators` | `y7` | `pn` |
| `_79` | `a$` `x` `y7` | `bn` `gr` `yg` |
| `_85` | `a$` `lp` `sf` `x` `ys` | `bn` `i8` `yc` |
| `_91` | `a$` `nb` `x` `yw` | `bn` |
| `_95` | `a$` `pn` `x` `x8` | `bn` |
| `_101` | `a$` `gr` `x` `yg` | `bn` |
| `_107` | `za` | - |
| `colony_110` | `a$` `ar` `bl` `ga` `gp` `i8` `lp` `pq` `pz` `x` `x8` `y7` `yc` `ye` `yg` `ys` `yw` | `an$` `e5` `tr%` `vs$` |
| `_313` | `a$` `lp` `pz` `y7` | `vb$` `vs$` `yc` `yw` |
| `colony_328` | `y7` | `yc` |
| `_331` | `a$` `pz` `y7` | `vs$` `x8` `yc` |
| `_343` | `lp` | - |
| `colony_351` | `a$` `lp` `pz` `y7` | `vs$` `yc` `yw` |
| `lose_ships` | `a$` `x` `yc` `ye` | `y7` `za` |
| `_387` | `a$` `bl` `ce` `ga` `gr` `im` `lp` `nb` `pn` `pz` `x` `y$` `y7` `ye` `yw` `z$` `za` | `an$` `tr%` `vs$` `yc` |
| `_477` | `a$` `x` `y7` `ye` | `bl` |
| `_459` | `a$` `bl` `lp` `x` | `yc` `ye` |
| `_489` | `bl` | - |
| `sub.colony_stats` | `a$` `x` `z$` | `g3` `i8` `im` `na$` `pn` `tr` `x8` `yc` `ye` `yg` `ys` `yw` |
| `_522` | `a$` `lp` `pz` `x` `yg` | `an$` `ar` `i8` `tr%` `yc` |
| `sub.ship_menu` | `x` | `x8` `yg` `ys` `yw` |
| `_998` | `gr` `sf` `x8` `ye` `yg` `ys` | - |
| `island_find` | `a$` `il()` `ix` `lp` `tt$` `x` `y8` | `a` `db` `na$` `yc` |

#### `i/emp.combat`

33 routines, 82 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `sub.total_acres` | `lp` `x` | `la` |
| `combat_start` | `a` `a$` `bn` `e0()` `e1` `e2` `e3` `e4` `e5` `e6` `e7` `e8` `eb` `ec` `ef` `eg` `eh` `en` `en$` `eo` `ep` `es` `et` `ew` `ez` `g1` `i` `la` `lp` `og` `x` | `an$` `g3` `tr%` |
| `_34` | `nj` `sd` | `af` `wa` |
| `_36` | `a$` `cm` `ez` `f%()` `ff` `la` `lp` `lt` `sd` `x` | `an$` `en$` `ew` `tr%` `wa` |
| `_60` | `a` `a2` `b2` `ff` `h9` `kc` `pv` `sq` `sr` | `ae` `an$` `db` `ew` `wa` |
| `_76` | `a` `ed` `h9` `kc` `wz` | `ew` `f9` `hs` `og` `rc` `sh` `wa` `z9` |
| `step_lost` | `a2` `b2` `ew` `pv` `wa` | `kc` `sr` |
| `combat_90` | `a2` `b2` `bn` `ew` `lt` `x` `z9` | `ez` `kc` `wa` |
| `_98` | `bn` `ew` `lp` `x` | `en` `lt` `wa` |
| `_100` | `ez` `la` | `lt` `pv` |
| `_102` | `a$` `ew` `w$` `x` | `en$` `ez` `r$` |
| `_106` | `bn` `lp` `lt` `z9` | `en$` `ew` `sr` |
| `combat_110` | `e1` `en` `ew` `sl` `x` | `ae` `h9` `wa` |
| `_120` | `a$` `x` | `sl` |
| `_122` | `wa` | `sl` |
| `_124` | `a$` | - |
| `_144` | `en` `nb` `sl` `x` | `ae` `h9` `la` `wa` |
| `combat_156` | `a$` `lp` `sl` `x` | `f9` `wa` |
| `guards` | `h9` | `an$` `db` `ew` `f9` `wa` `x` |
| `_160` | `ae` `f9` `wa` | `eo` |
| `combat_164` | `w$` | `e1` `e2` `e3` `e4` `e5` `e6` `e7` `e8` `eb` `ec` `ef` `eg` `eh` `en` `en$` `eo` `ep` `es` `et` `ew` `ez` `og` `r$` |
| `_170` | `dl()` `f%()` `gr` `j7` `lp` `nm$` `pn` `sf` `x` `x9` | `e0()` `e1` `e2` `e3` `e4` `e5` `e6` `e7` `e8` `eb` `ec` `ef` `eg` `eh` `en` `en$` `eo` `ep` `es` `ew` `ez` `g1` `z8` |
| `_182` | `tt$` `x` | `d2$` `en$` `ez` `ff` `na$` `pv` |
| `_468` | `tt$` | `d2$` `en$` `na$` `nj` `sd` |
| `_600` | `a$` `ep` `pn` `tt$` `x` | `an` `an$` `en$` `na$` `tr%` |
| `_610` | `e7` `ew` `k9` `pv` `s9` `t9` `wa` `x` `yc` | `a` `cn` `ec` `f9` `rc` `sh` |
| `_625` | `e1` `e2` `e3` `e4` `e5` `e7` `eb` `ec` `ef` `eh` `en` `en$` `eo` `es` `ew` `ez` `lp` `og` `z8` | `wa` `yc` |
| `combat_700` | `x` | `ew` `wa` |
| `_705` | `e2` `e3` `e4` `e5` `ef` `f%()` `j` `la` `sf` `x` | - |
| `volleys` | `a$` `ew` `lp` `wa` `x` `y9` | `cn` `ec` `f9` `vs$` |
| `lose_cannons` | `a$` `cn` `ec` `lp` `x` | - |
| `win_cannons` | `a$` `cn` `ec` `lp` `x` | `ez` |
| `retreat` | `a$` `ew` `lp` `pv` `wa` `x` `z9` | - |

#### `i/emp.endturn`

5 routines, 52 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `(start)` | `lp` `p2` `p3` `p4` `p5` `pn` `py` `tg` `w$` `xx` | `f%()` `ff` `gr` `la` `nb` `r$` `sf` `tr` `wa` |
| `_500` | `lp` `pn` `pt` `x` | `f%()` `ff` `p2` `p3` `p4` `p5` `py` `tg` `tr` `wa` `xx` |
| `_298` | `a` `a$` `b` `i1` `i2` `i3` `i4` `i5` `i6` `j` `lp` `p` `pn` `pz` `tt$` `ty` `tz` `wa` `x` | `an$` `d2$` `f%()` `la` `ln` `mp` `na$` `nb` `sf` `tr%` |
| `_284` | `i1$` `lp` `tw` `x` `z8` | `a` `a$` `e9` `tr%` |
| `_320` | `a` `a$` `a%` `f%()` `la` `lp` `nb` `pn` `pz` `wa` `wb` `x` | `e6` `hv$` `py` `vb$` `vs$` |

#### `i/emp.island`

49 routines, 33 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `ask` | `q7` | `an$` `tr%` |
| `island_start` | `a$` `c7()` `d7` `i7` `lp` `n7$()` `q7` `r7` `x` `yc` | `an$` |
| `manifest` | `a$` `n7` `x` | `an$` `c7()` `d7` `i7` `m7` `n7$()` `q7` |
| `load_ask` | `a$` `c7()` `r7` `x` | `an$` `d7` `i7` `m7` `n7` `n7$()` `q7` `u7` |
| `item` | `m7` | `a7` `d7` `n7` `r7` `u7` |
| `item1` | `a7` `i7` `u7` | `gr` |
| `item2` | `a7` `i7` `u7` | `sf` |
| `item3` | `a7` `i7` `u7` | `nb` `wa` |
| `item4` | `a7` `i7` `u7` | `pn` |
| `item5` | `a7` `i7` `u7` | `pn` |
| `item6` | `a7` `i7` `u7` | `il()` |
| `item7` | `a7` `i7` `u7` | `il()` |
| `item8` | `a7` `i7` `u7` | `c7()` `il()` |
| `item9` | `a7` `i7` `u7` | `il()` |
| `item10` | `a7` `i7` `u7` | `il()` |
| `take1` | `gr` | `q7` |
| `take2` | `sf` | `q7` |
| `take3` | `c7()` `nb` `wa` | `q7` |
| `take4` | `pn` | `q7` |
| `take6` | `il()` | `q7` |
| `take7` | `il()` | `q7` |
| `take8` | `il()` | `q7` |
| `take9` | `il()` | `q7` |
| `take10` | `il()` | `q7` |
| `help1` | `a$` | - |
| `help2` | `a$` | - |
| `sail_out` | `a$` `c7()` `i7` `il()` `m7` `n7$()` `t7` `x` | `an$` `q7` |
| `how_many` | `a$` `q7` `x` | `an$` `m7` |
| `feed` | `a$` `il()` `t7` `x` | `q7` |
| `feed_ask` | `a$` `il()` `q7` `x` | `an$` `t7` |
| `load_home` | `d7` `r7` | `c7()` |
| `sail_home` | `c7()` `gr` `hs` `il()` `nb` `sf` `sp` `wa` `yc` | - |
| `market` | `a$` `b7` `c7()` `g7` `il()` `m7` `pn` `t7` `x` | `an$` `db` `n7$()` `q7` |
| `hazard` | `a$` `h7` `i7` `k7()` `t7` `x` | `an$` `c7()` `db` `n7$()` |
| `pirates` | `a$` `c7()` `h7` `k7()` `t7` `x` | `an$` `db` |
| `storm` | `c7()` `k7()` | - |
| `off_course` | `c7()` `k7()` | - |
| `mutiny` | `c7()` `h7` `k7()` `t7` | `an$` `db` |
| `discover` | `a$` `b7` `h7` `tt$` | `an$` `c7()` `db` `na$` |
| `isle1` | `pn` `tt$` | - |
| `isle3` | `cn` `nb` `sf` `tt$` `wa` | - |
| `isle5` | `hs` `il()` `tt$` | - |
| `wreck1` | `nb` `sf` `tt$` `wa` | - |
| `wreck3` | `il()` `tt$` | - |
| `wreck5` | `il()` `tt$` | - |
| `wreck6` | `nb` `pn` `tt$` `wa` | - |
| `damage` | `a$` `c7()` `i7` `k7()` `tt$` `x` | `n7$()` |
| `lose_some` | `c7()` `i7` `k7()` `t7` | - |
| `lose_all` | `c7()` `i7` `k7()` | - |

#### `i/emp.maint`

3 routines, 30 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `sub.check_for_duplicate` | `ok` `x` | `a$` `g3` `nn$` `xd$()` |
| `sub.empty_record` | `w$` `x` | `r$` |
| `start` | `a` `a$` `a%` `dr` `en$` `g3` `i` `im` `j` `kk` `l9$` `ln$` `mp$` `n` `n$` `nn$` `ok` `p$` `s` `tt$()` `w$` `x` `x%` `xd$()` | `an` `an$` `e%` `r$` `tr%` `z$` |

#### `i/emp.quests`

1 routines, 29 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `(start)` | `a` `a$` `cn` `f%()` `fo` `gr` `hs` `im` `j` `la` `lp` `n` `nb` `pn` `qx` `s` `sf` `sp` `tb` `tt$` `tt$()` `x` `yc` `ye` `zr` | `an$` `db` `na$` `tr%` |

#### `i/emp.royal`

14 routines, 61 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `(start)` | `a$` `a8` `b9` `d8` `d9` `h9` `k8` `l8` `lp` `n9$` `o8` `o9$` `p9` `pn` `q9` `r9` `s8` `s9` `tt$` `tt$()` `w8` `w9` `w9$` `x` `y8` | `a` `an$` `d1$` `g9` `hs` `na$` `nb` `sf` `tr%` |
| `joust` | `a$` `a9` `c9` `f9` `g8` `g9` `i9` `j9` `k9` `l9` `lp` `m8` `nb` `o9` `p8` `r8` `r9` `s9` `u9` `v9` `x9` `y9` | `an$` `b8` `b9` `d9` `h8` `h9` `o9$` `q9` `tr%` `u8` `w9$` `z$` |
| `hit` | `a` `b8` `h8` `u8` `x` | `f9` `l9` `m8` `p8` `u9` `v9` |
| `aim` | `z$` | `v9` |
| `stake_text` | - | `w8` |
| `stake_apply` | - | `w8` |
| `sa1` | `la` | `l8` |
| `sa2` | `pn` | `l8` |
| `sa3` | `nb` | `l8` |
| `sa4` | `gr` | `l8` |
| `sa5` | `f%()` | `l8` |
| `sa6` | `tb` | `l8` |
| `sub.champ_read` | `a$` `dr` `o9$` `r9` `s9` `w9` `x` | `g3` |
| `sub.champ_write` | `a$` `dr` `x` | `g3` `o9$` `r$` `r9` `s9` `w9` |

#### `i/emp.startturn`

3 routines, 26 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `sub.main_menu` | - | `e9` |
| `which_joust` | `a$` `lp` `tw` | `an$` |
| `begin` | `a$` `dr` `ff` `i1` `i2` `i3` `i4` `i5` `i6` `lp` `tw` `ty` `tz` `vg` `z8` | `a` `an$` `e9` `f%()` `g3` `la` `ln` `mp` `nb` `sf` `tr%` |

#### `i/emp.startup`

1 routines, 32 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `(start)` | `a` `a$` `a%` `ap` `b$` `b%` `c$` `d$` `dr` `f$` `g$` `g3` `ix` `lp` `m$` `s` `sh` `tw` `w$` `x` `z$` `z8` | `an$` `d1$` `e%` `e9` `ld$` `ll%` `na$` `r$` `rc` `tr%` |

#### `i/emp.tourney`

1 routines, 14 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `(start)` | `a$` `f%()` `gr` `la` `lp` `nb` `pn` `tb` `v9$` `x` `z$` | `hs` `sf` `tr%` |

#### `i/emp.town`

26 routines, 35 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `(start)` | `kk` | `em` |
| `_2` | `a$` | `an$` `ln` `tr%` |
| `_8` | `wz` `z8` | - |
| `sub.inventory` | `a$` | `a%` |
| `sub.show_number` | - | `a%` |
| `sub.buy` | - | `a%` |
| `sub.sell` | `a$` `an$` | `a%` `an` `tr%` |
| `_26` | `a%` `b$` `b%` `f%()` `pn` `s2` `s3` `s4` `wb` `x` | `an` `an$` |
| `_76` | `a$` `tr` `x` | `an$` `tr%` |
| `_84` | - | `la` `pn` |
| `_88` | `a` `a$` `a%` `b` `og` `pn` `sf` `x` | `an$` `tr%` |
| `_106` | `lp` `pl` `pn` `sf` | `a` `la` |
| `sub.town_menu` | - | `ln` |
| `_142` | `a$` `a%` `lp` `pn` `sf` `ss` `wb` `x` | `an$` `la` |
| `_154` | - | `a` |
| `_160` | `lp` | - |
| `_164` | `lp` | - |
| `_170` | - | `pn` |
| `_174` | `lp` | `a` |
| `_186` | `lp` | - |
| `_190` | `a%` `f%()` `lp` `pn` `s1` `wb` `x` | `an$` |
| `_258` | `kk` `la` `lp` `nb` `sf` `wa` `wb` `x` | `a` |
| `_270` | `a$` `la` `sf` `wa` `wb` `x` | `a` `nb` |
| `_400` | `a$` `lp` `pn` `sf` `wb` `wz` `x` | `an$` `tr%` |
| `_420` | `lp` `pn` `wb` `x` `z9` | `a` |
| `_500` | `a$` `an` `cr` `j` `pn` `x` | `an$` `mp` `tr%` |

#### `i/emp.trading`

17 routines, 57 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `sub.so_many_bushels` | `a$` `x` | `gr` |
| `sub.price_adjust` | `b$` `in()` | `f%()` |
| `begin` | `a` `a$` `a%` `ad` `af` `an$` `ar` `bb` `bg` `dn` `dq` `f%()` `ff` `ga` `gd` `gp` `gr` `il()` `j` `la` `lp` `m9` `nb` `pd` `pi` `pl` `pn` `pq` `pz` `s9$` `sf` `sl` `sq` `tp` `tt$` `wa` `wb` `wc` `x` `z$` | `an` `d1$` `d2$` `ix` `n9` `na$` `tr` `tr%` `vb$` |
| `_272` | `a$` | `an$` `tr%` |
| `_274` | `a$` | `an$` `tr%` |
| `_276` | `a$` `lp` | `an$` |
| `_278` | `a` | - |
| `_280` | `a%` `in$()` `in()` `lp` `pn` | `tr` |
| `_296` | `a$` `bn` `f%()` `in` `lp` `nb` `sf` `tc` `wa` `x` `yc` | `an` `an$` `in$()` `in()` `pn` `tr%` |
| `_350` | `pn` | `tc` |
| `can_buy` | `a$` | - |
| `can_buy_any` | `x` | `a$` |
| `foundries` | `a$` `x` | `f%()` |
| `shipyards` | `a$` `x` | `f%()` |
| `_388` | `a$` `pz` `x` | `sf` `vb$` `wa` |
| `sub.invest_menu` | - | `b$` |
| `sub.hemisphere` | `a$` `b$` `m9` `n9` `s9` `x` | - |

<!-- empvars end -->

### Combat

Attacking another ruler (`i/emp.combat`, "Battle command" 1, Attack
Army) is a run of steps, `{:_76}` to `{:combat_90}`. Each step one side
wins and the other loses soldiers. Your side is `wa` (soldiers) and `z9`
(training); the enemy's is `ew` and `og`.

**The volleys.** Before the first step each side's cannons (`cn`, `ec`)
fire (`{:volleys}`): 1 to 3 soldiers a cannon, a fifth of the army they
fire at, at most. Each enemy fort (`eo`, in `f9`, 10 counted at most)
adds a tenth to the enemy's fire and shelters their army from yours.

**A step.** Each side rolls, and the higher roll wins:

```
you:   rnd(1)*(wa+h9)*.08 + rnd(1)*(300+z9*5)
enemy: rnd(1)*ew*.08 + rnd(1)*(300+og*5+f9*3)
```

`h9` is your horsemen: each horse (`hs`) counts as a soldier more, up to
half the army. Horses help the attacker only, forts the defender only.

The army counts for .08 a soldier and training for 5 a point; the 300
keeps small armies in the fight. The loser loses `kc` soldiers: 1, plus
1 for each full 100 in the smaller army (12/08/2026: before, always 1,
and 500 against 500 took about 970 steps). Every fifth step prints a
row of the "Your Army / Enemy Army" table (`{:combat_700}`).

**The rout.** `a2` and `b2` count each side's steps lost in a row,
starting at 20; a side's counter goes down 1 for each step it loses and
back to 20 when it wins one. A side whose counter reaches 0 breaks:

- **Your army routs** (`a2` 0): it's gone (`wa` 0), the enemy "resists"
  (`pv` 1), and some of the enemy's fallen come back: `ew` goes up by a
  random part of what it lost (`sr`, its size at the start). You still
  seize land as you fall back (`{:_106}`): 100 acres, plus up to 4 times
  the enemy's losses (Lord Randall's: 10), and lose 1 training (not
  below −25).
- **The enemy routs** (`b2` 0): you win as if their army were gone. If
  your remaining soldiers outnumber a roll up to their acres
  (`wa>fn r(ez)`), you take *all* their land ("You conquered his
  land!"); otherwise you capture part of it, about 70% of your remaining
  soldiers plus 200 to 700 acres, and gain 1 training (up to 100).

Running out of soldiers (`wa` or `ew` 0) ends the battle the same way:
the code after the loop doesn't know which it was. So the rout is a way to end early, by bad luck or a
mismatch: with even odds 20 lost steps in a row is about 1 in a
million, but a better-trained or bigger army makes it likely.

**Counted in steps, not soldiers.** With `kc` above 1, the rout still
counts steps. Counting soldiers (`a2=a2-kc`) broke a 500 army after 4
lost steps, and nearly every battle ended in a rout. In a simulation
(3,000 battles each; `og` 0):

| Battle | Before (1 a step) | Steps (now) | Soldiers |
|---|---|---|---|
| 500 vs 500 | win 49%, lose 51%, 970 steps | win 51%, lose 49%, 440 steps | 99% routs, 19 steps |
| 500 vs 300 | win 100%, 570 steps | win 100%, 345 steps | 47% routs, 200 steps |
| 2,000 vs 1,000 | win 92%, enemy routs 8%, 1,520 steps | win 97%, enemy routs 3%, 440 steps | all routs, 3 steps |
| 500 vs 500, `z9` 50 | win 66%, enemy routs 34%, 570 steps | win 83%, enemy routs 18%, 280 steps | 97% enemy routs, 9 steps |
| 5,000 vs 5,000 | win 49%, lose 49%, routs 2%, 9,630 steps | win 47%, lose 47%, routs 6%, 730 steps | all routs, 1 step |

Outcomes stay about the same; routs come somewhat less often in mid-size
battles, since there are fewer steps to lose 20 of in a row.

**What the stats are worth.** Your chance of winning 500 against 500 with
no training, in a simulation (2,000 battles each):

| You have | They have | You win |
|---|---|---|
| nothing | nothing | 50% |
| 10 cannons | nothing | 65% |
| 30 cannons | nothing | 88% |
| 50 horses | nothing | 58% |
| 250 horses | nothing | 72% |
| nothing | 10 cannons | 37% |
| nothing | 3 forts | 30% |
| nothing | 3 forts, 12 cannons | 12% |
| 100 horses, 20 cannons | 3 forts, 12 cannons | 45% |

They decide less in a mismatch: 500 against 300 behind 3 forts and 12
cannons still wins nearly always.

**The naval battle** (`{:_610}`), first, when both sides have ships. Each
round one side loses ships, and your chance of winning it is 14 to 94 in
100, by your share of the two strengths (54 when they're even):

```
s9 = yc + (cn/3, at most yc)
t9 = (e7 + (ec/3, at most e7)) * (1+f9*.05)
chance = 14 + 80*s9/(s9+t9)
```

The loser loses `k9` ships: 1, plus 1 for each full 25 in the smaller
fleet. In a simulation, 10 ships against 10 win 63% (each round's small
edge adds up), 86% with 10 cannons, and 28% against 10 cannons and 3
forts; 3 against 5 win 18%.

**Dbg.** With the lightbar's `Dbg` on, the land battle asks who wins it:
1 you, 2 them, Return to fight it out. Attack Palace and Attack Nobles ask
about the guards: 0 beaten, 1 they stop you, Return to leave it to chance.

**Palaces and nobles** (commands 2 and 3, `{:guards}`). The guards stop you
when their roll is higher:

```
you:   rnd(1)*wa
them:  rnd(1)*ew*x*(1+f9*.1)
```

`x` is 3 at a palace and 1.7 for a noble. Each fort makes the guards a
tenth stronger, up to 10 forts. Your chance, in a simulation:

| Your army | Attack | No forts | 3 forts | 10 forts |
|---|---|---|---|---|
| the same size | palace | 17% | 13% | 8% |
| the same size | noble | 30% | 23% | 15% |
| twice theirs | palace | 33% | 26% | 17% |
| twice theirs | noble | 58% | 45% | 30% |

**Retreat.** A key that stops output (`sh` or `rc`, as Space does in the rulers list) during the battle asks
"Retreat from battle?", on land or at sea. Yes (`{:retreat}`, `pv` 2)
costs 10 to 25% of the soldiers left, 1 training, and some cannons. Both
rulers' losses are saved, and "FLED" goes in the news.

**Cannons change hands.** Beaten or fled, you leave up to half your
cannons to the enemy (`{:lose_cannons}`). Victorious, you take up to half
of theirs, or all of them with all their land (`{:win_cannons}`).

**After the battle.** A win (`{:_98}`) refills the enemy's army from its
nobles, 10 to 20 a noble, and may turn up buildings and serfs on the new
land (`{:_705}`). The changes go to the enemy's record, or to their
dispatch if they're at play at another station (`{:sub.ruler_change}`,
3300; "News from the front!" when they next load a module).

### Output

Text goes out with `&` (MCI, word wrap with `lp=1`, symbols as the quoter
tokens: CLAUDE.md); numbers with `{:sub.comma_value}`, or `print using`
caught with `&,15,9` (PRINT_USING.md) when they line up in columns.

### Counts and plurals

Two shared subroutines in `i.empire` choose between a noun's singular
and plural, and the verbs that go with it: `{:sub.plural}` (3200) and
`{:sub.count_noun}` (3210). From a module: `gosub {$33}200` and
`gosub {$33}210`.

**The noun in `a$`.** Give the singular alone when the plural adds an
s (`"mill"`, `"soldier"`), or both with a slash when it doesn't
(`"foundry/foundries"`, `"colony/colonies"`). Several words work the
same way: `"ton of timber/tons of timber"`. `a$` comes back changed, so
set it before each call.

**Printing a count and its noun.** `{:sub.count_noun}` prints `x` with
commas (`{:sub.comma_value}`), a space, and the noun:

```
x=4:a$="foundry/foundries":gosub {$33}210        : 4 foundries
x=1:a$="bushel":gosub {$33}210                   : 1 bushel
x=gr:a$="bushel":gosub {$33}210:&"!"             : 12,345 bushels!
```

It sets `pz` to `x`, and leaves `a$`, `vb$`, `vs$` and `hv$` as
`{:sub.plural}` does, so the rest of the sentence can agree. It uses
`{:sub.comma_value}`'s variables (`z$ l`), so don't keep anything
in those; `j=1` right-justifies the number.

**Just the words.** When the count is printed some other way (`{pound}%a`
in the text, or not at all), set `pz` to the count and call
`{:sub.plural}`:

```
pz=a%:a$="foundry/foundries":gosub {$33}200
&"{pound}%a "+a$+" "+vb$+" destroyed!"            : 3 foundries are destroyed!
pz=a:a$="soldier":gosub {$33}200
&"{pound}!a "+a$+" desert"+vs$+" your army."      : 1 soldier deserts your army.
```

| Out | `pz`=1 | Otherwise |
|---|---|---|
| `a$` | the singular | the plural |
| `vb$` | `is` | `are` |
| `vs$` | `s` (`desert`+`vs$`: deserts) | empty (desert) |
| `hv$` | `has` | `have` |

Only 1 is singular: 0 is "0 ships" and so is −1 (as English has it). For
a count that may be negative, as a dispatch's changes are, pass
`abs()` and print the sign yourself (`{:dispatch_show}`). `{:sub.plural}`
uses `pw` (where the slash is, with BASIC 7.0's `instr`).

**A noun for each field.** `{:stat_noun}` gives the noun of a ruler's
field `i9` (1-21, the player log's order: 1 acre, 2 soldier, ... 21
fort) in `a$`, ready for `{:sub.count_noun}`. "News from the front!"
uses it.

### Testing

In x128, a configured system with Empire on it: `build/empire-test.d81`
(not in git; `build/empire-test-before-1124.d81` is its copy before the
11/24 update). Write a built module onto it with c1541 (`-delete` then
`-write`, `i_emp.x.prg` as `i/emp.x`), boot, and run Empire (`R`, 3,
`empire`). DEBUG_TECHNIQUES.md has the x128 tools.

## Plans

Empire's TODO items, by category. Each is an entry in the `TODO` file,
with the details: what the game does today, how it could work, and what
it needs (most need room in the player record: the islands entry).

### Multiplayer and diplomacy

- **A multiplexed Lt. Kernal**: callers on several stations playing at
  once, sharing the player file safely, with things that happen between
  them as they play; the sysop can join in
- **Across the network**: rulers on different BBSes over NetMail,
  store-and-forward: expeditions, alliances, caravans, envoys and spies,
  network news, a networked wall, rankings, network-wide events
- **Alliances and treaties**: pacts against attack, or a shared defence,
  signed by diplomats; breaking one has a cost
- **Mail between rulers**: offers, threats and treaty proposals, with
  Accept or Refuse at the next turn
- **Tribute and vassals**: a beaten ruler pays a share of taxes instead of
  losing land, until they buy their freedom
- **Houses**: two or three teams with a shared treasury and a house rank
- **Bounties**: BBS credits posted on a ruler's head
- **A tournament ladder**: jousts between players, standings on the wall
- **A market between players**: sell orders that wait for a buyer
- **Utopia's Auction between players**: serfs auctioned between rulers

### War and intrigue

- **Use the new stats**: timber for building, spices for trade and
  content serfs, raids on a store (cannons, forts and horses count in
  battle: Combat)
- **Sieges**: an attack on a fortified ruler takes several turns; relief
  or surrender
- **Siege planning**: the castle's map in Commodore color graphics,
  trebuchets, mines and more
- **Spies and sabotage**: see another ruler's stats, burn a mill, poison
  grain; scrying with a seer in the Town
- **Barbarian invasions**: a horde that every ruler helps to beat
- **The royal treasury vault, and heists**: gold kept safe in levels of
  vault; heists against it, and by the ruler from a Town tavern

### The land: economy and food

- **Crops and farmers**: wheat, rye, barley, oats and more, planted by
  acre, each with its weather; farmers as a stat
- **Markets with goods**: cloth, salt, iron and the crops, not only money
- **A royal hunt**: meat as food in lean years, salted with spices; the
  forest's game, poachers
- **A royal fishing fleet**: boats and fishermen, fish as food and trade,
  storms and pirates
- **Islands, as in Empire II**: a second holding with mirrored stats (a
  second record per ruler), sailing, exploring with Empire II's island
  stories. Islands are a stat now (12/08/2026), found on a colony voyage
- **A navigable sea map**: made at each reset, the colonies and islands on
  a grid of sea, sailed square by square

### The court

- **Honor**: a stat that rises and falls with the ruler's deeds, and the
  royal granary, opened (or not) to the starving in a drought
- **Gender, courtship and marriage**: titles by gender, courtship points,
  a dowry, a marriage that joins two realms
- **Suitors**: the game's own nobles to court, free, courted, married or
  widowed (`games/empire6/suitors.md`)
- **A court wizard**: spells for a fee, which can fail or backfire
- **A court jester**: a joke each turn; gossip about other rulers
  (`games/empire6/jester.md`)
- **Festivals and banquets**: the people's mood, guests and courtship
- **A royal tournament with jousting**: begun (11/24/2026: the champion,
  the purse, the wager, a bracket of four, passes with choices of aim and
  riding); still to come: proclaiming it ahead, archery and the melee,
  invited rulers' champions, the jester and suitors at the lists

### The game

- **Seasons and a winner**: a season ends after some weeks or with an
  Emperor; the Hall of Fame and a reset

### The program

- **Your Status in a module of its own** (`sub.your status`), when a
  ruler takes two records

## Appendix: Centipede to Image

Empire II ("Empire Deluxe") is a Centipede 128 BBS game: `mdl.emp.delx.txt`
(the loader) and `mdl.emp.delx1.txt`-`mdl.emp.delx3.txt` (the game, lines
40000-63999), listed in `games/empire6/`. This appendix maps what those
modules call in Centipede onto Image 128 (sections 1-5), Empire II's stats
and quests onto Empire 6's (6-7), and its features onto Empire 6's modules
(8): the table used to bring Empire II's features into Empire 6.

### Sources

All from <https://snowpig.org/centipede/> (downloads page: `dl-centipede.htm`):

- `centfree2.zip`: Centipede 128 (public domain release), a Commodore `.lbr`
  library. Its `OVERLAYS.LBR/OVL.MAIN` is the BASIC core holding the lines
  Empire II calls (section 4); `MANUAL.LBR` is the owner's manual.
- `cprg.zip`: the *Centipede Programmer's Reference Guide* (Adam Fanello,
  1997): `C-ARRAY.TXT` (the same as `games/empire6/centipede-array.txt`),
  `BASIC.TXT` (Centipede's BASIC 7 extensions), `VARIABLES.TXT`, `MEMORY
  MAP.TXT`, `FILE FORMATS.TXT`. Its readme says it isn't public domain (for a
  licensed Centipede owner), so it isn't in this repository: download it from there.
- `game11.zip`: Empire Deluxe as released. Its three modules are the same code
  as `mdl.emp.delx1`-`3.txt` in `games/empire6/`. It also has `_RAGE` (Zircon's rage text,
  not in `games/empire6/`: `disk/s.emp6.rage.seq` has it), `_EMPIRE DOCS` and a readme. (`game4.zip` has
  Empire V3 and `game6.zip` Master Empire, other Centipede Empires.)

Image: `docs/prg-im-routines.adoc`, `docs/prg-ampersand-calls.adoc` and
`docs/prg-variables.adoc` in ImageBBS3, and `docs/prg-image128.adoc` for the 128's
own calls.

"Uses" is how many times Empire II's three modules use it (0: listed for
completeness).

### 1. Output and input

| Centipede | Uses | Does | Image 128 |
|---|---:|---|---|
| `sys c(.)` (`c(0)`) | 381 | print `a$` and a Return | `&a$+"{f6}"`, or the text itself: `&"...{f6}"` |
| `sys c(1)` | 119 | print `a$` | `&a$`, `&"..."` |
| `draw"..."` | (core) | `print`, to the modem too | `&"..."` |
| `sys c(25)` | 0 | print `a$` + Return, uppercased in upper/graphics mode | `&` (Image handles the caller's case itself) |
| `sys c(26)` | 1 | print `a$`, uppercased in upper/graphics mode | `&` |
| `cr$` | many | chr$(13) | `{f6}` in an `&` string; `r$` in a file |
| `c2$` | 121 | two chr$(13)s | `{f6:2}` |
| Ctrl-P in text | 0 | a Return in 40 columns, a space in 80 | Image 1.2's `{pound}$l`; on Image 128, word wrap (`lp=1:&`) |
| Ctrl-Y in text | 0 | center the rest of the line | `&,15,7` (centering, `docs/prg-image128.adoc`) |
| `auto on` / `auto off` / `auto` | many | screen pausing on / off / reset its line count | (none needed: Image pauses by itself) |
| `poke c(16),1` | 0 | word wrap on | `lp=1:&"..."` (for that string only) |
| `sys c(17),x,y` | 0 | cursor to column x, line y | `&,70,x,y` (Position Terminal Cursor) |
| `sys c(48),a,x,y` | 0 | print `a$` at x,y on the console with an attribute | `&,69` (Display String on Console) |
| `sys c(4)` / `peek(c(3))` | 0 | get a key without waiting (in `c(3)`) | `&,48` (console only, `peek(198)`); a caller's key waits: `{pound}g1`, `gosub 7` |
| `sys c(8)`, `sys c(8):=v$` | 0 | line input (into `tx$`, or `v$`) | `&,1`, or `{pound}i1` in the prompt; the text in `an$` |
| `sys c(8)+3,x` | 0 | line input, styled (x: case, digits) | `gosub 6` (uppercase input, `an$`); `poke 53252,n` for its length |
| `poke c(6)` / `poke c(7)` | 0 | input's end character / width | `poke 53252,n` (characters allowed) |
| `poke c(23),1` | 8 | uppercase-only input | `gosub 6` (uppercase input) |
| `poke c(23)-1,x` | 0 | digits-only input | (none: take `val(an$)` and check it) |
| `poke c(21),x` | 0 | password input, echoing x | `&,6` (Password Input) |
| `sys c(29),x` | 0 | `a$` to upper / lower / Title Case | `&,15,1` (Title Case); no upper/lower call |
| `p` (`peek(c(2))`) | many | 0 ok, 1 abort (Ctrl-P), 2 Ctrl-V, 3 paused, 4 Ctrl-X, 255 carrier lost | `tr%<1`: time up or carrier lost (as Empire 6 checks after each input); no abort code |
| `peek(c(34))` | 0 | input timed out | `tr%<1` |
| `poke c(12)` / `poke c(28)` | 0 | carrier lost value / check | `&,47` (carchk); `tr%<1` |
| `peek(c(15))` | 0 | last key local (>0) or modem (0) | (none found) |
| `poke c(22)` | 0 | caller in ASCII/ANSI or C/G | (the caller's terminal flags; not needed for `&` output) |
| `sys c(46),x` | 0 | simulate 40 or 80 columns | `ll%`, the caller's width |
| `poke c(30)` | 0 | chat mode flags | `&,56` (chatmode) |
| `poke c(31)` | 0 | output local only | (none found) |
| `poke c(27)` | 0 | copy output to a printer/file | (none found) |
| `sys c(43)` | 0 | play a digitized sound | `&,25` (Sound: SID, not samples) |

### 2. Files and disk

| Centipede | Uses | Does | Image 128 |
|---|---:|---|---|
| `.open`, `.close`, `.print#`, `.input#` | many | the disk command with the modem's interrupts off while it runs (the SwiftLink must be) | plain `open`, `close`, `print#`, `input#`; Image keeps its files on LFN 2 (15 for commands) |
| `mstop` / `mcont` | 0 | SwiftLink off / on around disk I/O | (none: Image's ML handles it) |
| `sys c(5)`, `sys c(5):=v$` | 3 | read a line from file ID `c(35)` (normally 8) into `tx$` | `&,2,2`: a line from LFN 2 into `a$` |
| `sys c(5)+3` | 0 | the same, with its end character | `&,2,2` (no end character) |
| `poke c(35)` / `poke c(36)` | 0 | which file `c(5)` reads / check for `c(6)` | (always LFN 2) |
| `sys c(18),a,x` | 0 | scan file x for chr$(a) or EOF | (none: read lines with `&,2,2`) |
| `sys c(39)` | 0 | show the file open as `c(35)` | `&,3` (Read File from Disk) |
| `sys c(14),s,d` | 0 | copy file s to file d | (none found) |
| `sys c(13)` | 0 | compare filenames `a$` and `tx$` | a string compare |
| `sys c(44),...` | 0 | load or save memory | BASIC 7 `bload` / `bsave` |
| `sys c(49)` | 0 | file size, or blocks free | `gosub 61` (blocks free on `dr`) |
| `sys c(37)` / `sys c(38)` | 0 | save / load the local buffer | (the editor's buffer: `&,54`) |
| `dv`, `dr$` | many | device, prefix of the selected location | `dr=n:gosub 2` sets `dv%` and `dr$` |
| `gosub 480`-`499` | 6 (`481`) | select location `h` (`d(h)`, `h$(h)`): sets `dv`, `dr$`, opens 15 there | `dr=n:gosub 3`; the locations below |

Centipede's locations (`d()`/`h$()`, `VARIABLES.TXT`) for Image's drives:

| Centipede `h` | Holds | Image `dr` |
|---:|---|---|
| 1 (`gosub 481`) | support files (texts, menus) | 1, System (`s.` files) |
| 2 (`gosub 482`) | system files | 3, Etcetera (`e.` files) |
| 4 (`gosub 484`) | help files | 1, System |
| 9 (`gosub 489`) | program files (`mdl.`, `ovl.`) | 5, Plus (`i.`, `i/`, `sub.`) |
| 0 | accounts | 6, User files |
| 6 | e-mail | 2, E-mail |

### 3. Modules and memory

| Centipede | Uses | Does | Image 128 |
|---|---:|---|---|
| `sys c(10),d,x` | 1 (loader) | load the BASIC module in `a$`, level x | `gosub 70` (`i.`, line 3000), `gosub 72` (`i/`, 4000), `gosub 74` (`sub.`, 60000) |
| `goto 9050` | 6 | Empire II's loader (`mdl.emp.delx`, not Centipede): reset the stacks (`sys c(52)`), load the `mdl.` module in `a$` from the program files at level 2 | Empire 6's `a$="name":gosub {:sub.load_lmp}` (`i/emp.`+name, `gosub 72`) |
| `sys c(19)` / `sys c(20)` | 0 | hide / restore the modules in memory | (Image's three levels, `i.` `i/` `sub.`, each replaces its own) |
| `sys c(40),x` | 1 | mark a layer of variables (x=2) or arrays (x=1) to remove later ("killers") | `&,27` (Save Variable Pointers) |
| `sys c(41),x` | 3 | remove x layers of them | `&,28` (Restore Variable Pointers) |
| `sys c(50),a,x,y` | 0 | clear a string array from index y | `&,11` (Clear Array); `gosub 82`, `gosub 83` |
| `sys c(11)` | 0 | pop a RETURN | (none: BASIC 7 has no `pop`; return a code instead, as Empire 6's `tw` does) |
| `sys c(52)` | 1 (loader) | reset the CPU and BASIC stacks | (none) |
| `sys c(42)` | 0 | evaluate the expression in `a$` | (none) |
| `sys c(45),y` | 0 | line y of the program as text | (none) |
| `sys c(32)` / `sys c(33)` | 0 | wedge the BBS in / out | (none: Image's wedge stays in) |
| `sys c(24)` | 0 | terminal mode | `&,10` (Terminal Mode) |
| `sys c(47),l,h` | 0 | count messages | (none: Image's boards differ) |
| `sys c(51),m,s` | 0 | Lt. Kernal dual-port messages | (none) |
| `usr(x)` | many | a random integer, 0 to x-1 | `int(rnd(1)*x)`; Empire 6's `fn r(x)` is `usr(x)+1` |
| `rreg` | (core) | BASIC 7: the registers after a `sys` | the same (BASIC 7) |

### 4. Centipede's BASIC subroutines (`OVL.MAIN`)

| Centipede | Uses | Does | Image 128 |
|---|---:|---|---|
| `gosub 110` | 8 | get a key without waiting (`sys c(4)`): `a$` (chr$(0) if none), `p`; waits while paused | in a loop until a key: `gosub 7` (`a$`, `an$`) |
| `gosub 120` | 0 | wait for a key | `gosub 7` |
| `gosub 995` | 1 | throw away keys typed ahead (loop on 110 until none) | `poke 208,0` (the 128's keyboard buffer); the modem's: (none found) |
| `gosub 3640` | 4 | print the box prompt (`cm$(25)`) | (none: `{pound}g1` and `gosub 7` show Image's own) |
| `gosub 155` | 5 | print a blank line (`a$=cr$`, then 160) | `&"{f6}"` |
| `goto 160` | 23 | print `a$` and a Return (`sys c(25)`), and return | `&a$+"{f6}":return` |
| `gosub 202` / `203` | 15 (203) | open `f$` as file 8: 202 on the support files (481 first), 203 on the selected location; `f$` may end `,s,w` or `,a` | `a$=f$:gosub 4` (on LFN 2, `dr`); to write: `gosub 18` (scratch, then open to write); `e.` files: `gosub 36` (`r`, `w` or `a`) |
| `gosub 505` | 10 | read the drive's status (510), close file 8 | `gosub 5:close 2` |
| `gosub 510` | 6 | read the drive's status: `er` (and `er$`, track, sector); 20 or more: shows "Disk error" and logs it | `gosub 5`: `e%` (`e$`, `t%`, `s%`) |
| `gosub 205` | 13 | show the text file `f$` from the support files, then "Press Any Key" (unless aborted) | `dr=1:a$=...:gosub 14`, then a key (`gosub 7`) |
| `gosub 210` | 36 | show the text file `f$` from the selected location (open, check, `sys c(39)`, close); no pause | `gosub 14` |
| `gosub 300` | 4 | line input, style 1 (no cursor or color); then 320: `i$`, `p` | `gosub 6` (`an$`), or `{pound}i1` |
| `gosub 305` | 1 | print `>`, then 310 | `&">"`, then as 310 |
| `gosub 310` | 2 | line input, free (`sys c(8)`); then 320: `i$`, `p` | `&,1` / `{pound}i1` (`an$`) |
| `gosub 360` | 5 | after an input: print "Timeout!", "Carrier Lost!" or (p=1) "ABORT" (370); return | (Image says its own); then `if tr%<1 then` the quit line (Empire 6: `{$33}030`) |
| `gosub 390` | 5 | trim the spaces from both ends of `i$` | (none: a loop in BASIC if it matters) |
| `gosub 605` | 0 | number input (style 8): `i=val(i$)` | `{pound}i1`, `an=val(an$)` |
| `gosub 610` | 2 | `i$` to a number in `i`: 0 if empty or anything but digits (620 trims it first) | `an=val(an$)` (Empire 6: `{:sub.str_to_int}`) |
| `gosub 1000` / `1010` | 4 (1010) | wait for a key in `kp$`: 1000 Y, N or Return; 1010 prints the box prompt, then Y or N: `a$` | `gosub 94` (`[No]`) or `96` (`[Yes]`): `a` 1 for yes |
| `gosub 1005` | 1 | print "Are you sure (Y/N)? ", then 1010 | `gosub 93` ("Are You Sure?", then 94) |
| `gosub 8004` | 9 | add `a$` (50 characters) to this call's caller log | `gosub 51` (writes `a$` to the daily log) |
| `gosub 8000` | 0 | add `a$` to `d$(10)` and the caller log | `gosub 51` |
| `gosub 3630` | 0 | "TIME LIMIT EXCEEDED!" | (Image's own, at `tr%<1`) |
| `gosub 3675` | 0 | "File Not Found" | (none) |

### 5. Centipede's variables (`VARIABLES.TXT`)

| Centipede | Is | Image 128 |
|---|---|---|
| `na$` | the caller's handle | `na$` |
| `pu` | the caller's upload credits, in blocks (Empire II: `pu=pu+x`, the Emperor's credits, a winner's 500) | `cr`, the caller's credits |
| `pd` | the caller's download credits, in blocks | (`cr` too: Image has one count) |
| `da$` | today's date, MM/DD/YY | `d1$` (11 digits), through `&,15` (Convert Date) to show it |
| `dt$` | today's date in words ("Wednesday Apr 27,1994") | `&,15` (Convert Date) |
| `mc` | columns per line: 38 (40 columns) or 77 (80) | `ll%` (the caller's width) |
| `tm` | the caller's minutes for this call | `tr%` (time left) |
| `dv`, `dr$` | device, prefix of the selected location | `dv%`, `dr$` (`gosub 2`) |
| `h` | the selected location (`d(h)`, `h$(h)`) | `dr` |
| `dx` | the last location's command number (0: none) | (none) |
| `p` | status: see section 1 | `tr%<1` |
| `i$`, `i` | temporaries; line input lands in `i$` (320) | `an$`, `an` |
| `tx$`, `peek(142)` | the line from `sys c(5)` / `sys c(8)`, its length | `a$` (`&,2,2`), `an$` (`&,1`) |
| `er`, `er$` | drive error number, message | `e%`, `e$` (`gosub 5`) |
| `nu$` | chr$(0) (also at a string's start: MCI won't read it) | (none) |
| `cm$(25)` | the box prompt | (none) |
| `lg$`, `lg$()` | this call's caller log | Image's daily log (`gosub 51`) |
| `su$` | a message's subject (Empire II reuses it for text) | (Empire II's own use) |
| `f$` | filename for 202-210 | `a$` |

### 6. Empire II's player stats and Empire 6's

Empire II keeps a player's stats in `x()` (an enemy's in `k()`, a fleet's in
`s()`). From its status screens (`mdl.emp.delx3.txt` 56300-56314) and the
Edit screen (`delx2`):

| `x()` | Empire II | Empire 6 |
|---:|---|---|
| 2 | acres | `la` |
| 3 | gold | `pn` |
| 4 | rating | (rank: `tz`) |
| 5 | palace (x10 %) | `f%(1)` |
| 6 | nobles | `nb` |
| 7 | markets | `f%(2)` |
| 8 | mills | `f%(3)` |
| 9 | foundries | `f%(4)` |
| 10 | shipyards | `f%(5)` |
| 11 | stables | (none) |
| 12 | ships | `yc` |
| 13 | forts | `fo` (field 21, added) |
| 14 | cannons | `cn` (field 20, added) |
| 15 | exports, mainland | (none: Empire 6's exports are the colony's) |
| 16 | timber | `tb` (field 18, added) |
| 17 | grain, mainland | `gr` |
| 18 | grain, colony ("-I") | `yg` |
| 19 | serfs, mainland | `sf` |
| 20 | serfs, colony | `ys` |
| 21 | soldiers, mainland | `wa` |
| 22 | soldiers, colony | (none) |
| 23 | horses, mainland | `hs` (field 17, added) |
| 24 | horses, colony | (none) |
| 25 | spices | `sp` (field 19, added) |
| 26 | exports, colony | `ye` |
| 28 | dragons | (none) |
| 29 | turns used | (the turn counter, `emp6mem`) |

Empire 6 has diplomats (`f%(6)`), navigators (`x8`), colonies (`i8`) and
training (`z9`), which Empire II doesn't. Horses, timber, spices, cannons and
forts were added to Empire 6's player record (`e.empire6`, fields 17-21, 200
bytes a record) for the quests, and are used since: horses by both
tournaments (a champion needs one) and the island, timber by the royal
tournament and the island's trading, spices and cannons by the island's
finds, forts by the quests and Zircon. Field 22, the islands (`ix`), is
Empire 6's own (Empire II's island is a second holding, not a count).

### 7. The quest payouts

Empire II's quests (`mdl.emp.delx3.txt` 50399-50905): pick 1-9 (0 none);
quests 1-8 fail 3 times in 4 (`int(rnd(1)*20)+1>5`); a win shows `win1`-`win8`
and writes "<name> Wins Quest n" to the news. `quest payoffs.txt` lists other
amounts for three of them; the code is what Empire II pays.

| Quest | Empire II pays (code) | `quest payoffs.txt` | Empire 6 (`i/emp.quests`) |
|---|---|---|---|
| 1 | 30,000 gold, `x(3)` | 90,000 gold | `pn=pn+30000` |
| 2 | 30 horses, `x(23)` | 30 horses | `hs=hs+30` |
| 3 | 15 timber, `x(16)` | 15 tons of timber | `tb=tb+15` |
| 4 | 30,000 grain, `x(17)` | 40,000 bushels | `gr=gr+30000` |
| 5 | 4,000 acres, `x(2)` | 4,000 acres | `la=la+4000` |
| 6 | 20 spices, `x(25)` | 40 tons of spice | `sp=sp+20` |
| 7 | 4 nobles, `x(6)` | 4 nobles | `nb=nb+4` |
| 8 | 6 cannons, `x(14)` | 6 cannons | `cn=cn+6` |
| 9 | Zircon (below) | lose 2,000 acres, 600 serfs, 4 nobles, 9,000 gold | all but the dragon |

Quest 9, Zircon (`zircon` text), doesn't fail as 1-8 do. 18 times in 40
(`usr(40)+1<19`) he gives one gift from each of three groups of five (in
groups 1 and 2 the fifth is nothing), then three chances at more. Otherwise,
4 times in 30 he's enraged (`rage` text: `_RAGE` in `game11.zip`): acres
-2,000 (100 left at least), gold -9,000 (1,000), nobles -4 (1), serfs -600
(100), all four in Empire 6 (`la`, `pn`, `nb`, `sf`); the other 26 times
"Zircon can't see you now!".

| Group | Gifts | In Empire 6 |
|---|---|---|
| 1 | 8,000 acres; 30,000 gold; 5 nobles; 40,000 grain | all |
| 2 | 1,000 serfs; 4 shipyards; 2 forts + 8 cannons; 50 horses | all |
| 3 | 4 foundries; 10 markets; 10 mills; 10 spices; 4 ships | all |
| extra | 2 more turns (3 in 20); 10 exports (3 in 20, mainland's `x(15)`); a dragon (3 in 50) | turns (`emp6mem`); exports as the colony's (`ye`) |

Empire 6 pays all of these (`i/emp.quests`, run each turn after
the battle, as Empire II does), with the code's amounts; win4's and win6's
texts were changed to match (30,000 bushels, 20 tons of spices). Zircon's
dragon isn't offered (Empire 6 has no dragons). The texts are `disk/s.emp6.*`
(`disk/README.md`).

Debug mode: with the lightbar's left `Dbg` (check 56) checked when Empire
starts (`db`), quests 1-8 always succeed and Zircon asks for his two rolls.

### 8. Empire II's features in Empire 6

| Empire II (`mdl.emp.delx`) | Empire 6 | What changed |
|---|---|---|
| quests 1-9, after a battle (`delx3` 50399-50905) | `i/emp.quests` | the code's payouts (section 7); no dragon |
| the tournament, twelve stakes (`tourney1`-`12` texts) | `i/emp.tourney`, the wager joust (`H`, `W`) | a horse needed; the texts as corrected in 2014 |
| (none) | `i/emp.royal`, the royal tournament (`H`, `R`) | Empire 6's own, with Baron Graznick's wager (one of Empire II's stakes) |
| the island, a second holding with the mainland's stats | `i/emp.island` | its stats in a second record (25-48), reached by ship once a ruler has an island (`ix`) |
| uncharted islands (`isle1`-`6`) and wreckage (`wreck1`-`7`) | `i/emp.island`'s finds | each in the news |
| status screens (`delx3` 56300-56314) | Your Status (`sub.your_status`) | PRINT USING, two columns when they fit |
| `x()` stats | Empire 6's variables | section 6 |
| texts in 38/77 columns with Ctrl-P | `s.emp6.*` SEQ files | 80-column lines, word-wrapped (`lp=1:&`, `{:sub.show_text}`; `tools/centseq.py`) |
