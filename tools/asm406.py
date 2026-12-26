#!/usr/bin/env python3
"""asm406.py: copy asm/ to a folder where C64List 4.06 assembles it as 4.04
does (12/17/2026; asm/build.sh, when there's no 4.04).

    tools/asm406.py ASM_DIR OUT_DIR

A zero page address written with four digits (var = $0063) is a word to both:
"sta var" is 3 bytes, and "sta var,y", which has no zero page form, works. But
4.04 takes "var+1" by its value, as a byte (sta $64, 2 bytes), and 4.06 as a
word again (sta $0064, 3 bytes). It runs the same, but the ML is some 50 bytes
longer, and no longer fits below arrayres_hi ($fc00). So each "symbol+n" of
those is written as its address here, $64. An operand with ",y" is left alone.

Checked against the sizes noted when 4.04 built these commits: 562ed1a (ml.low
ends at $3d9e, ml.res1 at $cfd7), 6b8274a (ml.res2 at $fee8, 52 bytes left
in ml.res1) and 5dd0a1f (6 bytes left below $fc00): the same.
"""
import glob, os, re, shutil, sys

WORD = re.compile(r'(?m)^\s*(\w+)\s*=\s*\$00([0-9a-f]{2})\b')
ALIAS = re.compile(r'(?m)^\s*(\w+)\s*=\s*(\w+)\s*(?:;.*)?$')
OPS = 'adc and asl bit cmp cpx cpy dec eor inc lda ldx ldy lsr ora rol ror sbc sta stx sty'.split()


def words(text):
    """the word-sized zero page symbols in a file, lower case: address"""
    w = {m[1].lower(): int(m[2], 16) for m in WORD.finditer(text)}
    for m in ALIAS.finditer(text):
        if m[2].lower() in w:
            w[m[1].lower()] = w[m[2].lower()]
    return w


def main():
    src, out = sys.argv[1:3]
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    read = lambda f: open(f, encoding='latin-1', newline='').read()
    common = words(read(os.path.join(src, 'equates.asm')))
    n = 0
    for f in sorted(glob.glob(os.path.join(src, '*.asm'))):
        text = read(f)
        w = {**common, **words(text)}
        pat = re.compile(r'(?i)^((?:\w+:)?\s+(?:%s)\s+)(%s)\s*\+\s*(\d+)(?=\s*(?:;|,\s*x|\r|$))'
                         % ('|'.join(OPS), '|'.join(sorted(w, key=len, reverse=True))))
        new = [pat.sub(lambda m: '%s$%02x' % (m[1], w[m[2].lower()] + int(m[3])), l) for l in text.split('\n')]
        n += sum(a != b for a, b in zip(new, text.split('\n')))
        open(os.path.join(out, os.path.basename(f)), 'w', encoding='latin-1', newline='').write('\n'.join(new))
    for f in glob.glob(os.path.join(src, '*.dat')):   # what splash.asm embeds
        shutil.copy(f, out)
    print(f'asm406.py: {n} lines written for 4.06')


if __name__ == '__main__':
    main()
