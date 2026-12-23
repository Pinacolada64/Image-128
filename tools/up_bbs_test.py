#!/usr/bin/env python3
"""up_bbs_test.py: try the module updater (UP, i.UP) on the real BBS in x128
(12/17/2026).

    tools/up_bbs_test.py [--disk DISK] [--keep]
    tools/up_bbs_test.py --ltk DIR [--keep]
    tools/up_bbs_test.py --hd [--disk DISK] [--keep]

DISK is a configured BBS on one 1581 (tools/setup_test.py build/image128.d81
--out build/up-base.d81 --cols 80 makes one: the default). It works on a copy,
build/up-bbs.d81, with an update disk in drive 9, build/up-bbs9.d81. It logs on
as the sysop, updates, restores, then quits x128 and compares the files with
what they should be. tools/up_test.py tries more cases, without the ML; this
tries the module C64List built, the real & calls and the copier's screen.
x128's monitor is on port 6598.

--ltk: the BBS on a Lt. Kernal instead (device 8), Image on LU 5: DIR has its
drive images, as tools/setup_test.py --ltk 5 leaves them in build/ltk. It works
on a copy, build/up-ltk. c1541 can't read those, so the files are compared by
updating again: the ones updated are then the same, and the restored one isn't.

--hd: the BBS on its 1581, but with Image's System drive on partition 1 of a CMD
HD, device 9 (a copy of build/cmdhd-base.dhd; its boot ROM is in ROMs/, as
start-setup.sh -hd has it), and the update disks in drive 10. It adds two s.
files there, updates one of them, leaves the other alone, and restores it.
"""
import os, re, shutil, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vmon import X128, _listening

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(REPO, 'build')
LTK = os.path.expanduser(os.environ.get('LTK_DIR', '~/Documents/c64/ltkernal/ltk128-images'))
LTKSRC = sys.argv[sys.argv.index('--ltk') + 1] if '--ltk' in sys.argv else None
LTKWORK = os.path.join(B, 'up-ltk')
PORT = 6598
HD = '--hd' in sys.argv
HDROM, HDBASE, HDIMG = (os.path.join(REPO, 'ROMs', 'cmd_hd_bootrom_v2.80.bin'),
                        os.path.join(B, 'cmdhd-base.dhd'), os.path.join(B, 'up-bbs.dhd'))
TEN = [os.path.join(B, f'up-bbs10-{i}.d81') for i in (1, 2)]
TEST, NINE, TMP = (os.path.join(B, n) for n in ('up-bbs.d81', 'up-bbs9.d81', 'up-bbs.tmp'))
# typed letters: PETSCII's lowercase is ASCII's capitals, its capitals $c1-$da
CAP = lambda s: ''.join(chr(ord(c) + 0x80) if c.isupper() else c.upper() for c in s)
MENU = r'Q\)uit:$'


def c1541(*a):
    return subprocess.run(['c1541', *a], capture_output=True, text=True, errors='replace').stdout


def read(disk, name):
    if os.path.exists(TMP):
        os.remove(TMP)
    c1541(disk, '-read', name, TMP)
    return open(TMP, 'rb').read() if os.path.exists(TMP) else None


def text(b):
    return ''.join('\n' if c == 13 else chr(c + 32) if 0x41 <= c <= 0x5a else
                   chr(c - 0x80) if 0xc1 <= c <= 0xda else chr(c) for c in b or b'')


class BBS:
    def __init__(self):
        if _listening(PORT):
            sys.exit(f'up_bbs_test.py: port {PORT} is in use')
        nine = ['-drive9type', '1581', '-9', NINE]
        if HD:
            nine = ['-drive9type', '4844', '-dosCMDHD', HDROM, '-9', HDIMG, '-drive10type', '1581', '-10', TEN[0]]
        args = [*nine, '-ds12c887rtc', '-ds12c887rtcbase', '0xd700',
                '-ds12c887rtcrunning', '-warp']
        if not LTKSRC:
            self.v = X128(['-ntsc', '-drive8type', '1581', *args, '-autostart', TEST + ':boot 128'], port=PORT)
            return
        self.v = X128(['-cartcrt', os.path.join(LTK, 'ltk.crt'), '-drive8type', '0', *args,
                       *(a for i in range(3) for a in (f'-ltkimage{i}', os.path.join(LTKWORK, f'disk{i}.dlk')))], port=PORT)
        t0 = time.time()
        while 'c128 d#08' not in self.v.screen().lower():
            if time.time() - t0 > 100:
                raise SystemExit("FAIL  the Lt. Kernal didn't come up in 128 mode:\n" + self.v.screen())
            time.sleep(2)
        time.sleep(3)
        # the prompt shows the LU: typed too early, the line can be lost
        for _ in range(5):
            self.v.type('\rLU 5\r')
            time.sleep(3)
            if 'lu05' in self.v.screen().lower():
                break
        else:
            raise SystemExit('FAIL  no LU 5:\n' + self.v.screen())
        self.v.type('LOAD"BOOT 128",8\r')
        time.sleep(8)
        self.v.type('RUN\r')

    def rows(self):
        """the screen above the lightbar"""
        return [x.rstrip() for x in self.v.screen(25).split('\n')[:16]]

    def wait(self, want, secs=120):
        """until the last line on the screen matches want, twice"""
        t0, hits = time.time(), 0
        while time.time() - t0 < secs:
            rows = [r for r in self.rows() if r.strip()]
            # (not the copier's rows: im 128 has that text in it)
            if 'SYSTEM ERROR' in ' '.join(rows[-2:]).upper():
                break
            hits = hits + 1 if re.search(want, (rows or [''])[-1], re.I) else 0
            if hits > 1:
                return '\n'.join(rows)
            time.sleep(0.4)
        raise SystemExit(f'FAIL  no "{want}", line {int.from_bytes(self.v.mem("ram00", 0x3b, 2), "little")}:\n' + self.v.screen(25))

    def type(self, t, want, secs=120):
        self.v.type(CAP(t))
        time.sleep(0.6)
        return self.wait(want, secs)

    def logon(self):
        t0 = time.time()
        while 'SYSTEM IDLE' not in self.v.screen(25).upper():
            if time.time() - t0 > 200:
                raise SystemExit('FAIL  no idle screen:\n' + self.v.screen(25))
            time.sleep(1)
        irq7 = next(int(l.split()[2].lstrip('$'), 16) for l in open(os.path.join(REPO, 'asm', 'ml.sym'))
                    if l.split()[:1] == ['irq7'])
        # Loc on, and the lightbar redrawn
        b = self.v.mem('ram00', 0x1300, 1)[0]
        self.v.cmd('bank ram', '> 1300 %02x' % (b | 0x10), '> %04x 01' % (irq7 + 1))
        time.sleep(3)
        self.v.type('I')
        t0, seen = time.time(), None
        while time.time() - t0 < 300:
            time.sleep(1)
            rows = [r.strip().upper() for r in self.rows() if r.strip()]
            last, two = (rows or [''])[-1], ' '.join(rows[-2:])
            if re.search(r'MAIN:$', last):
                return
            if two == seen:
                continue
            seen = two
            self.v.type('PW1\r' if 'PASSWORD' in two else ' ' if 'ANY KEY' in last or 'MORE' in last else
                        '23\r' if 'LINES' in two else '4\r' if 'PACIFIC' in ' '.join(rows) else
                        '\r' if last[-1:] in ('?', ':') else '')
        raise SystemExit('FAIL  no main prompt:\n' + self.v.screen(25))


bad = 0


def check(what, ok):
    global bad
    bad += not ok
    print(('ok    ' if ok else 'FAIL  ') + what, flush=True)


def make(disk, files):
    c1541('-format', 'update,up', 'd81', disk)
    for n, d in files.items():
        open(TMP, 'wb').write(d)
        c1541(disk, '-write', TMP, n + ',s')


def main_hd():
    from dst_test import record
    for f in (HDROM, HDBASE):
        if not os.path.exists(f):
            sys.exit('up_bbs_test.py: --hd needs ' + os.path.relpath(f, REPO))
    shutil.copyfile(HDBASE, HDIMG)
    base = sys.argv[sys.argv.index('--disk') + 1] if '--disk' in sys.argv else os.path.join(B, 'up-base.d81')
    shutil.copyfile(base, TEST)
    c1541(TEST, '-delete', 'i.UP', '-write', os.path.join(B, 'i.UP.prg'), 'i.UP')
    record(TEST, 52, ' 9 \r 1 ')			# System: device 9, partition 1
    first = {'s.up one': b'THE FIRST ONE\r' * 40, 's.up two': b'THE SECOND\r' * 300}
    make(TEN[0], first)
    make(TEN[1], {**first, 's.up one': b'A NEWER ONE\r' * 45})
    b = BBS()

    def update():
        b.type('U', r'a device\?')
        b.type('10\r', r'partition or LU\?')
        b.type('0\r', r'\(Return: all\)\?')
        b.type('\r', MENU)
        b.type('A', r'files\?')
        scr = b.type('Y', MENU, 300)
        print(scr)
        return scr

    def counts(scr, *n):
        return re.search(r'%d updated, +%d already the same, +%d failed' % n, scr) is not None

    try:
        b.logon()
        print('logged on', flush=True)
        b.type('UP\r', MENU)
        check('two added on the HD, none failed', counts(update(), 2, 0, 0))
        b.type('R', r'show all\)\?')
        check('nothing to restore yet', 'No old files to restore' in b.type('s.up one\r', MENU))
        said = b.v.cmd('attach "%s" a' % TEN[1])	# the monitor's numbers are hex
        time.sleep(3)
        if '--verbose' in sys.argv:
            print(said)
        check('the newer one updated, the other the same', counts(update(), 1, 1, 0))
        check('again: both are the same', counts(update(), 0, 2, 0))
        b.type('R', r'show all\)\?')
        b.type('s.up one\r', r'Which\?')
        b.type('1\r', r'kept too\)\?')
        check('restored, it says', 'is the old one again' in b.type('Y', MENU))
        check('then it differs from the newer one', counts(update(), 1, 1, 0))
        scr = b.type('V', MENU)
        print(scr)
        check('the log has the restore', 'restored 1 s up.' in scr)
        b.type('Q', r'Main:$')
        b.v.cmd('quit', resume=False)
        b.v.p.wait(30)
    finally:
        if '--keep' not in sys.argv and b.v.p.poll() is None:
            b.v.stop()
    print(f'{bad} failed' if bad else 'all passed')
    return bool(bad)


def main():
    if HD:
        return main_hd()
    disk = TEST
    if LTKSRC:
        os.makedirs(LTKWORK, exist_ok=True)
        for i in range(3):
            shutil.copyfile(os.path.join(LTKSRC, f'disk{i}.dlk'), os.path.join(LTKWORK, f'disk{i}.dlk'))
        disk = os.path.join(B, 'image128.d81')	# what was installed
    else:
        base = sys.argv[sys.argv.index('--disk') + 1] if '--disk' in sys.argv else os.path.join(B, 'up-base.d81')
        shutil.copyfile(base, TEST)
        c1541(TEST, '-delete', 'i.UP', '-write', os.path.join(B, 'i.UP.prg'), 'i.UP')
    files = {n: read(disk, n) for n in ('i.ver', 'i/MM.ud-download', 'im 128', 'i.CP')}
    new = {n: d + b' new' for n, d in files.items()}
    new['i.CP'] = files['i.CP']			# the same: left alone
    new['i.added'] = new['i.ver']
    args = ['-format', 'update,up', 'd81', NINE]
    for i, (n, d) in enumerate(new.items()):
        open(f'{TMP}{i}', 'wb').write(d)
        args += ['-write', f'{TMP}{i}', n]
    c1541(*args)
    for i in range(len(new)):
        os.remove(f'{TMP}{i}')

    b = BBS()
    try:
        b.logon()
        print('logged on', flush=True)
        b.type('UP\r', MENU)
        b.type('U', r'a device\?')
        b.type('9\r', r'partition or LU\?')
        b.type('0\r', r'\(Return: all\)\?')
        b.type('\r', MENU)
        scr = b.type('L', MENU)
        print(scr)
        check('the list says where each goes', 'i.ver (Module)' in scr and 'im 128 (boot disk)' in scr)
        b.type('A', r'a device\?')
        b.type('8\r', r'partition or LU\?')
        b.type('5\r' if LTKSRC else '0\r', r'files\?')
        scr = b.type('Y', MENU, 900 if LTKSRC else 300)
        print(scr)
        check('4 updated, 1 the same, 0 failed', re.search(r'4 updated, +1 already the same, +0 failed', scr) is not None)
        scr = b.type('R', r'show all\)\?')
        scr = b.type('i.ver\r', r'Which\?')
        check('the old i.ver is listed', re.search(r'1 +i\.ver +\d\d/\d\d/\d\d \d\d:\d\d', scr) is not None)
        b.type('1\r', r'kept too\)\?')
        scr = b.type('Y', MENU)
        check('restored, it says', 'is the old one again' in scr)
        scr = b.type('V', MENU)
        print(scr)
        check('the log is shown', 'restored 5 p up.' in scr)
        if LTKSRC:
            b.type('U', r'a device\?')
            b.type('9\r', r'partition or LU\?')
            b.type('0\r', r'\(Return: all\)\?')
            b.type('\r', MENU)
            b.type('A', r'files\?')
            scr = b.type('Y', MENU, 900 if LTKSRC else 300)
            print(scr)
            check('updated again: only the restored one differs', re.search(r'1 updated, +4 already the same, +0 failed', scr) is not None)
        scr = b.type('Q', r'Main:$')
        check('it says to restart the BBS', 'Restart the BBS' in scr)
        check("the console's window is whole again", b.v.mem('ram00', 0xe5, 1)[0] == 0)
        time.sleep(3)
        b.v.cmd('quit', resume=False)
        b.v.p.wait(30)
    finally:
        if '--keep' not in sys.argv and b.v.p.poll() is None:
            b.v.stop()
    if LTKSRC:
        print(f'{bad} failed' if bad else 'all passed')
        return bool(bad)
    log = [l for l in text(read(TEST, 'update.log,s')).split('\n') if l]
    print('\n'.join('      ' + l for l in log))
    up = [(l[30:], l[13:29]) for l in log if l.startswith('updated ')]
    first = dict(reversed(up))
    for n in ('i/MM.ud-download', 'im 128'):
        check(n + ' is the new one, the old one kept', read(TEST, n) == new[n] and read(TEST, first.get(n, '-')) == files[n])
    check('i.ver is the old one, the new one kept', read(TEST, 'i.ver') == files['i.ver'] and read(TEST, dict(up)['i.ver']) == new['i.ver'])
    check('i.added is there', read(TEST, 'i.added') == new['i.added'])
    check('i.CP was left alone', read(TEST, 'i.CP') == files['i.CP'] and 'i.CP' not in first)
    print(f'{bad} failed' if bad else 'all passed')
    return bool(bad)


if __name__ == '__main__':
    sys.exit(main())
