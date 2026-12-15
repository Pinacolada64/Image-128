#!/usr/bin/env python3
"""wordle_words.py: make i/GF.wordle's word lists for the Commodore (12/13/2026).

    tools/wordle_words.py            check disk/wordle/*.txt, write the .seq files
    tools/wordle_words.py check      check them only

Reads disk/wordle/answers.txt (the daily words, in the order they're played)
and disk/wordle/allowed.txt (every guess taken, answers included), a word a
line, and writes disk/e.wordle.ans.seq and disk/e.wordle.all.seq: PETSCII
capitals ($c1-$da), each line ended by a Return ($0d). asm/build.sh puts
them on features.d81 as e.wordle.ans and e.wordle.all; copy them to the
Etcetera drive (or leave them on the Plus File drive), then use Z in the
game's menu to build the REL files e.wordle and e.wordle.ok from them.

The checks: five letters a-z, no word twice, allowed.txt sorted (the game
binary-searches it), every answer in allowed.txt.

disk/wordle/holiday.txt (12/14/2026), if there, becomes disk/e.wordle.days.seq:
a line "MMDD WORD Category" for each date that gets a holiday word ('#' lines
are notes). Z, then H, in the game builds the REL file e.wordle.hol from it (copy it as e.wordle.days);
on those dates the game plays that word and shows the category as "Today's
theme". Checked: a real date, no date twice, five letters, a category of 1-24
characters with no comma or colon (the game reads it with input#). A holiday
word needn't be in allowed.txt: the game always takes the day's answer.
"""
import os, sys

here = os.path.dirname(os.path.abspath(__file__))
disk = os.path.join(os.path.dirname(here), 'disk')


def words(name):
    with open(os.path.join(disk, 'wordle', name)) as f:
        return [w.strip().lower() for w in f if w.strip()]


def check(ans, ok):
    errs = []
    for name, ws in (('answers.txt', ans), ('allowed.txt', ok)):
        for w in ws:
            if len(w) != 5 or not w.isascii() or not w.isalpha():
                errs.append(f'{name}: "{w}" is not five letters a-z')
        if len(set(ws)) != len(ws):
            errs.append(f'{name}: a word is in it twice')
    if ok != sorted(ok):
        errs.append('allowed.txt: not sorted')
    have = set(ok)
    errs += [f'answers.txt: "{w}" is not in allowed.txt' for w in ans if w not in have]
    return errs


def holiday():
    path = os.path.join(disk, 'wordle', 'holiday.txt')
    if not os.path.exists(path):
        return None, []
    days = [0, 31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    out, errs, seen = [], [], set()
    for n, line in enumerate(open(path), 1):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split(None, 2)
        if len(parts) < 3:
            errs.append(f'holiday.txt {n}: want "MMDD WORD Category"')
            continue
        date, word, cat = parts
        if not (len(date) == 4 and date.isdigit() and 1 <= int(date[:2]) <= 12
                and 1 <= int(date[2:]) <= days[int(date[:2])]):
            errs.append(f'holiday.txt {n}: "{date}" is not a date MMDD')
        if date in seen:
            errs.append(f'holiday.txt {n}: {date} is in it twice')
        seen.add(date)
        if len(word) != 5 or not word.isascii() or not word.isalpha():
            errs.append(f'holiday.txt {n}: "{word}" is not five letters')
        if not 1 <= len(cat) <= 24 or any(c in cat for c in ',:"') or not cat.isascii():
            errs.append(f'holiday.txt {n}: category "{cat}": 1-24 characters, no , : or "')
        out.append(f'{date} {word.upper()} {cat}')
    return out, errs


def text_petscii(lines):
    # a-z to $41-$5a, A-Z to $c1-$da (lowercase charset); Return after each
    def ch(c):
        o = ord(c)
        return o - 0x20 if 'a' <= c <= 'z' else o + 0x80 if 'A' <= c <= 'Z' else o
    return b''.join(bytes(ch(c) for c in l) + b'\r' for l in lines)


def petscii(ws):
    # a-z to PETSCII capitals $c1-$da; Return after each
    return b''.join(bytes(0xc1 + ord(c) - ord('a') for c in w) + b'\r' for w in ws)


def main():
    ans, ok = words('answers.txt'), words('allowed.txt')
    errs = check(ans, ok)
    hol, herrs = holiday()
    errs += herrs
    for e in errs:
        print(e, file=sys.stderr)
    if errs:
        sys.exit(1)
    print(f'{len(ans)} answers ({len(ans) / 365:.1f} years of puzzles), {len(ok)} allowed guesses')
    if hol is not None:
        print(f'{len(hol)} holiday words')
    if sys.argv[1:2] == ['check']:
        return
    if hol is not None:
        with open(os.path.join(disk, 'e.wordle.days.seq'), 'wb') as f:
            f.write(text_petscii(hol))
        print('wrote disk/e.wordle.days.seq')
    for name, ws in (('e.wordle.ans.seq', ans), ('e.wordle.all.seq', ok)):
        with open(os.path.join(disk, name), 'wb') as f:
            f.write(petscii(ws))
        print('wrote disk/' + name)


main()
