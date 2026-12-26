#!/usr/bin/env python3
"""pk_test.py: try the BBS's package manager (i.PK) in x128 (12/14/2026).

    tools/pk_test.py [--disk DISK] [--keep] [--only create,install,halt,wordle]
                     [--port N] [--1541]

DISK is a configured BBS on one 1581 (tools/setup_test.py build/image128.d81
--out build/pk-base.d81 --cols 80 makes one: the default). It works on a
copy, build/pk-test.d81, with this checkout's i.PK, i/PK.* and e.ecs.main
(asm/build.sh first), and a packages disk in drive 9, build/pk-9.d81: the
test packages (tests/pkg/), and Wordle's if build/wordle.pkg is there.

It logs on as the sysop, waits for each prompt, and stops at a BASIC error:
- create: makes a package on the BBS (i/PK.make, i/PK.pack) that mkpkg.py
  reads, and that has what mkpkg.py's own from the same recipe has
- install: refuses the demo without the package it needs; installs both;
  an old file is renamed; the ECS, login, logoff and AutoMaint lists have the
  add-on's entries; its command runs; removing them leaves the directory and
  the lists as they were (but for a file kept on purpose, and the log)
- halt: an install stopped halfway (x128 reset while it copies) is listed as
  not finished, and can be removed
- wordle: installs, and removes
- today: Today in History (build/today-hist.pkg) installs; a logon before it
  has facts goes on; AutoMaint picks out the day's and the next logon shows
  them; it removes. Not one of the default tests: it takes some modules off
  the test disk to make room, so run it by itself (--only today)

--1541, with --only today: the package comes from build/image128-today.d64 in
a 1541, with JiffyDOS if its ROM is there. i.PK has to keep that drive's
motor from stopping it (docs/packages.md, step 4): its j4 is checked too.

x128's monitor is on port 6595; --keep leaves it running. With --port, the
test's own files are named for the port, so runs with different ports and
--only can go on at the same time.
"""
import argparse, os, re, shutil, signal, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mkpkg
from vmon import X128, _listening

REPO = mkpkg.REPO
B = os.path.join(REPO, 'build')
PORT = 6595
JIFFY = os.path.expanduser('~/Documents/c64/JiffyDOS')
TEST, NINE = os.path.join(B, 'pk-test.d81'), os.path.join(B, 'pk-9.d81')
D1541 = False                   # --1541: drive 9 is one
SRC, OUT = 'pkgsrc', ''         # the test packages' files, and their names' suffix (--port)
MODULES = ('i.PK', 'i_PK.check', 'i_PK.plan', 'i_PK.copy', 'i_PK.reg', 'i_PK.remove',
           'i_PK.make', 'i_PK.pack')
# t_create's files, and the recipe for the same package
MADE = {'i.pkmade': 'i.pkdemo.prg', 'i/lo-pkmade': 'lo.prg', 'i/lo/pkmade': 'lo.prg', 'i/GF.pkmade': 'lo.prg',
        's.pkmade': 's.pkdemo', 's.pkmade 2': 's.pkold'}
RECIPE = '''n pkmade
t Package Made 2
v 1 1.0
a Image BBS 128
i Made on the BBS, by PK: a "test"
u pkbase 1
f p 5 - i.pkmade = build/pkgsrc/i.pkdemo.prg
f s 1 c s.pkmade = build/pkgsrc/s.pkdemo
f s 1 c s.pkmade 2 = build/pkgsrc/s.pkold
f p 5 - i/lo-pkmade = build/pkgsrc/lo.prg
f p 5 - i/lo/pkmade = build/pkgsrc/lo.prg
f p 5 - i/GF.pkmade = build/pkgsrc/lo.prg
b i.pkmade = i.pkmade.old
d 3 k e.pkmade
r ecs PKMADE pkmade 512 0
r login 515 o pkmade Package Made
r logoff 1023 f pkmade Made Here
r maint 1300000 pkmade
r gf pkmade Package Made
m Type PKMADE, or not.
'''
# typed letters: PETSCII's lowercase is ASCII's capitals, its capitals $c1-$da
CAP = lambda s: ''.join(chr(ord(c) + 0x80) if c.isupper() else c.upper() for c in s)


class Failed(Exception):
    pass


def c1541(disk, *args):
    return subprocess.run(['c1541', disk, *args], capture_output=True, text=True, errors='replace')


def directory(disk):
    out = c1541(disk, '-list').stdout
    return {m[2]: (int(m[1]), m[3]) for m in re.finditer(r'^(\d+) +"(.*?)" *(\*?\w+)', out, re.M)}


def read(disk, name):
    tmp = os.path.join(B, f'pk-read{OUT}.tmp')
    if os.path.exists(tmp):
        os.remove(tmp)
    # c1541 finds only PRG files by a plain name
    kind = directory(disk).get(name, (0, 'prg'))[1].strip('*')[0]
    c1541(disk, '-read', f'{name},{kind}', tmp)
    return open(tmp, 'rb').read() if os.path.exists(tmp) else None


def text(b):
    """PETSCII as ASCII, a line each"""
    return ''.join('\n' if c == 13 else chr(c + 32) if 0x41 <= c <= 0x5a else
                   chr(c - 0x80) if 0xc1 <= c <= 0xda else chr(c) for c in b or b'')


def recipe(n):
    """tests/pkg/<n>.txt, its files taken from SRC"""
    if not OUT:
        return f'tests/pkg/{n}.txt'
    t = open(os.path.join(REPO, 'tests', 'pkg', n + '.txt')).read()
    with open(os.path.join(B, SRC, n + '.txt'), 'w') as f:
        f.write(t.replace('build/pkgsrc/', f'build/{SRC}/'))
    return f'build/{SRC}/{n}.txt'


def sources():
    """the test packages' files"""
    s = os.path.join(B, SRC)
    os.makedirs(s, exist_ok=True)

    def basic(name, code):
        subprocess.run(['petcat', '-w70', '-l', '1c01', '-o', os.path.join(s, name), '--'],
                       input=code, text=True, check=True, stderr=subprocess.DEVNULL)
    basic('i.pkdemo.prg', '3000 print"pkdemo runs"\n3010 a$="e.pkdemo.sc,s,w":dr=3:gosub4:print#2,"9":close2:'
          'a$="e.pkdemo,s,w":gosub4:print#2,"1":close2:goto300\n')
    basic('lo.prg', '4500 print"pkdemo hook runs":f1=1:return\n')
    for n, t in (('s.pkdemo', 'DEMO TEXT'), ('s.pkold', 'THE NEW ONE'), ('old', 'THE OLD ONE'), ('s.pkbase', 'BASE TEXT')):
        open(os.path.join(s, n), 'w').write(t + '\r')
    for n in ('demo', 'base'):
        r = subprocess.run([sys.executable, os.path.join(REPO, 'tools', 'mkpkg.py'), 'build',
                            recipe(n), '-o', f'build/pk{n}{OUT}.pkg'], cwd=REPO, capture_output=True, text=True)
        if r.returncode:
            sys.exit('pk_test.py: ' + r.stdout + r.stderr)


def disks(base, today=False):
    shutil.copyfile(base, TEST)
    # Today in History's modules come in its package (12/26/2026)
    args = ['-delete', 'i/lo-today', '-delete', 'i/lo/today']
    if today:                   # 566 blocks
        for n in ('i.EM', 'i/IM.modem', 'i.t', 'i.NM/utils', 'i.SB', 'i.UX', 'i/su.config', 'sub.su.*'):
            args += ['-delete', n]
    for m in MODULES:
        n = m.replace('_', '/')
        args += ['-delete', n, '-write', os.path.join(B, m + '.prg'), n]
    # room for Wordle: these aren't needed here
    for n in ('i.NM/config', 'i.NM/auto', 'i.CP 128', 'i/SM.reledit'):
        args += ['-delete', n]
    args += ['-delete', '++ copier', '-write', os.path.join(B, '++ copier.prg'), '++ copier']
    c1541(TEST, *args, '-delete', 'e.ecs.main', '-write', os.path.join(REPO, 'disk', 'e.ecs.main.prg'), 'e.ecs.main',
          '-write', os.path.join(B, SRC, 'old'), 's.pkold,s',
          # what t_create packs
          *(a for n, f in MADE.items() for a in ('-write', os.path.join(B, SRC, f), n + (',s' if n[0] == 's' else ''))))
    args = ['-format', 'packages,pk', 'd81', NINE]
    # and one mkpkg.py wouldn't make: a file named * (remove would scratch all)
    with open(os.path.join(B, f'pkbase{OUT}.pkg'), 'rb') as f, open(os.path.join(B, f'pkbad{OUT}.pkg'), 'wb') as g:
        g.write(f.read().replace(b'S.PKBASE', b'*').replace(b'PKBASE', b'PKBAD'))
    for n in ('pkbase', 'pkdemo', 'pkbad', 'wordle', 'today-hist'):
        pc = os.path.join(B, n + ('' if n in ('wordle', 'today-hist') else OUT) + '.pkg')
        if os.path.exists(pc):
            args += ['-write', pc, n + '.pkg,s']
    subprocess.run(['c1541', *args], capture_output=True)
    have = directory(TEST)
    for n in ('i.PK', 'i/PK.remove', 'e.ecs.main', 's.pkold'):
        if n not in have:
            sys.exit(f'pk_test.py: {n} did not get onto {TEST}')


def symbol(name):
    """an address in the ML"""
    return next(int(l.split()[2].lstrip('$'), 16) for l in open(os.path.join(REPO, 'asm', 'ml.sym'))
                if l.split()[:1] == [name])


class BBS:
    def __init__(self):
        if _listening(PORT):
            sys.exit(f'pk_test.py: port {PORT} is in use: quit that x128 first')
        jiffy = []
        if os.path.exists(os.path.join(JIFFY, 'JDOS128.rom')):
            jiffy = ['-kernal', os.path.join(JIFFY, 'JDOS128.rom'), '-dos1581', os.path.join(JIFFY, 'Jiffy1581.rom')]
            if D1541:
                jiffy += ['-dos1541', os.path.join(JIFFY, 'JiffyC1541.ROM')]
        self.p = subprocess.Popen(['x128', '-80col', '+sound', '-remotemonitor', '-remotemonitoraddress',
                                   f'127.0.0.1:{PORT}', '-ntsc', '-drive8type', '1581', '-drive9type', '1541' if D1541 else '1581', *jiffy,
                                   '-ds12c887rtc', '-ds12c887rtcbase', '0xd700', '-ds12c887rtcrunning', '-warp',
                                   '-9', NINE, '-autostart', TEST + ':boot 128'],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        time.sleep(4)
        self.v = X128.__new__(X128)
        self.v.port = PORT

    def line(self):
        return int.from_bytes(self.v.mem('ram00', 0x3b, 2), 'little')

    def rows(self):
        """the screen above the lightbar"""
        r = self.v.screen(25).split('\n')[:16]
        return [x.rstrip() for x in r]

    def last(self):
        r = [x for x in self.rows() if x.strip()]
        return r[-1] if r else ''

    def wait(self, want, secs=300, anywhere=False):
        """until the last line on the screen (or any) matches want, twice; a
        More prompt on the way is answered, and what it showed returned too"""
        t0, hits, pages = time.time(), 0, ''
        while time.time() - t0 < secs:
            rows = self.rows()
            scr = '\n'.join(rows)
            if 'SYSTEM ERROR' in scr:
                raise Failed('a BASIC error:\n' + scr)
            hits = hits + 1 if re.search(want, scr if anywhere else self.last(), re.I) else 0
            if hits > 1:
                return pages + scr
            if not hits and re.search(r'\.\.\.More\?', self.last()):
                pages += scr + '\n'
                self.v.type('Y')
                time.sleep(1)
            time.sleep(1.5)
        raise Failed(f'no "{want}" after {secs} s (BASIC line {self.line()}):\n' + '\n'.join(self.rows()))

    def type(self, t, want=None, **k):
        self.v.type(CAP(t))
        time.sleep(1)
        return self.wait(want, **k) if want else None

    def boot(self, maint=False, normal=False):
        """to the main prompt; with maint, A (AutoMaint) at the idle screen first;
        with normal, not by Instant Login, which skips the login modules"""
        t0, retried = time.time(), False
        # (the idle screen's "Area" line: after the modem is set up, if there is one)
        while 'SYSTEM IDLE' not in self.v.screen(25).upper():
            scr = self.v.screen(25).lower()
            if 'ready.' in scr and 'image bbs' not in scr and not retried:
                retried = True
                self.v.type('\rRUN"BOOT 128",8\r')
            if time.time() - t0 > 400:
                raise Failed('no idle screen:\n' + self.v.screen(25))
            time.sleep(2)
        if maint:
            time.sleep(5)
            # shifted A, where the idle screen looks for a key (i/lo.idle 4212);
            # before Loc, with which it goes to the logon
            self.v.cmd('bank ram', '> %04x c1' % symbol('idlekey'))
            t0, begun = time.time(), False
            while True:
                scr = self.v.screen(25).upper()
                if 'SYSTEM ERROR' in scr or time.time() - t0 > 400:
                    raise Failed('AutoMaint:\n' + self.v.screen(25))
                begun = begun or 'SYSTEM IDLE' not in scr
                if begun and 'SYSTEM IDLE' in scr:
                    break
                time.sleep(1)
            time.sleep(5)
        self.local(normal)

    def local(self, normal=False):
        irq7 = symbol('irq7')
        # Loc on, and the lightbar redrawn
        b = self.v.mem('ram00', 0x1300, 1)[0]
        self.v.cmd('bank ram', '> 1300 %02x' % (b | 0x10), '> %04x 01' % (irq7 + 1))
        time.sleep(5)
        self.v.type('A' if normal else 'I')     # (a: any key the idle screen has no use for)
        self.logon()

    def logon(self):
        """answer what the logon asks, to the main prompt; Y to a login
        module's Launch. self.shown: the screens on the way"""
        t0, seen, self.shown = time.time(), None, []
        while time.time() - t0 < 400:
            time.sleep(1.5)
            rows = [r.strip().upper() for r in self.rows() if r.strip()]
            if 'SYSTEM ERROR' in ' '.join(rows):
                raise Failed('a BASIC error at logon:\n' + '\n'.join(rows))
            last, two = (rows or [''])[-1], ' '.join(rows[-2:])
            if re.search(r'MAIN:$', last):
                return
            if two == seen:
                continue
            seen = two
            self.shown.append('\n'.join(self.rows()))
            if 'LAUNCH ' in last:
                self.v.type('Y')
            elif 'HANDLE OR LOGIN ID#' in two:
                self.v.type('1\r')
            elif 'PASSWORD' in two:
                self.v.type('PW1\r')
            elif 'ANY KEY' in last or 'A KEY' in last or 'MORE' in last:
                self.v.type(' ')
            elif 'LINES' in two:
                self.v.type('23\r')
            elif 'PACIFIC' in ' '.join(rows):
                self.v.type('4')
                time.sleep(2)       # a Return too many would answer the next question
                if 'WHICH ONE' in self.last().upper():
                    self.v.type('\r')
            elif last.endswith('?') or last.endswith(':'):
                self.v.type('\r')
        raise Failed('no main prompt:\n' + '\n'.join(self.rows()))

    def stop(self):
        try:
            os.kill(self.p.pid, signal.SIGTERM)
            self.p.wait(20)
        except (OSError, subprocess.TimeoutExpired):
            pass

    # --- PK's own prompts
    MENU = r'Q\)uit:$'

    def pk(self):
        self.type('PK\r', self.MENU)

    def choose(self, key, name):
        """I or V, then the package by its name on the list"""
        self.type(key, r'a device\?')
        self.type('9\r', r'partition or LU\?')
        scr = self.type('0\r', r'Which\?')
        n = next((l.split()[0] for l in scr.split('\n') if l.strip().endswith(name + '.pkg')), None)
        if not n:
            raise Failed(f'{name}.pkg is not on the list:\n{scr}')
        scr = self.type(n + '\r', r'Check it\?|' + self.MENU, secs=90)
        if not re.search(r'Check it\?', self.last()):
            raise Failed('refused:\n' + scr)

    def plan(self, want):
        """Y to the check, to the Install question; back at the menu, it refused"""
        scr = self.type('Y', want + '|' + self.MENU, secs=900)
        if not re.search(want, self.last()):
            raise Failed('refused:\n' + scr)

    def remove(self, name):
        """R: to the first question"""
        scr = self.type('R', r'Remove which\?')
        n = next((l.split()[0] for l in scr.split('\n') if re.match(r'\s*\d+ .*' + name, l)), None)
        if not n:
            raise Failed(f'{name} is not installed, says the list:\n{scr}')
        self.type(n + '\r', self.MENU + '|Remove .*No', secs=120)


checks = [0, 0]


def check(what, ok, more=''):
    checks[0 if ok else 1] += 1
    print(('  ok    ' if ok else '  FAIL  ') + what + ('' if ok else '  ' + str(more)), flush=True)


def lists(disk):
    return {n: read(disk, n) for n in ('e.ecs.main', 'e.loginmods', 'e.logoffmods', 'e.maintmods')}


def commands(d):
    """e.ecs.main's records (what follows the last one is left over)"""
    d, i, out = d[2:], 0, []
    while i < len(d) and d[i] & 0xc0:
        n = 8 if d[i] & 8 else 32
        out.append(d[i:i + n])
        i += n
    return out


def settle(b):
    """let the drive finish writing, and the disk's image with it"""
    time.sleep(4)
    b.v.cmd('detach 8', f'attach "{TEST}" 8')


def t_create(b):
    print('make a package on the BBS')
    quit = r'Q\)uit:$'
    b.pk()
    for key, want in (
            ('C', r'numbers\?'), ('Not One\r', r'numbers\?'), ('pkmade\r', r'Title\?'), ('Package Made\r', r'then 2.*\?'),
            ('\r', r'as shown'), ('\r', r'Author'), ('Image BBS 128\r', r'a line\)\?'),
            ('Made on the BBS, by PK: a "test"\r', r'several\)\?'), ('i.pkmade\r', r'drive \(1-6\)'), ('\r', quit),
            ('F', r'several\)\?'), ('s.pkma*\r', r'drive \(1-6\)'), ('\r', r'Pack all 2'), ('Y', r'meant to edit'), ('Y', quit),
            ('F', r'several\)\?'), ('i/lo-pkmade\r', r'drive \(1-6\)'), ('\r', quit),
            ('F', r'several\)\?'), ('i/lo/pkmade\r', r'drive \(1-6\)'), ('\r', quit),
            ('F', r'several\)\?'), ('i/GF.pkmade\r', r'drive \(1-6\)'), ('\r', quit),
            ('M', r'itself\?'), ('e.pkmade\r', r'drive \(1-6\)'), ('\r', r'is removed\?'), ('Y', quit),
            ('A', r'Files entry:'), ('C', r'to type\?'), ('PKMADE\r', r'roups\?'), ('S', r'Credits'), ('\r', quit),
            ('A', r'Files entry:'), ('L', r'roups\?'), ('G', r"numbers, such"), ('019\r', r'before it runs\?'), ('Y', r'the menu'),
            ('\r', quit),
            ('A', r'Files entry:'), ('O', r'roups\?'), ('E', r'before it runs\?'), ('N', r'the menu'), ('Made Here\r', quit),
            ('A', r'Files entry:'), ('A', r'every day\)'), ('17\r', r'every month\)'), ('\r', r'every date\)'), ('\r', quit),
            ('A', r'Files entry:'), ('G', r'the library'), ('\r', quit),
            ('N', r'Text\?'), ('Type PKMADE, or not.\r', quit),
            ('U', r'numbers\?'), ('pkbase\r', r'release'), ('\r', quit),
            ('O', r'already\?'), ('i.pkmade\r', r'becomes'), ('i.pkmade.old\r', quit),
            ('D', r'Text\?'), ('Not wanted\r', quit), ('X', r'shows them'), ('21\r', quit),
            ('C', r'shows them'), ('2\r', r'Text'), ('Package Made 2\r', quit)):
        b.type(key, want)
    print('\n'.join('    | ' + r for r in b.type('S', quit).split('\n') if r.strip()))
    # without a module it needs (line 11, the last file), then with it again
    b.type('X', r'shows them')
    b.type('11\r', quit)
    check('refuses to write it without a module it needs', "i/GF.pkmade isn't packed" in b.type('W', quit), b.rows())
    b.type('F', r'several\)\?')
    b.type('i/GF.pkmade\r', r'drive \(1-6\)')
    b.type('\r', quit)
    b.type('W', r'a device\?')
    b.type('9\r', r'partition or LU\?')
    scr = b.type('0\r', r'Check it\?', secs=400)
    check('written', True)
    check('and good, says PK', 'Every file is good' in b.type('Y', b.MENU), b.rows())
    time.sleep(4)
    b.v.cmd('detach 9', f'attach "{NINE}" 9')
    made = read(NINE, 'pkmade.pkg')
    with open(os.path.join(B, SRC, 'made.txt'), 'w') as f:
        f.write(RECIPE.replace('build/pkgsrc/', f'build/{SRC}/'))
    r = subprocess.run([sys.executable, os.path.join(REPO, 'tools', 'mkpkg.py'), 'build', f'build/{SRC}/made.txt',
                        '-o', f'build/pkmade{OUT}.pkg'], cwd=REPO, capture_output=True, text=True)
    if r.returncode:
        raise Failed(r.stdout + r.stderr)
    want = open(os.path.join(B, f'pkmade{OUT}.pkg'), 'rb').read()
    try:
        m, files, bad = mkpkg.unpack(made or b'')
        w, wfiles, _ = mkpkg.unpack(want)
        check('mkpkg.py reads it', not bad, bad)
        check('the same manifest as from the PC', sorted(m.lines) == sorted(w.lines), set(m.lines) ^ set(w.lines))
        check('the same files', files == wfiles)
        check('and no more bytes', len(made) == len(want), (len(made), len(want)))
    except mkpkg.Bad as e:
        check('mkpkg.py reads it', False, e)
    b.type('Q', r'MAIN:$')


def t_install(b):
    print('install, use and remove')
    settle(b)
    before, hooks = directory(TEST), lists(TEST)
    b.pk()
    try:
        b.choose('I', 'pkbad')
        bad = False
    except Failed:
        bad = "isn't allowed" in '\n'.join(b.rows())
    check('refused a package with a file named *', bad)
    b.wait(b.MENU)
    b.choose('I', 'pkdemo')
    check('refused without the package it needs', 'needs pkbase' in b.type('Y', b.MENU))
    b.choose('I', 'pkbase')
    b.type('Y', r'Install Package Base')
    check('the base is installed', 'is installed' in b.type('Y', b.MENU))
    b.choose('I', 'pkdemo')
    scr = b.type('Y', r'bort\?')
    check('asks about s.pkold', 's.pkold is on the System' in scr, scr)
    scr = b.type('R', r'PKDEMO .*\?')
    check("takes the package's name for the old file", 's.pkold.bak' in scr, scr)
    check('asks about the command, in words', 'Add the command PKDEMO (sysop only)?' in scr, scr)
    scr = b.type('Y', r'login module.*\?')
    check('and the login module', 'Package Demo (asks the caller first)?' in scr, scr)
    scr = b.type('Y', r'logoff module.*\?')
    check('and the logoff module', 'Package Demo (always runs)?' in scr, scr)
    scr = b.type('N', r'AutoMaint module.*\?')
    check('and AutoMaint', 'pkdemo (every night)?' in scr, scr)
    b.type('Y', r'Install Package Demo')
    scr = b.type('Y', b.MENU)
    check('the demo is installed', 'is installed' in scr, scr)
    check('and only that: not the renamed file', scr.count('To do by hand') == 1, scr)
    check('shows the GF entry to do by hand, and the note', 'To do by hand: add a General Files entry' in scr and 'Type PKDEMO' in scr, scr)
    settle(b)
    d, h = directory(TEST), lists(TEST)
    for n in ('i.pkdemo', 'i/lo-pkdemo', 'i/lo/pkdemo', 'i/GF.pkdemo', 's.pkdemo', 's.pkold', 's.pkold.bak', 's.pkbase',
              'e.pk.pkdemo', 'e.pk.pkbase', 'installer.log'):
        check('on the disk: ' + n, n in d)
    check('no pk.tmp', 'pk.tmp' not in d)
    check('the new s.pkold and the old one', text(read(TEST, 's.pkold')) == 'the new one\n' and
          text(read(TEST, 's.pkold.bak')) == 'the old one\n')
    r = text(read(TEST, 'e.pk.pkdemo'))
    check("the receipt ends with ok", r.rstrip().endswith('\nok'), r)
    check('the command is in e.ecs.main', b'PKDEMO\0pkdemo'.upper() in (h['e.ecs.main'] or b'').replace(
        bytes(CAP('PKDEMO'), 'latin1'), b'PKDEMO'), 'not found')
    for n in ('e.loginmods', 'e.maintmods'):
        check('in ' + n, 'pkdemo' in text(h[n]))
    check('not in e.logoffmods, as N was the answer', 'pkdemo' not in text(h['e.logoffmods']) and '\nn logoff' in r)
    b.type('Q', r'MAIN:$')
    scr = b.type('PKDEMO\r', r'MAIN:$')
    check('PKDEMO runs', 'PKDEMO RUNS' in scr.upper(), scr)
    b.pk()
    scr = b.type('L', b.MENU)
    check('the list has both', 'Package Demo 1.0' in scr and 'Package Base 1.0' in scr and 'not finished' not in scr, scr)
    b.choose('I', 'pkdemo')
    check('refused a second time', 'installed already' in b.type('Y', b.MENU))
    b.type('R', r'Remove which\?')
    scr = b.rows()
    n = next(l.split()[0] for l in scr if 'Package Base' in l)
    check('the base stays while the demo needs it', 'remove that first' in b.type(n + '\r', b.MENU))
    b.remove('Package Demo')
    # Keep e.pkdemo.sc? and s.pkdemo? yes; the old s.pkold's name back? yes
    scr = b.type('Y', r'Keep|old name|uit:$')
    while not re.search(b.MENU, b.last()):
        scr = b.type('Y', r'(Keep|old name).*(Yes|\?)[^a-z]*$|uit:$')
        time.sleep(2)
    check('the demo is removed', 'is removed' in '\n'.join(b.rows()), b.rows())
    b.remove('Package Base')
    b.type('Y', b.MENU)
    settle(b)
    d = directory(TEST)
    kept = {'e.pkdemo.sc', 's.pkdemo', 'installer.log'}
    check('the directory is as it was, but for what was kept', set(d) - kept == set(before) and
          kept <= set(d), sorted(set(d) ^ set(before)))
    h2 = lists(TEST)
    check('the commands are as they were', commands(h2['e.ecs.main']) == commands(hooks['e.ecs.main']))
    for n in ('e.loginmods', 'e.logoffmods', 'e.maintmods'):
        check(n + " hasn't the demo", b'PKDEMO' not in (h2[n] or b''))
    check('s.pkold is the old one again', text(read(TEST, 's.pkold')) == 'the old one\n')
    print(re.sub('^', '    | ', text(read(TEST, 'installer.log')).rstrip(), flags=re.M))
    b.type('Q', r'MAIN:$')


def t_halt(b):
    print('an install stopped halfway')
    settle(b)
    before = directory(TEST)
    b.pk()
    b.choose('I', 'wordle')
    b.plan('Install Wordle')
    b.type('Y')
    b.wait(r'e\.wordle\.a', secs=600, anywhere=True)
    time.sleep(3)
    b.stop()
    b = BBS()
    b.boot()
    b.pk()
    check('listed as not finished', 'not finished' in b.type('L', b.MENU))
    b.remove('Wordle')
    b.type('Y', b.MENU, secs=600)
    settle(b)
    d = directory(TEST)
    check('removing it leaves the directory as it was', set(d) - {'installer.log', 'pk.tmp'} == set(before) - {'installer.log'},
          sorted(set(d) ^ set(before)))
    check('no pk.tmp left', 'pk.tmp' not in d)
    b.type('Q', r'MAIN:$')
    return b


def t_wordle(b):
    print('wordle')
    settle(b)
    before = directory(TEST)
    b.pk()
    b.choose('I', 'wordle')
    b.plan('Install Wordle')
    scr = b.type('Y', b.MENU, secs=1500)
    check('installed', 'is installed' in scr, scr)
    settle(b)
    files = mkpkg_files(os.path.join(B, 'wordle.pkg'))
    for n, data in files.items():
        check('copied whole: ' + n, read(TEST, n) == data)
    b.remove('Wordle')
    b.type('Y', b.MENU, secs=600)
    settle(b)
    d = directory(TEST)
    check('removing it leaves the directory as it was', set(d) - {'installer.log'} == set(before) - {'installer.log'},
          sorted(set(d) ^ set(before)))
    b.type('Q', r'MAIN:$')


def cycles(b):
    return int(re.search(r'Stopwatch:\s+(\d+)', b.v.cmd('sw'))[1])


def basic_float(b, name):
    """a BASIC variable of i.PK's, from bank 1; None if there isn't one"""
    ram = b''.join(b.v.mem('ram01', at, 0x400) for at in range(0x4000, 0x6000, 0x400))
    at = ram.find(name.encode('ascii'), 0x800)
    if at < 0:
        return None
    e, m = ram[at + 2], int.from_bytes(ram[at + 3:at + 7], 'big')
    return ((m | 1 << 31) * 2.0 ** (e - 160)) if e else 0


def t_today(b):
    print('Today in History')
    settle(b)
    before, hooks = directory(TEST), lists(TEST)
    b.pk()
    b.choose('I', 'today-hist')
    scr = b.type('Y', r'login module.*\?|' + b.MENU, secs=900)
    check('asks about the login module', 'Today in History (asks the caller first)?' in scr, scr)
    scr = b.type('Y', r'AutoMaint module.*\?')
    check('and AutoMaint', 'today (every night)?' in scr, scr)
    scr = b.type('Y', r'Install Today in History|' + b.MENU)
    check('there is room, and no file in the way', 'Install Today in History' in scr, scr)
    c0 = cycles(b)
    scr = b.type('Y', b.MENU, secs=1500)
    check('installed', 'is installed' in scr, scr)
    if D1541:
        print(f'  (copied in {(cycles(b) - c0) / 1022727 / 60:.0f} minutes of the 128\'s time)')
        check('i.PK found the ROM that needs its motor started (j4)', basic_float(b, 'J4') == 20)
    settle(b)
    d, h = directory(TEST), lists(TEST)
    files = mkpkg_files(os.path.join(B, 'today-hist.pkg'))
    check('all 14 files copied whole', len(files) == 14 and all(read(TEST, n) == x for n, x in files.items()),
          [n for n, x in files.items() if read(TEST, n) != x])
    for n in ('e.loginmods', 'e.maintmods'):
        check('in ' + n, 'today' in text(h[n]))
    b.stop()

    launched = lambda: any('Launch Today in History?' in s for s in b.shown)
    b = BBS()
    b.boot(normal=True)
    shown = '\n'.join(b.shown)
    check('the next logon offers it', launched(), shown)
    check('with no facts yet, it goes on to the main prompt', 'Smack' not in shown and
          's.today/hist' not in directory(TEST), shown)
    b.stop()

    b = BBS()
    b.boot(maint=True, normal=True)
    return today_used(b, before)


def today_used(b, before):
    """t_today, once AutoMaint has run and someone has logged on"""
    launched = any('Launch Today in History?' in s for s in b.shown)
    settle(b)
    t = text(read(TEST, 's.today/hist'))
    check("AutoMaint wrote the day's facts", re.search(r'facts for \w{3} \d\d, 20\d\d', t) and t.count('\n') > 3, t)
    print(re.sub('^', '    | ', t.rstrip(), flags=re.M))
    shown = '\n'.join(b.shown)
    check('the next logon shows them', launched and 'facts for' in shown and 'Smack A Key' in shown, shown)

    # by hand, as the package's note says: twice, as its arrays are DIMmed again
    c1541(TEST, '-delete', 's.today/hist')
    b.v.cmd(f'attach "{TEST}" 8')
    for i in (1, 2):
        b.type('R\r', r'\?|: *$')
        for key in ('4\r', 'lo/today\r', '5\r', '\r'):
            print('    | ' + b.last())
            b.type(key, r'MAIN:$' if key == '\r' else r'\?|: *$|Run: i/$', secs=120)
    settle(b)
    check('R, class 4, lo/today makes the same file', text(read(TEST, 's.today/hist')) == t)

    b.pk()
    b.remove('Today in History')
    months = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
    b.type('Y', r'Keep today\.Jan', secs=300)
    for m, after in zip(months, months[1:] + ['']):
        b.type('Y' if m == 'Jan' else 'N', r'Keep today\.' + after if after else b.MENU, secs=120)
    settle(b)
    d, h = directory(TEST), lists(TEST)
    check('removing it leaves only the month kept', set(d) - set(before) - {'installer.log'} == {'today.Jan'} and
          not set(before) - set(d), sorted(set(d) ^ set(before)))
    for n in ('e.loginmods', 'e.maintmods'):
        check('out of ' + n, 'today' not in text(h[n]))
    b.type('Q', r'MAIN:$')
    return b


def mkpkg_files(pkg):
    """a package's files, by their names on the BBS"""
    m, contents, problems = mkpkg.unpack(open(pkg, 'rb').read())
    if problems:
        sys.exit(f'pk_test.py: {pkg}: {problems}')
    return {f.name: bytes(c) for f, c in zip(m.files, contents)}


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--disk', default=os.path.join(B, 'pk-base.d81'))
    a.add_argument('--keep', action='store_true')
    a.add_argument('--only', default='create,install,halt,wordle')
    a.add_argument('--port', type=int, default=0)
    a.add_argument('--1541', dest='d1541', action='store_true')
    a = a.parse_args()
    if a.port:
        PORT, OUT = a.port, f'-{a.port}'
        SRC += OUT
        TEST, NINE = os.path.join(B, f'pk-test{OUT}.d81'), os.path.join(B, f'pk-9{OUT}.d81')
    if not os.path.exists(a.disk):
        sys.exit(f'pk_test.py: no {a.disk} (tools/setup_test.py makes one: --help)')
    if a.d1541 and a.only != 'today':
        sys.exit('pk_test.py: --1541 goes with --only today')
    D1541 = a.d1541
    sources()
    disks(a.disk, 'today' in a.only.split(','))
    if D1541:
        NINE = os.path.join(B, f'pk-9{OUT}.d64')
        shutil.copy(os.path.join(B, 'image128-today.d64'), NINE)
    b = BBS()
    try:
        b.boot()
        for t in a.only.split(','):
            if t in ('halt', 'wordle') and not os.path.exists(os.path.join(B, 'wordle.pkg')):
                print(t + ': skipped, no build/wordle.pkg')
                continue
            b = globals()['t_' + t](b) or b
    except Failed as e:
        check('went through', False, str(e))
    finally:
        if not a.keep:
            b.stop()
    print('%d passed, %d failed' % tuple(checks))
    sys.exit(checks[1] > 0)
