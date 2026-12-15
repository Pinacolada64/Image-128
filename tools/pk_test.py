#!/usr/bin/env python3
"""pk_test.py: try the BBS's package manager (i.PK) in x128 (12/14/2026).

    tools/pk_test.py [--disk DISK] [--keep] [--only install,halt,wordle]

DISK is a configured BBS on one 1581 (tools/setup_test.py build/image128.d81
--out build/pk-base.d81 --cols 80 makes one: the default). It works on a
copy, build/pk-test.d81, with this checkout's i.PK, i/PK.* and e.ecs.main
(asm/build.sh first), and a packages disk in drive 9, build/pk-9.d81: the
test packages (tests/pkg/), and Wordle's if build/wordle.pkg is there.

It logs on as the sysop, waits for each prompt, and stops at a BASIC error:
- install: refuses the demo without the package it needs; installs both;
  an old file is renamed; the ECS, login, logoff and AutoMaint lists have the
  add-on's entries; its command runs; removing them leaves the directory and
  the lists as they were (but for a file kept on purpose, and the log)
- halt: an install stopped halfway (x128 reset while it copies) is listed as
  not finished, and can be removed
- wordle: installs, and removes

x128's monitor is on port 6595; --keep leaves it running.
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
MODULES = ('i.PK', 'i_PK.check', 'i_PK.plan', 'i_PK.copy', 'i_PK.reg', 'i_PK.remove')
CAP = lambda s: ''.join(chr(ord(c) + 0x80) if c.isupper() else c for c in s)


class Failed(Exception):
    pass


def c1541(disk, *args):
    return subprocess.run(['c1541', disk, *args], capture_output=True, text=True, errors='replace')


def directory(disk):
    out = c1541(disk, '-list').stdout
    return {m[2]: (int(m[1]), m[3]) for m in re.finditer(r'^(\d+) +"(.*?)" *(\*?\w+)', out, re.M)}


def read(disk, name):
    tmp = os.path.join(B, 'pk-read.tmp')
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


def sources():
    """the test packages' files"""
    s = os.path.join(B, 'pkgsrc')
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
                            f'tests/pkg/{n}.txt', '-o', f'build/pk{n}.pkg'], cwd=REPO, capture_output=True, text=True)
        if r.returncode:
            sys.exit('pk_test.py: ' + r.stdout + r.stderr)


def disks(base):
    shutil.copyfile(base, TEST)
    args = []
    for m in MODULES:
        n = m.replace('_', '/')
        args += ['-delete', n, '-write', os.path.join(B, m + '.prg'), n]
    args += ['-delete', '++ copier', '-write', os.path.join(B, '++ copier.prg'), '++ copier']
    c1541(TEST, *args, '-delete', 'e.ecs.main', '-write', os.path.join(REPO, 'disk', 'e.ecs.main.prg'), 'e.ecs.main',
          '-write', os.path.join(B, 'pkgsrc', 'old'), 's.pkold,s')
    args = ['-format', 'packages,pk', 'd81', NINE]
    # and one mkpkg.py wouldn't make: a file named * (remove would scratch all)
    with open(os.path.join(B, 'pkbase.pkg'), 'rb') as f, open(os.path.join(B, 'pkbad.pkg'), 'wb') as g:
        g.write(f.read().replace(b'S.PKBASE', b'*').replace(b'PKBASE', b'PKBAD'))
    for n in ('pkbase', 'pkdemo', 'pkbad', 'wordle'):
        if os.path.exists(os.path.join(B, n + '.pkg')):
            args += ['-write', os.path.join(B, n + '.pkg'), n + '.pkg,s']
    subprocess.run(['c1541', *args], capture_output=True)
    have = directory(TEST)
    for n in ('i.PK', 'i/PK.remove', 'e.ecs.main', 's.pkold'):
        if n not in have:
            sys.exit(f'pk_test.py: {n} did not get onto {TEST}')


class BBS:
    def __init__(self):
        if _listening(PORT):
            sys.exit(f'pk_test.py: port {PORT} is in use: quit that x128 first')
        jiffy = []
        if os.path.exists(os.path.join(JIFFY, 'JDOS128.rom')):
            jiffy = ['-kernal', os.path.join(JIFFY, 'JDOS128.rom'), '-dos1581', os.path.join(JIFFY, 'Jiffy1581.rom')]
        self.p = subprocess.Popen(['x128', '-80col', '+sound', '-remotemonitor', '-remotemonitoraddress',
                                   f'127.0.0.1:{PORT}', '-ntsc', '-drive8type', '1581', '-drive9type', '1581', *jiffy,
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
        """until the last line on the screen (or any) matches want, twice"""
        t0, hits = time.time(), 0
        while time.time() - t0 < secs:
            rows = self.rows()
            scr = '\n'.join(rows)
            if 'SYSTEM ERROR' in scr:
                raise Failed('a BASIC error:\n' + scr)
            hits = hits + 1 if re.search(want, scr if anywhere else self.last(), re.I) else 0
            if hits > 1:
                return scr
            time.sleep(0.7)
        raise Failed(f'no "{want}" after {secs} s (BASIC line {self.line()}):\n' + '\n'.join(self.rows()))

    def type(self, t, want=None, **k):
        self.v.type(CAP(t))
        time.sleep(1)
        return self.wait(want, **k) if want else None

    def boot(self):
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
        irq7 = next(int(l.split()[2].lstrip('$'), 16) for l in open(os.path.join(REPO, 'asm', 'ml.sym'))
                    if l.split()[:1] == ['irq7'])
        # Loc on, and the lightbar redrawn
        b = self.v.mem('ram00', 0x1300, 1)[0]
        self.v.cmd('bank ram', '> 1300 %02x' % (b | 0x10), '> %04x 01' % (irq7 + 1))
        time.sleep(5)
        self.v.type('I')
        self.logon()

    def logon(self):
        """answer what the logon asks, to the main prompt"""
        t0, seen = time.time(), None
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
            if 'PASSWORD' in two:
                self.v.type('PW1\r')
            elif 'ANY KEY' in last or 'MORE' in last:
                self.v.type(' ')
            elif 'LINES' in two:
                self.v.type('23\r')
            elif 'PACIFIC' in ' '.join(rows):
                self.v.type('4\r')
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
        self.type(n + '\r', r'Check it\?', secs=90)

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
    b.type('Y', r'Install Wordle', secs=900)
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
    b.type('Y', r'Install Wordle', secs=900)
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


def mkpkg_files(pkg):
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        subprocess.run([sys.executable, os.path.join(REPO, 'tools', 'mkpkg.py'), 'extract', pkg, t],
                       check=True, capture_output=True)
        out = {}
        for n in os.listdir(t):
            out[n] = open(os.path.join(t, n), 'rb').read()
    names = re.findall(r'^f . . . \d+ \w+ (.*)$', text(open(pkg, 'rb').read().split(b'^')[0]), re.M)
    by = {}
    for n in names:
        for f, data in out.items():
            if re.sub(r'[\W_]', '', os.path.splitext(f)[0]).lower().startswith(re.sub(r'[\W_]', '', n).lower()):
                by[n] = data
    return by


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--disk', default=os.path.join(B, 'pk-base.d81'))
    a.add_argument('--keep', action='store_true')
    a.add_argument('--only', default='install,halt,wordle')
    a = a.parse_args()
    if not os.path.exists(a.disk):
        sys.exit(f'pk_test.py: no {a.disk} (tools/setup_test.py makes one: --help)')
    sources()
    disks(a.disk)
    b = BBS()
    try:
        b.boot()
        for t in a.only.split(','):
            if t != 'install' and not os.path.exists(os.path.join(B, 'wordle.pkg')):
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
