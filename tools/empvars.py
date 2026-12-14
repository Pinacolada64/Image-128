#!/usr/bin/env python3
"""empvars.py: the variables each routine of Empire's modules sets and reads,
for EMPIRE.md's "Variables by module and routine" (12/08/2026, the user's).

    tools/empvars.py                 the Markdown, to stdout
    tools/empvars.py --write         into EMPIRE.md, between its markers
                                     (<!-- empvars begin --> ... end -->)

A routine starts where it's entered from outside: a label something
reaches with GOSUB (an ON's list too), a "sub." name, a line of i.empire's
the modules jump to (emp6-includes.lbl's names), a label jumped to from
outside the routine it follows (an ON's GOTO list, a goto from elsewhere),
or the module's first line. A label only its own routine jumps to (a
loop's) is part of that routine. Its variables come from its
code, tokenized as the 128's BASIC does: a keyword is found anywhere, even
inside a longer name ("fort" is f OR t), so a name stops where one starts,
and only its first two characters count, with $ or % and ( for an array.
"Sets": assigned (x=, for x=, input#/read into it, get), "reads": the rest.
Strings, comments, {...} directives and & calls' quoted text are skipped.
Variables an & call or a gosub into im sets (a$ and an$ from &,2,2 and
{pound}i1, tr%, rc...) show as read where the code uses them, not as set.
"""
import os, re, sys

W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
MODULES = ['i.empire.lbl'] + sorted(f for f in os.listdir(os.path.join(W, 'modules'))
                                     if f.startswith('i_emp.') and f.endswith('.lbl'))

# BASIC 7.0's keywords, longest first where one is the start of another
# (the 128 tries them in its table's order; for these names the result is
# the same)
KEYWORDS = sorted('''
end for next data input# input get# dim read let goto run if restore gosub return
rem stop on wait load save verify def poke print# print cont list clr cmd sys
open close get new tab( to fn spc( then not step and or sgn int abs usr fre
pos sqr rnd log exp cos sin tan atn peek len str$ val asc chr$ left$ right$
mid$ go rgr rclr rlum joy rdot dec hex$ err$ instr else resume trap tron troff
sound vol auto pudef graphic paint char box circle gshape sshape draw locate
color scnclr scale help do loop exit directory dsave dload header scratch
collect copy rename backup delete renumber key monitor using until while bank
filter play tempo movspr sprite sprcolor rreg envelope sleep catalog dopen
append dclose bsave bload record concat dverify dclear sprsav collision begin
bend window boot width sprdef quit stash fetch swap off fast slow pointer xor
'''.split(), key=len, reverse=True)
# names BASIC keeps for itself: not variables (st, ti, ds, er, el...)
RESERVED = {'st', 'ti', 'ti$', 'ds', 'ds$', 'er', 'el'}


def code_of(line):
    """the line's code: no comment, no {...} directives, strings blanked
    (their quotes kept, so "x=" inside one isn't seen)"""
    s = line.strip()
    if s.startswith("'") or s.lower().startswith('rem'):
        return ''
    out, i, q = [], 0, False
    while i < len(s):
        c = s[i]
        if c == '"':
            q = not q
            out.append(c)
        elif q:
            pass
        elif c == "'":
            break
        elif c == '{':
            j = s.find('}', i)
            out.append(' ')
            i = j if j > 0 else len(s)
        else:
            out.append(c)
        i += 1
    return ''.join(out).lower()


def tokens(code):
    """(kind, text) pairs: 'kw' keywords, 'var' variables (two letters and
    the suffix), 'op' the rest one character at a time"""
    i, out = 0, []
    while i < len(code):
        c = code[i]
        kw = next((k for k in KEYWORDS if code.startswith(k, i)), None)
        if kw:
            out.append(('kw', kw))
            i += len(kw)
            if kw == 'rem':
                break
            continue
        if c.isalpha():
            j = i + 1
            while j < len(code) and code[j].isalnum() and not any(code.startswith(k, j) for k in KEYWORDS):
                j += 1
            name = code[i] + (code[i + 1] if j > i + 1 else '')
            if j < len(code) and code[j] in '$%':
                name += code[j]
                j += 1
            arr = j < len(code) and code[j] == '('
            out.append(('var', name + ('()' if arr else '')))
            i = j
            continue
        if c != ' ':
            out.append(('op', c))
        i += 1
    return out


def sets_reads(code):
    """the variables a line sets and reads"""
    sets, reads = set(), set()
    toks = tokens(code)
    for n, (k, t) in enumerate(toks):
        if k != 'var' or t in RESERVED or t.rstrip('()') in RESERVED:
            continue
        prev = toks[n - 1] if n else ('op', ':')
        # after FN its name, not a variable (def fn r(x))
        if prev == ('kw', 'fn'):
            continue
        assigned = False
        if prev in (('op', ':'), ('kw', 'then'), ('kw', 'else'), ('kw', 'for'), ('kw', 'let')):
            # the next token past an array's subscript
            m = n + 1
            if t.endswith('()'):
                depth = 0
                while m < len(toks):
                    if toks[m] == ('op', '('):
                        depth += 1
                    elif toks[m] == ('op', ')'):
                        depth -= 1
                        if depth == 0:
                            m += 1
                            break
                    m += 1
            assigned = m < len(toks) and toks[m] == ('op', '=')
        # input#/get#/read/get into it: everything after the keyword (and
        # the channel) up to the statement's end
        stmt = [x for x in reversed(toks[:n])]
        for x in stmt:
            if x == ('op', ':') or x == ('kw', 'then'):
                break
            if x[0] == 'kw' and x[1] in ('input#', 'get#', 'read', 'get', 'input'):
                assigned = True
                break
            if x[0] == 'kw':
                break
        (sets if assigned else reads).add(t)
    return sets, reads


# i.empire's lines the modules jump to by number (emp6-includes.lbl's names)
INCLUDES = set(re.findall(r'\{assign:([^=]+)=\d+\}',
                          open(os.path.join(W, 'modules', 'emp6-includes.lbl'), encoding='latin-1').read()))
LABEL = re.compile(r'^\{:([^}]+)\}\s*$')


def routines(path):
    """[(name, sets, reads)], a module's routines"""
    lines = open(path, encoding='latin-1').read().split('\n')
    text = '\n'.join(lines)
    # every label after a GOSUB, one or an ON's list of them
    lists = re.findall(r'gosub\s*((?:\{:[^}]+\}\s*,?\s*)+)', text, re.I)
    called = set(re.findall(r'\{:([^}]+)\}', ' '.join(lists)))
    # where each label is defined, and the lines that name it
    defs = [(n, LABEL.match(l.strip()).group(1)) for n, l in enumerate(lines) if LABEL.match(l.strip())]
    refs = {}
    for n, l in enumerate(lines):
        if LABEL.match(l.strip()) or l.strip().startswith("'"):
            continue
        for name in re.findall(r'\{:([^}]+)\}', l):
            refs.setdefault(name, []).append(n)
    # a label starts a routine if something enters it from outside: a
    # GOSUB, a "sub." name, a line the modules jump to. The others start one
    # too, unless every jump to them comes from the routine before them or
    # their own (a loop's labels): merged so, again until none is (a loop
    # back to a label above, past others, merges them all)
    forced = [name in called or name.startswith('sub.') or name in INCLUDES for _, name in defs]
    keep = [True] * len(defs)
    changed = True
    while changed:
        changed = False
        for i, (n, name) in enumerate(defs):
            if forced[i] or not keep[i]:
                continue
            # the routine before: back to the last kept label (or the start)
            j = i - 1
            while j >= 0 and not keep[j]:
                j -= 1
            lo = defs[j][0] if j >= 0 else 0
            k = i + 1
            while k < len(defs) and not keep[k]:
                k += 1
            hi = defs[k][0] if k < len(defs) else len(lines)
            if all(lo <= r < hi for r in refs.get(name, [])):
                keep[i] = False
                changed = True
    starts = [d for d, k in zip(defs, keep) if k]
    out = []
    bounds = [(0, '(start)')] + starts + [(len(lines), None)]
    for (a, name), (b, _) in zip(bounds, bounds[1:]):
        se, re_ = set(), set()
        for l in lines[a:b]:
            if LABEL.match(l.strip()):
                continue
            x, y = sets_reads(code_of(l))
            se |= x
            re_ |= y
        if se or re_:
            out.append((name, se, re_))
    return out


def fmt(vs):
    return ' '.join(f'`{v}`' for v in sorted(vs, key=lambda v: (v.rstrip('$%()'), v))) or '-'


def markdown():
    out = ['''This is generated by `tools/empvars.py` (`--write` puts it here): don't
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
''']
    for mod in MODULES:
        path = os.path.join(W, 'modules', mod)
        name = 'i.empire' if mod == 'i.empire.lbl' else 'i/emp.' + mod[len('i_emp.'):-4]
        rs = routines(path)
        allv = set().union(*[s | r for _, s, r in rs]) if rs else set()
        out.append(f'#### `{name}`\n')
        out.append(f'{len(rs)} routines, {len(allv)} variables.\n')
        out.append('| Routine | Sets | Reads, not setting |')
        out.append('|---|---|---|')
        for n, s, r in rs:
            out.append(f'| `{n}` | {fmt(s)} | {fmt(r - s)} |')
        out.append('')
    return '\n'.join(out)


if __name__ == '__main__':
    md = markdown()
    if '--write' in sys.argv[1:]:
        f = os.path.join(W, 'EMPIRE.md')
        s = open(f, encoding='utf-8').read()
        b, e = '<!-- empvars begin -->', '<!-- empvars end -->'
        if b not in s or e not in s:
            sys.exit('empvars.py: EMPIRE.md has no markers (' + b + ', ' + e + ')')
        s = s[:s.index(b) + len(b)] + '\n' + md + '\n' + s[s.index(e):]
        open(f, 'w', encoding='utf-8').write(s)
        print('empvars.py: EMPIRE.md written')
    else:
        print(md)
