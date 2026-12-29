#!/usr/bin/env python3
"""emphelp.py: Empire 6's help files, from games/empire6/help.txt.

    tools/emphelp.py           write disk/s.emp6.h.<topic>.seq for each topic
    tools/emphelp.py --check   change nothing: exit 1 if a file is out of
                               date, a module asks for a topic that isn't
                               there, or a topic isn't asked for anywhere

A module asks for one with a$="<topic>":gosub {$33}390 (i.empire's
{:sub.help}). The texts are coloured and wrapped as Empire's stories are
(centseq.py --width 79 --run-on --text): the BBS wraps them again to the
caller's width."""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import centseq

W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
NAME = 's.emp6.h.%s'


def topics():
    out, cur = {}, None
    for line in open(os.path.join(W, 'games/empire6/help.txt'), encoding='ascii'):
        if line.startswith('== '):
            cur = line[3:].strip()
            if cur in out or len(NAME % cur) > 16:
                sys.exit(f'emphelp.py: {cur}: used twice, or over 7 characters')
            out[cur] = ''
        elif cur is not None:
            out[cur] += line
    return out


def asked():
    """the topics the modules ask for; inv1-inv9 are asked by number"""
    found = set()
    for f in glob.glob(os.path.join(W, 'modules/i*emp*.lbl')):
        for line in open(f, encoding='latin-1'):
            if line.lstrip().startswith("'"):
                continue
            for t in re.findall(r'a\$="(\w+)"[^"]*?:gosub (?:\{\$33\}390|\{:sub\.help\})', line):
                found |= {'inv%d' % n for n in range(1, 10)} if t == 'inv' else {t}
    return found


def main():
    centseq.WIDTH, centseq.RUN_ON = 79, True
    want = {os.path.join(W, 'disk', NAME % t + '.seq'): centseq.from_text(s) for t, s in topics().items()}
    have = set(glob.glob(os.path.join(W, 'disk', NAME % '*' + '.seq')))
    if '--check' not in sys.argv[1:]:
        for f in have - set(want):
            os.remove(f)
        for f, data in want.items():
            open(f, 'wb').write(data)
        print(f'emphelp.py: {len(want)} files written')
        return 0
    bad = [f'{os.path.basename(f)}: out of date' for f in sorted(have | set(want))
           if f not in have or f not in want or open(f, 'rb').read() != want[f]]
    bad += [f'{t}: asked for, not in help.txt' for t in sorted(asked() - set(topics()))]
    bad += [f'{t}: in help.txt, not asked for' for t in sorted(set(topics()) - asked())]
    print('\n'.join(bad) or f'emphelp.py: {len(want)} topics, all match')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
