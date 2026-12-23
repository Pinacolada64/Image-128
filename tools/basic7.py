#!/usr/bin/env python3
"""basic7.py: find BASIC 7.0 keywords in a C64List 4.04 module, and build
a copy of it C64List 4.06 can tokenize (11/24/2026).

    tools/basic7.py check FILE...      list each file's BASIC 7.0 keywords
    tools/basic7.py convert FILE OUT   if FILE (a 4.04 module) has any, write
                                       OUT, converted for 4.06 (to406.py),
                                       and exit 0; otherwise exit 1
    tools/basic7.py convert FILE OUT all   the same for a module that has
                                       none, for a build with no 4.04

asm/build.sh runs convert on each module that uses the preface
({uses:..\\3_0-preface.lbl}), so a module can write print using, pudef,
instr( or do/loop as they are and keep the preface's jumps (gosub 72) as
they are: the source stays a 4.04 module, and only the copy built from
(modules/.406.<name>.lbl, not in git) is in 4.06's form. C64List 4.04
leaves BASIC 7.0's keywords as letters (instr( reads as variables: ?type
mismatch); 4.06 tokenizes them only with Basic70.bas included.

The code is read as BASIC 7.0's tokenizer reads a typed line: at each
place, the first keyword in its tables that matches (BASIC 2's first).
So crunched code hides keywords: ifb>cdorb reads c DO rb, 2^xorf reads
XOR. Each keyword found is one of two kinds:

- a use: a statement's keyword where a statement starts (the line's
  start or number, :, then, else, do, loop) and not run into a letter;
  a function's (instr, dec, xor...) with its ( after it; using after
  print or print#;
- an accident: any other (a variable's name, crunched code, copyright).

convert builds the copy only for a module with a use; if it has
accidents too it stops (exit 2) and names their lines, which 4.06 would
tokenize as keywords: a space between the letters is enough (cd or b).
A module with accidents and no use builds with 4.04 as before, where
they're letters. With "all" (12/17/2026; asm/build.sh, when there's no 4.04), a module with no
use is converted too, but without Basic70.bas: 4.06 then knows only BASIC 2's
keywords, as 4.04 does, and its accidents stay letters.

Strings, rem and data, C64List's ' comments and {...}
(directives, labels, control codes) are skipped.
"""
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import to406

BASIC2 = ('end for next data input# input dim read let goto run if restore '
          'gosub return rem stop on wait load save verify def poke print# '
          'print cont list clr cmd sys open close get new tab( to fn spc( '
          'then not step + - * / ^ and or > = < sgn int abs usr fre pos sqr '
          'rnd log exp cos sin tan atn peek len str$ val asc chr$ left$ '
          'right$ mid$ go').split()
# BASIC 7.0's: the main table's ($cc-$fd), then the $ce and $fe tables
BASIC7 = ('rgr rclr joy rdot dec hex$ err$ instr else resume trap tron troff '
          'sound vol auto pudef graphic paint char box circle gshape sshape '
          'draw locate color scnclr scale help do loop exit directory dsave '
          'dload header scratch collect copy rename backup delete renumber '
          'key monitor using until while '
          'pot bump pen rsppos rsprite rspcolor xor rwindow pointer '
          'bank filter play tempo movspr sprite sprcolor rreg envelope sleep '
          'catalog dopen append dclose bsave bload record concat dverify '
          'dclear sprsav collision begin bend window boot width sprdef quit '
          'stash fetch swap off fast slow').split()
TABLE = BASIC2 + BASIC7
NEW = set(BASIC7)
FUNCS = set('rgr rclr joy rdot dec hex$ err$ instr pot bump pen rsppos '
            'rsprite rspcolor xor rwindow pointer'.split())
STARTS = {'start', ':', 'then', 'else', 'do', 'loop'}


def keywords(line):
    """the BASIC 7.0 keywords in one source line's code: (keyword, use)"""
    s = line.strip()
    if not s or s.startswith("'"):
        return []
    s = s.lower()
    found, i, q, data = [], 0, False, False
    prev = 'start'			# what came before: start, :, a keyword, x
    m = re.match(r'\d+\s*', s)		# a line number
    if m:
        i = m.end()
    while i < len(s):
        ch = s[i]
        if ch == '{':			# a directive, label or control code
            j = s.find('}', i)
            i = len(s) if j < 0 else j + 1
            continue
        if ch == '"':
            q = not q
            i += 1
            continue
        if q:
            i += 1
            continue
        if data:
            if ch == ':':
                data = False
                prev = ':'
            i += 1
            continue
        if ch == "'":			# a comment to the line's end
            break
        if ch in ' \t':
            i += 1
            continue
        for k in TABLE:
            if s.startswith(k, i):
                if k in NEW:
                    nxt = s[i + len(k):].lstrip()[:1]
                    if k in FUNCS:
                        use = nxt == '('
                    elif k == 'using':
                        use = prev in ('print', 'print#')
                    else:
                        use = prev in STARTS and not s[i + len(k):i + len(k) + 1].isalpha()
                    found.append((k, use))
                if k == 'rem':
                    return found
                if k == 'data':
                    data = True
                prev = ':' if k == ':' else k
                i += len(k)
                break
        else:
            prev = ':' if ch == ':' else 'x'
            i += 1
    return found


INCLUDE = re.compile(r'\{include:\s*"?([^"}]+\.lbl)"?\s*\}', re.I)


def scan(path, seen=None):
    """[(where, keyword, use)]: where is the line number, or "file:line" in
    an included .lbl (11/24/2026: columns.lbl, which sub.info, sub.param1
    and sub.columns include, uses print using; C64List builds an include as
    part of the module, so it counts as the module's). Paths as C64List
    takes them: relative to the including file, \\ or /"""
    seen = seen if seen is not None else set()
    path = os.path.normpath(path)
    if path in seen:
        return []
    seen.add(path)
    top = len(seen) == 1
    out = []
    for n, l in enumerate(open(path, encoding='latin-1').read().split('\n'), 1):
        for k, use in keywords(l):
            out.append((n if top else '%s:%d' % (os.path.basename(path), n), k, use))
        m = INCLUDE.search(l)
        if m and not l.lstrip().startswith("'"):
            inc = os.path.join(os.path.dirname(path), m.group(1).replace('\\', '/'))
            if os.path.exists(inc):
                out += scan(inc, seen)
    return out


def fmt(hits):
    return ', '.join('%s (%s)' % (k, n) for n, k, u in hits)


def explicit_numbers(lines):
    """4.04 gives the line at {:3001} the number 3001 whatever {step:} is;
    4.06 refuses a number below the last one plus the step (i.SB: {step:2},
    with 3000 then 3001). If a module has one, every line gets its number in
    a {number:} of its own, as 4.04 counts them, and the step is 1"""
    if any('{nice:' in l for l in lines):
        return lines			# it numbers lines too (i.test calls: no clash)
    out, n, last, step, clash = [], None, None, 1, False
    for l in lines:
        s = l.strip()
        m = re.match(r'\{(step|number):(\d+)\}(?:\{:\d+\})?$', s)
        if m and m[1] == 'step':
            step = int(m[2])
            l = '{step:1}'
        elif m:
            n = int(m[2])
            clash |= last is not None and n < last + step
        elif is_code(s):
            if re.match(r'\d', s) or n is None and last is None:
                return lines		# it has its own line numbers
            n = last + step if n is None else n
            l = '{number:%d}%s' % (n, l)
            last, n = n, None
        out.append(l)
    return out if clash else lines


def is_code(s):
    """a source line that makes a BASIC line: not blank, a comment or only
    {directives} and labels"""
    s = s.strip()
    return bool(s) and s[0] != "'" and not re.match(r'(\{[^}]*\}\s*)+(\'.*)?$', s)


def last_number(src, name):
    """the number of the host's last line before {include:name}, if the host
    numbers its lines itself; None if it doesn't"""
    n = None
    for l in src.split('\n'):
        m = INCLUDE.search(l)
        if m and m.group(1) == name:
            return n
        if is_code(l):
            m = re.match(r'\s*(\d+)', l)
            if not m:
                return None
            n = int(m.group(1))
    return None


def count_on(lines, n):
    """an included file's lines, numbered on by 1 from n"""
    out = []
    for l in lines:
        if is_code(l):
            n += 1
            l = '%d %s' % (n, l.lstrip())
        out.append(l)
    return out


def main():
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == 'check':
        for f in a[1:]:
            hits = scan(f)
            uses = [h for h in hits if h[2]]
            acc = [h for h in hits if not h[2]]
            if uses:
                print('%s: uses %s' % (f, fmt(uses)))
            if acc:
                print('%s: accidents (letters in 4.04, keywords in 4.06) %s' % (f, fmt(acc)))
        return 0
    if len(a) in (3, 4) and a[0] == 'convert' and a[3:] in ([], ['all']):
        f, out = a[1], a[2]
        src = open(f, encoding='latin-1').read()
        preface = to406.USES.search(src)
        if not preface and not a[3:]:
            return 1			# not a 4.04 module
        hits = scan(f)
        uses = [h for h in hits if h[2]]
        acc = [h for h in hits if not h[2]]
        if not uses and not a[3:]:
            return 1
        if acc and uses:
            print('%s: BASIC 7.0 (%s), so built with C64List 4.06, which would '
                  'also read these as keywords: %s. Put a space in each '
                  '(cd or b), or write them another way' %
                  (os.path.basename(f), fmt(uses), fmt(acc)), file=sys.stderr)
            return 2
        lines = to406.preface_lines()
        # 12/01/2026: a module's own numeric {assign:N=N} lines (the i/test
        # calls sub-modules name i.test calls' lines so): 4.06 won't take
        # them either. Blanked (the line count kept, for C64List's
        # messages), and their numbers jumped to raw, as the preface's
        # (sub.su.copy's have a comment after them: ' im: ...)
        own = re.compile(r"^\s*\{assign:\s*(\d+)\s*=\s*\d+\s*\}\s*('.*)?$")
        lines |= {int(m.group(1)) for m in map(own.match, src.split('\n')) if m}
        # 12/01/2026: and the .lbl files it includes (sub.su.copy: su_helpers.lbl,
        # with nine): their assigns count too, and each one this conversion
        # changes is written converted, as .406.<name> beside the module's
        # own copy (modules/, where .406.* isn't in git), the include pointed
        # at it
        here = os.path.dirname(os.path.abspath(f))
        incs = {}
        for l in src.split('\n'):
            m = INCLUDE.search(l)
            if m:
                p = os.path.normpath(os.path.join(here, m.group(1).replace('\\', '/')))
                if os.path.exists(p):
                    incs[m.group(1)] = p
                    t = open(p, encoding='latin-1').read()
                    lines |= {int(m2.group(1)) for m2 in map(own.match, t.split('\n')) if m2}
        renamed = {}
        outdir = os.path.dirname(os.path.abspath(out))
        for name, p in incs.items():
            t = open(p, encoding='latin-1').read().split('\n')
            conv = ['' if own.match(l) else to406.convert_line(l, lines) for l in t]
            copy = '.406.' + os.path.basename(p)
            # 12/19/2026: columns.lbl has no line numbers: 4.04 counts on from
            # the host's line before the {include:}, 4.06 from the lines so
            # far (sub.info's 61801 came out 57). So numbered here, in a copy
            # of the host's own (each has it at another line)
            at = last_number(src, name)
            if at is not None and not any(re.match(r'\s*\d', l) for l in conv):
                conv = count_on(conv, at)
                copy = '.406.%s.%s' % (os.path.basename(f), os.path.basename(p))
            if conv != t:
                open(os.path.join(outdir, copy), 'w', encoding='latin-1').write('\n'.join(conv))
                renamed[name] = copy
        numbered = '{number:' in src or re.search(r'(?m)^\s*\{:\d+\}', src)
        new = []
        # "then on1-(...)": 4.06 takes the 1 for a line to jump to: raw,
        # as the preface's lines are (12/19/2026: with or without "all":
        # i.NM_auto, i.SB below)
        src = re.sub(r'(?i)(then\s*on)(\d)(?=-)', lambda m: '%s{$%02x}' % (m[1], ord(m[2])), src)
        # no preface line to put {renumber} on: a line of its own, first
        if not preface and numbered:
            new.append('{renumber}')
        for l in src.split('\n'):
            if own.match(l):
                new.append('')
                continue
            m = INCLUDE.search(l)
            if m and m.group(1) in renamed:
                new.append(l.replace(m.group(1), renamed[m.group(1)]))
                continue
            if to406.USES.search(l):
                # on the same line, so the copy's line numbers are the
                # source's (C64List's messages)
                l = to406.USES.sub(r'{include:..\\Basic70.bas}' if uses else '', l)
                # 12/01/2026: or numbered by numeric labels alone ({:4000},
                # which become {number:}s below: the i/test calls
                # sub-modules), else 4.06 numbers it from 0
                if numbered:
                    l += '{renumber}'
            else:
                l = to406.convert_line(l, lines)
                # 4.04 takes a label that is a number ({:3200}) as the
                # line's number; 4.06 as a plain label, numbering on from
                # the last {number:}: given its {number:} too (i.test
                # calls' &,66,1 jumps to 3200+an*50)
                l = re.sub(r'^(\s*)\{:(\d+)\}', r'\1{number:\2}{:\2}', l)
            new.append(l)
        new = explicit_numbers(new)
        open(out, 'w', encoding='latin-1').write('\n'.join(new))
        if uses:
            print('%s: BASIC 7.0 (%s): built with C64List 4.06' %
                  (os.path.basename(f), ', '.join(sorted({k for n, k, u in uses}))))
        return 0
    sys.exit(__doc__)


if __name__ == '__main__':
    sys.exit(main())
