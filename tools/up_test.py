#!/usr/bin/env python3
"""up_test.py: try the module updater's disk work (i.UP) in x128, without
C64List or a built BBS (12/17/2026).

    tools/up_test.py [--keep]

It turns modules/i.UP.lbl, and im's own disk lines (2-5, 62-66), into a plain
BASIC 7.0 program for petcat: labels become line numbers, im's other lines
and the & calls i.UP uses become short BASIC stand-ins (STAND below), and each
prompt takes the next answer from a list. x128 runs it on real 1581 images
(build/up-*.d81): 8 the boot disk and drive 5, 9 the update disk, 10 drives 1
and 3. Then c1541 reads the files back and they're compared.

It does not try the ML's side: the real & calls, the copier's screen, or the
module built by C64List. Try those on a built BBS.
"""
import os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vmon import X128, _listening

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(REPO, 'build')
PORT = 6596
SYS, NEW, DATA = (os.path.join(B, f'up-{n}.d81') for n in ('sys', 'new', 'data'))
QUOTERS = {'comma': ',', 'colon': ':', 'question': '?', 'space': ' '}

STAND = r'''
12 return
13 a$=a$+",s,r":gosub 4:if e%=. then do:gosub 9100:print a$:loop until st
15 close 2:return
28 e%=0:return
92 print "canceled":return
94 gosub 9000:a=-(an$="Y"):return
289 gosub 9000:return
300 print "@done":end
9000 read an$:print "<";an$;">":if an$="@" then print "@no more answers":end
9001 return
9100 a$="":do:get#2,zq$:if zq$=chr$(13) then exit
9101 a$=a$+zq$:loop until st:return
9200 a$="":get#2,zq$,zq$:if st then return
9201 get#2,zq$,zr$:zb=asc(zq$+chr$(0))+256*asc(zr$+chr$(0)):do:get#2,zq$:if zq$="" or st then exit
9202 if zq$<>" " or a$<>"" then a$=a$+zq$
9203 loop:a$=right$("    "+str$(zb),5)+" "+a$:return
9300 zi=instr(an$,chr$(zn)):if zi=0 then a$=an$:an$="":return
9301 a$=left$(an$,zi-1):an$=mid$(an$,zi+1):return
9400 do:get#3,zq$:zs=st:if zq$="" then zq$=chr$(0)
9401 print#2,zq$;:loop until zs:return
9500 a%=0:do:get#3,zq$:zs=st:get#2,zr$:zt=st:if zq$<>zr$ or zs<>zt then a%=1
9501 loop until a% or zs:return
9600 an$="Thu Dec 17, 2026  2:30 P":return
'''
CALLS = [(r'&,2,2$', 'gosub 9100'), (r'&,8,2,1$', 'gosub 9200'), (r'&,15,6,(\d+)$', r'zn=\1:gosub 9300'),
         (r'&,16,0$', 'gosub 9400'), (r'&,16,3$', 'gosub 9500'), (r'&,15$', 'gosub 9600'),
         (r'&,52,34,3$', 'a%=1'), (r'&,52,34,', 'zz='), (r'&,70,', 'zz=0')]


def statements(line):
    """a line's statements, split at each : outside quotes"""
    return [m for m in re.findall(r'(?:"[^"]*"?|[^":])+', line)]


def amp(s):
    """a statement's & part (it may follow then) as BASIC 7.0"""
    m = re.match(r'((?:"[^"]*"|[^"&])*)(&.*)$', s)
    if not m:
        return s
    head, call = m.groups()
    for pat, to in CALLS:
        if re.match(pat, call.strip()):
            if to[-1:] == '=':          # &,52,34,x: x into zz (checked for being a value)
                return head + to + call.strip().split(',')[-1]
            return head + (re.sub(pat, to, call.strip()) if '$' in pat else to)
    if call.startswith('&,'):
        sys.exit(f'up_test.py: no stand-in for {call}')
    ask = re.search(r'\{pound\}[gi]1"$', call)
    text = re.sub(r'\{pound\}..', '', call[1:])
    return head + 'print ' + text + (':gosub 9000' if ask else '')


def module(path):
    """the module's lines as {number: text}"""
    out, labels, pending, n = [], {}, [], 3000
    for l in open(path, encoding='latin-1'):
        l = re.sub(r"^((?:\"[^\"]*\"|[^\"'])*)'.*$", r'\1', l.rstrip('\n')).strip()
        m = re.match(r'\{:(\w+)\}$', l)
        if m:
            pending.append(m[1])
        elif l and not re.match(r'\{[^}]*\}$', l):
            for p in pending:
                labels[p] = n
            pending = []
            out.append((n, l))
            n += 1
    return {n: re.sub(r'\{:(\w+)\}', lambda m: str(labels[m[1]]), l) for n, l in out}


def convert(l):
    l = re.sub(r'\{sym:\w+\}', '2816', l)
    l = ':'.join(amp(s) for s in statements(l))
    return re.sub(r'\{([^}]*)\}', lambda m: QUOTERS.get(m[1], ''), l)


def program(answers, setup):
    lines = {int(m[1]): m[2] for m in re.finditer(r'(?m)^(\d+) (.*)$', STAND)}
    for m in re.finditer(r'(?m)^([2345]|6[2-6]) (.*)$', open(os.path.join(REPO, 'im 128.bas'), encoding='latin-1').read()):
        lines[int(m[1])] = convert(m[2])
    lines[5] = 'input#15,e%,e$,t%,s%:return'
    lines[1] = ('print chr$(14):fast:dim tt$(254),dv%(36),dr%(36),bf(8):tr%=60:lk%=99:r$=chr$(13):d1$="52612179230":'
                'for i=1 to 6:dv%(i)=8:bf(i)=-1:next:dv%(1)=10:dv%(3)=10' + setup + ':goto 3000')
    for n, l in module(os.path.join(REPO, 'modules', 'i.UP.lbl')).items():
        lines[n] = convert(l)
    lines[9900] = 'data ' + ','.join(f'"{a}"' for a in [*answers, '@'])
    return ''.join(f'{n} {lines[n]}\n' for n in sorted(lines))


def c1541(*a):
    return subprocess.run(['c1541', *a], capture_output=True, text=True, errors='replace').stdout


def put(disk, files):
    for name, data in files.items():
        with open(os.path.join(B, 'up.file'), 'wb') as f:
            f.write(data)
        c1541(disk, '-write', os.path.join(B, 'up.file'), name)


def get(disk, name):
    p = os.path.join(B, 'up.file')
    if os.path.exists(p):
        os.remove(p)
    c1541(disk, '-read', name, p)
    return open(p, 'rb').read() if os.path.exists(p) else None


def names(disk):
    return re.findall(r'(?m)^\d+ +"(.*?)"', c1541(disk, '-list'))[1:]


def run(answers, keep=False, setup=''):
    src, prg, disk = (os.path.join(B, 'up-test.' + x) for x in ('bas', 'prg', 'd81'))
    with open(src, 'w') as f:
        f.write(program(answers, setup))
    subprocess.run(['petcat', '-w70', '-l', '1c01', '-o', prg, '--', src], check=True)
    c1541(SYS, '-delete', 'uptest', '-write', prg, 'uptest')
    if _listening(PORT):
        sys.exit(f'up_test.py: port {PORT} is in use')
    x = X128(['-warp', *(a for d, f in ((8, SYS), (9, NEW), (10, DATA)) for a in (f'-drive{d}type', '1581', f'-{d}', f)),
              '-autostart', SYS + ':uptest'], port=PORT)
    try:
        t0, seen = time.time(), []
        while True:
            scr = x.screen(25)
            for l in scr.split('\n'):
                if l.strip() and l.rstrip() not in seen[-60:]:
                    seen.append(l.rstrip())
            if '@done' in scr or '@no more' in scr or re.search(r'\?.* error in', scr, re.I) or time.time() - t0 > 240:
                break
            time.sleep(0.5)
        ok = '@done' in scr
        if not ok or keep:
            print('\n'.join(seen[-60:]))
        # quit, not kill: x128 writes the last of the images as it exits
        time.sleep(3)
        x.cmd('quit', resume=False)
        x.p.wait(30)
    finally:
        x.stop()
    return ok, '\n'.join(seen)


def check(what, got, want=True):
    global bad
    good = got == want
    bad += not good
    print(('ok    ' if good else 'FAIL  ') + what + ('' if good else f': {str(got)[:200]!r}'))


def main():
    global bad
    bad, keep = 0, '--keep' in sys.argv
    os.makedirs(B, exist_ok=True)
    pat = lambda c, n: (b'\x01\x1c' + bytes((c * 7 + i * 31) & 255 for i in range(n)))
    old = {n: pat(i, 600) for i, n in enumerate(('i.CP', 'i/MM.ud-download', 'sub.same', 'im 128', 'bd.data,s'))}
    new = {n: pat(i + 50, 900) for i, n in enumerate(('i.CP', 'i/MM.ud-download', 'im 128', 'i.new', 'e.data', 's.big,s', 's.small,s'))}
    new['sub.same'] = old['sub.same']
    new['s.big,s'] = pat(9, 12000)
    new['t.atascii'] = pat(11, 480)
    for d, files in ((SYS, old), (NEW, new), (DATA, {'s.small,s': pat(70, 300), 'fill': pat(1, 254 * 3132)})):
        if os.path.exists(d):
            os.remove(d)
        c1541('-format', 'up test,up', 'd81', d)
        put(d, files)

    print('* update: all, from 9; the boot disk is 8')
    ok, scr = run(['U', '9', '0', '', 'A', '8', '0', 'Y', 'V', 'Q'], keep)
    check('it ran to the end', ok)
    log = [l for l in (get(DATA, 'update.log,s') or b'').replace(b'\r', b'\n').decode('latin-1').split('\n') if l]
    # PETSCII to text: capitals are $c1-$da, lowercase is ASCII's capitals
    txt = lambda s: ''.join(chr(ord(c) - 0x80) if 0xc1 <= ord(c) <= 0xda else c.lower() for c in s)
    log = [txt(l) for l in log]
    print('\n'.join('      ' + l for l in log))
    kept = {l[30:]: l[13:29] for l in log if l.startswith('updated ')}
    for n in ('i.CP', 'i/MM.ud-download', 'im 128'):
        check(n + ' is the new one', get(SYS, n) == new[n])
        check(n + "'s old one is kept", n in kept and get(SYS, kept[n]) == old[n])
    check('backup name', re.fullmatch(r'up\.2612171230\.0\d', kept.get('i.CP', '')) is not None)
    check('i.new added', get(SYS, 'i.new') == new['i.new'])
    check('t.atascii added, on drive 5', get(SYS, 't.atascii') == new['t.atascii'])
    check('sub.same not touched', 'sub.same' not in kept)
    check('e.data not copied', get(SYS, 'e.data') is None and get(DATA, 'e.data') is None)
    check('s.small updated on drive 1', get(DATA, 's.small,s') == new['s.small,s'])
    check('s.big: no room, said and logged', any(l.startswith('failed   s.big: 72') for l in log))
    check('no up.tmp left', 'up.tmp' not in names(SYS) + names(DATA))
    check('bd.data as it was', get(SYS, 'bd.data,s') == old['bd.data,s'])

    print('* again: nothing to do; then restore i.CP, then im 128')
    ok, scr = run(['U', '9', '0', 'i*', 'A', '8', '0', 'Y', 'R', 'i.CP', '1', 'Y', 'R', '', '3', 'Y', 'Q'], keep)
    check('it ran to the end', ok)
    log = [txt(l) for l in (get(DATA, 'update.log,s') or b'').decode('latin-1').split('\r') if l]
    print('\n'.join('      ' + l for l in log[-8:]))
    check('i.CP is the old one again', get(SYS, 'i.CP') == old['i.CP'])
    k2 = [l[13:29] for l in log if l.startswith('updated ') and l[30:] == 'i.CP']
    check('the new i.CP is kept, under another name', len(k2) == 2 and k2[0] != k2[1] and get(SYS, k2[1]) == new['i.CP'])
    left = [l[13:] for l in log if l.startswith('restored 5')]
    check('its old up. name is gone', len(left) == 1 and get(SYS, left[0][:16]) != old['i.CP'])
    check('im 128 is the old one again', get(SYS, 'im 128') == old['im 128'])
    check('it says to restart', 'Restart the BBS' in scr)
    check('the log is whole, and has every step', sum(l.startswith('updated ') for l in log), 6)
    check('two restored', sum(l.startswith('restored') for l in log), 2)
    print('* i.CP and s.small have the same up. name on two drives: restore both')
    check('they have', len({l[13:29] for l in log if l.startswith('updated ') and l[9] in '15'}) <
          sum(l.startswith('updated ') and l[9] in '15' for l in log))
    ok, scr = run(['R', '', '2', 'Y', 'R', 's.*', '1', 'Y', 'Q'], keep)
    check('it ran to the end', ok)
    check('i.CP is the new one again', get(SYS, 'i.CP') == new['i.CP'])
    check('s.small is the old one', get(DATA, 's.small,s') == pat(70, 300))

    print('* from the boot disk itself: im 128 is refused, nothing changes')
    before = names(SYS)
    ok, scr = run(['U', '9', '0', 'im*', 'A', '9', '0', 'Q'], keep)
    check('a disk with no bd.data is refused', ok and "isn't it" in scr)
    ok, scr = run(['U', '8', '0', 'im*', 'A', '8', '0', 'Q'], keep)
    check('it ran to the end', ok)
    check('the boot disk is refused', 'boot disk itself' in scr)
    check('nothing changed', names(SYS) == before)
    print(f'{bad} failed' if bad else 'all passed')
    return bool(bad)


if __name__ == '__main__':
    sys.exit(main())
