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
(`games/empire6/centipede-to-image.md`).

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

The Town (`T`) has Lucifer's Den, Warrior Promotion, the Realtor's
Advice, the Slave Market, the tax rate, Utopia's Auction, warriors to buy
and train, and Your Status. A ruler has a few turns a call; the game
remembers them across the call (`emp6mem`, below).

**Your Status** (`Y`) shows the 21 stats, one column on a 40-column
screen and two at 80 (`ll%`).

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
| `s.emp6.tourney1`-`tourney12` | 1 | SEQ | the tournament's stories (Empire II's, as corrected in 2014, coloured and wrapped by `tools/centseq.py --text`) |

`asm/build.sh` puts the `s.emp6.*` files on `image128.d81`.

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
says (44 of them), and exits 1 if one moved. Room to grow is between
them (Your Status has 3071-3089). After changing any module,
`tools/empvars.py --write` brings "Variables by module and routine"
(below) up to date.

### C64List and BASIC 7.0

`i.empire` is built with C64List 4.06 (`{include:..\Basic70.bas}`), so
it uses BASIC 7.0 (`instr`, `do`/`loop`, `print using`). The modules use
the preface (4.04); one that uses a BASIC 7.0 keyword is built from a
4.06 copy automatically (`tools/basic7.py`, PROGRAMMING.md). To move a
module to 4.06 for good: `tools/to406.py`.

### Shared subroutines in `i.empire`

| Line | Name | Does |
|---|---|---|
| 3005 | `sub.load_lmp` | load and run `i/emp.<a$>` |
| 3010 | `sub.comma_value` | print `x` with commas (`z$`; `j` right-justifies) |
| 3015 | `sub.str_to_int` | `an`, `an$` as a whole number without its sign |
| 3020 | `sub.any_key` | "(Press any key)" |
| 3025 | `sub.open_playerlog` | open `e.empire6` |
| 3030 | `save_stats_quit` | save, then quit (`goto`) |
| 3035 | `sub.save_your_stats` | write the ruler's record (`g3`) |
| 3040 | `sub.load_your_stats` | read it |
| 3050 | `sub.other_rulers` | the list of rulers |
| 3060 | `sub.rank` | the rank's name in `d2$` |
| 3070 | `sub.request_your_status` | Your Status if `an$` is `Y` |
| 3071 | `sub.your_status` | Your Status |
| 3090 | `sub.log_event` | `tt$` to the news |
| 3092 | `sub.read_config` | `e.emp6 config` into `ln`, `mp`, `en`, `nn` |
| 3115 | `sub.title` | the rank's title in `d2$` (from `tz`), as `sub.rank` |
| 3200 | `sub.plural` | `a$` ("ship" or "colony/colonies") for `pz` items, with `vb$`/`hv$` ("is"/"are", "has"/"have") |
| 3210 | `sub.count_noun` | the count and the noun: "3 ships" |
| 3220 | `sub.island_load` | the ruler's island (record `g3`+24) into `il$`, `il(1)`-`il(21)`; a new one if there's none |
| 3223 | `sub.island_save` | the island's record written |
| 3230 | `sub.island_raid` | another ruler's island (or Lord Randall's) sighted and raided, for `i/emp.island`; `h7` 0 none, 1 won, 2 lost |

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

55 routines, 110 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `sub.load_lmp` | `n8$` `x9` | `a$` `g3` `lk%` |
| `lmp_load` | `a$` | `n8$` |
| `sub.comma_value` | `a` `l` `z$` | `j` `x` |
| `_2852` | `a` `y` | `l` `z$` |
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
| `sub.your_status` | `a%` `c9` `c9$` `f9$` `h9$` `i9` `k9` `l9$` `r9` `u9$` `w9` `x` | `cn` `f%()` `fo` `g3` `gr` `hs` `i8` `ix` `la` `ll%` `nb` `pn` `sf` `sp` `tb` `tr` `tt$()` `wa` `yc` `z9` |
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

#### `i/emp.colony`

30 routines, 44 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `msg.colony` | `a$` `pz` `z$` | `i8` `vs$` |
| `colony_start` | `in$()` `lp` `x8` | - |
| `_25` | `a%` `in` `x` | `an$` `tr%` |
| `_40` | `bn` `x` `y7` | `an$` `in` `in$()` `tr%` |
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

26 routines, 72 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `sub.total_acres` | `lp` `x` | `la` |
| `combat_start` | `a` `bn` `e0()` `e1` `e2` `e3` `e4` `e5` `e6` `e7` `e8` `eb` `ec` `ef` `eg` `eh` `en` `en$` `eo` `ep` `es` `et` `ew` `ez` `g1` `i` `la` `lp` `og` `x` | `an$` `g3` `tr%` |
| `_34` | `nj` `sd` | `af` `wa` |
| `_36` | `cm` `ez` `f%()` `ff` `la` `lp` `lt` `sd` `x` | `an$` `en$` `ew` `tr%` `wa` |
| `_60` | `a` `a2` `b2` `bn` `ed` `ew` `ff` `kc` `lt` `pv` `sq` `sr` `wa` `wz` `x` `z9` | `ae` `ez` `la` `og` `rc` `sh` |
| `_98` | `bn` `ew` `lp` `x` | `en` `lt` `wa` |
| `_100` | `ez` `la` | `lt` |
| `_102` | `a$` `ew` `w$` `x` | `en$` `ez` `r$` |
| `_106` | `bn` `lp` `lt` `z9` | `en$` `ew` `sr` |
| `combat_110` | `e1` `en` `ew` `sl` | `ae` `wa` |
| `_120` | `a$` `x` | `sl` |
| `_122` | `wa` | `sl` |
| `_124` | `a$` | - |
| `_144` | `en` `nb` `sl` | `ae` `ew` `la` `wa` |
| `combat_156` | `sl` `x` | `wa` |
| `_160` | `ae` `wa` | - |
| `combat_164` | `w$` | `e1` `e2` `e3` `e4` `e5` `e6` `e7` `e8` `eb` `ec` `ef` `eg` `eh` `en` `en$` `eo` `ep` `es` `et` `ew` `ez` `og` `r$` |
| `_170` | `dl()` `f%()` `gr` `j7` `lp` `nm$` `pn` `sf` `x` `x9` | `e0()` `e1` `e2` `e3` `e4` `e5` `e6` `e7` `e8` `eb` `ec` `ef` `eg` `eh` `en` `en$` `eo` `ep` `es` `ew` `ez` `g1` `z8` |
| `_182` | `tt$` `x` | `d2$` `en$` `ez` `ff` `na$` `pv` |
| `_468` | `tt$` | `d2$` `en$` `na$` `nj` `sd` |
| `_600` | `ep` `pn` `tt$` `x` | `an` `an$` `en$` `na$` `tr%` |
| `_610` | `a` `e7` `ew` `wa` `x` `yc` | `rc` `sh` |
| `_625` | `e1` `e2` `e3` `e4` `e5` `e7` `ef` `en` `en$` `ew` `ez` `lp` `og` `z8` | `wa` `yc` |
| `combat_700` | `x` | `ew` `wa` |
| `_705` | `e2` `e3` `e4` `e5` `ef` `f%()` `j` `la` `sf` `x` | - |
| `retreat` | `tt$` | `en$` `na$` |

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

48 routines, 33 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `ask` | `q7` | `an$` `tr%` |
| `island_start` | `c7()` `d7` `i7` `lp` `n7$()` `q7` `r7` `x` `yc` | - |
| `manifest` | `a$` `c7()` `n7` `r7` `x` | `an$` `d7` `i7` `m7` `n7$()` `q7` `u7` |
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
| `how_many` | `q7` `x` | `m7` |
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

3 routines, 29 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `sub.check_for_duplicate` | `ok` `x` | `a$` `g3` `nn$` `xd$()` |
| `sub.empty_record` | `w$` `x` | `r$` |
| `start` | `a` `a$` `a%` `dr` `en$` `g3` `i` `im` `j` `kk` `l9$` `ln$` `mp$` `n` `n$` `nn$` `ok` `p$` `s` `tt$()` `w$` `x` `x%` `xd$()` | `an` `an$` `e%` `r$` `tr%` |

#### `i/emp.quests`

1 routines, 29 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `(start)` | `a` `a$` `cn` `f%()` `fo` `gr` `hs` `im` `j` `la` `lp` `n` `nb` `pn` `qx` `s` `sf` `sp` `tb` `tt$` `tt$()` `x` `yc` `ye` `zr` | `an$` `db` `na$` `tr%` |

#### `i/emp.royal`

14 routines, 61 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `(start)` | `a8` `b9` `d8` `d9` `h9` `k8` `l8` `lp` `n9$` `o8` `o9$` `p9` `pn` `q9` `r9` `s8` `s9` `tt$` `tt$()` `w8` `w9` `w9$` `x` `y8` | `a` `an$` `d1$` `g9` `hs` `na$` `nb` `sf` `tr%` |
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
| `which_joust` | `lp` `tw` | `an$` |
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
| `_2` | - | `an$` `ln` `tr%` |
| `_8` | `wz` `z8` | - |
| `sub.inventory` | `a$` | `a%` |
| `sub.show_number` | - | `a%` |
| `sub.buy` | - | `a%` |
| `sub.sell` | `an$` | `a%` `an` `tr%` |
| `_26` | `a%` `b$` `b%` `f%()` `pn` `s2` `s3` `s4` `wb` `x` | `an` `an$` |
| `_76` | `tr` `x` | `an$` `tr%` |
| `_84` | - | `la` `pn` |
| `_88` | `a` `a%` `b` `og` `pn` `sf` `x` | `a$` `an$` `tr%` |
| `_106` | `lp` `pl` `pn` `sf` | `a` `la` |
| `sub.town_menu` | - | `ln` |
| `_142` | `a$` `lp` `pn` `sf` `ss` `wb` `x` | `an$` `la` |
| `_154` | - | `a` |
| `_160` | `lp` | - |
| `_164` | `lp` | - |
| `_170` | - | `pn` |
| `_174` | `lp` | `a` |
| `_186` | `lp` | - |
| `_190` | `f%()` `lp` `pn` `s1` `wb` `x` | `an$` |
| `_258` | `kk` `la` `lp` `nb` `sf` `wa` `wb` `x` | `a` |
| `_270` | `a$` `la` `sf` `wa` `wb` `x` | `a` `nb` |
| `_400` | `lp` `pn` `sf` `wb` `wz` `x` | `an$` `tr%` |
| `_420` | `lp` `pn` `x` `z9` | `a` |
| `_500` | `an` `cr` `j` `pn` `x` | `an$` `mp` `tr%` |

#### `i/emp.trading`

17 routines, 57 variables.

| Routine | Sets | Reads, not setting |
|---|---|---|
| `sub.so_many_bushels` | `a$` `x` | `gr` |
| `sub.price_adjust` | `b$` `in()` | `f%()` |
| `begin` | `a` `a$` `a%` `ad` `af` `an$` `ar` `bb` `bg` `dn` `dq` `f%()` `ff` `ga` `gd` `gp` `gr` `il()` `j` `la` `lp` `m9` `nb` `pd` `pi` `pl` `pn` `pq` `pz` `s9$` `sf` `sl` `sq` `tp` `tt$` `wa` `wb` `wc` `x` `z$` | `an` `d1$` `d2$` `ix` `n9` `na$` `tr` `tr%` `vb$` |
| `_272` | - | `tr%` |
| `_274` | - | `tr%` |
| `_276` | `lp` | - |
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

**A step.** Each side rolls, and the higher roll wins:

```
you:   rnd(1)*wa*.08 + rnd(1)*(300+z9*5)
enemy: rnd(1)*ew*.08 + rnd(1)*(300+og*5)
```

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

**Retreat.** A key that stops output (`sh` or `rc`, as Space does in the rulers list) during the battle asks
"Retreat from battle?"; yes logs "FLED" to the news and ends the attack
(`{:retreat}`, not finished: TODO).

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
`{:sub.comma_value}`'s variables (`z$ a j l y`), so don't keep anything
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

- **Use the new stats**: forts and cannons in defence, horses in attack,
  timber for building, spices for trade and content serfs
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
- **Help for each prompt**: a help key at every prompt, from SEQ files
  or a REL file indexed as `++ post` does
