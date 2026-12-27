#!/usr/bin/env python3
"""setup_test.py: run the new-system setup (i/su.config) on a copy of the
boot disk in x128, taking every default, then watch im boot from the new
configuration.

    tools/setup_test.py [disk.d81] [--cols 40|80] [--out disk.d81] [--drive9 TYPE] [--vice ARG ...] [--keep] [--help]

Copies build/image128.d81 (or the disk given) to build/setup-esc-test.d81,
a test-only disk (or the --out disk), and works on that. (11/06/2026: the
default was build/setup-test.d81, start-image-128.sh's run disk, which a
run without --out replaced with an unconfigured copy.) It presses 1 at im's start-up menu, then Return at every
prompt the setup shows (each takes its default), except the few in
`special` below that want a key, and logs each new line of the setup's frame (the "Part I:
Sysop Information" lines). After "Hit any key", it watches im until its
line number stops changing, and prints the screen and the line it stopped
on. x128 runs in warp mode through the remote monitor on port 6537 (not
6510, which a VICE of your own may have); --keep leaves it running.
--drive9 1571 (say) adds a drive 9 with no disk, for the Drives part's bus
scan; the scan's "Found:" line is logged too. --vice passes one argument
to x128 (repeat it), e.g. --vice -drive9type --vice 4000 --vice -dos4000
--vice <rom> for a CMD FD-4000. x128 has a DS12C887 RTC at $d700, as
start-image-128.sh has, and the Clock part chooses it (5, then base 1).
"""
import os, shutil, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vmon import X128

USAGE = """usage: tools/setup_test.py [disk.d81] [options]

  disk.d81          the disk to set up (a copy of it): default build/image128.d81
  --out disk.d81    the copy to work on: default build/setup-esc-test.d81
                    (test-only; not the run disk, build/setup-test.d81)
  --cols 40|80      the screen: default 40
  --drive9 TYPE     a drive 9 with no disk (1541, 1571, 1581, 4000...) for the
                    Drives part's bus scan; 4844 (or hd) is a CMD HD: a fresh
                    copy of build/cmdhd-base.dhd as build/setup-esc-test.dhd,
                    with ROMs/cmd_hd_bootrom_v2.80.bin (as start-setup.sh -hd)
  --hd-drives LIST  with --drive9 4844: which of Image's drives (1-6) to put
                    on the HD, each at the partition setup suggests: default
                    4,6 (until setup copies files: the build's files are on
                    drive 8, and im loads s.* (1), nm.times (2), e.ecs.main
                    and the other e.* defaults (3) and the modules (5) at boot)
  --disk9 FILE      a disk in drive 9 (a copy of it, build/<--out's name>-9.d81;
                    with --drive9 1581): then --hd-drives is which of Image's
                    drives go on it. A nearly full one makes copies fail
  --disk10 FILE     the same in a 1581, device 10 (build/<--out's name>-10.d81)
  --drives10 LIST   with --disk10: which of Image's drives go on it: default 5
  --until TEXT      once TEXT is on the screen, stop there and leave x128
                    running (e.g. "copying system files"; then
                    tools/copycheck.py checks its passes)
  --ltk LU          boot Image from LU LU of VICE's Lt. Kernal (device 8),
                    not a disk: build/ltk/, after tools/ltk_install.py put
                    the boot disk's files there (LU 5); types "LU n",
                    LOAD"BOOT 128",8 and RUN at the Lt. Kernal's prompt
  --ltk-drives LIST:LU  with --ltk: which of Image's drives (1-6) to put on
                    another LU of the Lt. Kernal (their LU question gets
                    it), so sub.su.copy copies to it: default 1,3:6
  --copy-keys KEYS  when files fail to copy: the keys for the copy's menu,
                    one each time it waits (R re-copy, V view setup.log, G go
                    on, B back to the review): default G
  --keep-log Y|N    the answer to "Keep setup.log?" after it: default Y
  --set D1,D2,...   a distribution set (tools/disksets.py: .d64 or .d81):
                    a copy of each in build/setup-set-N (setup-set-PORT-N
                    with --port), the first booted;
                    drive 8 a 1541 for .d64; at the copy's "Put disk n of x"
                    disk n is attached to drive 8 and a key pressed
  --modem KEYS      the Modem part's answers: the modem (1 tcpser), then what
                    it's connected to (1 user port, 2 SwiftLink; default as
                    it comes): its test looks for it. Give x128 the modem
                    with --vice (tools/vmon.py's Modem). Default: no modem
  --vice ARG        one more argument for x128 (repeat it for more)
  --minutes N       how long the setup may take: default 15 (a disk set's
                    copy from 1541 disks takes longer)
  --keep            leave x128 running at the end (on its monitor port)
  --port N          the x128's remote monitor port: default 6537 (another
                    for a second run at once)
  -h, --help        this list (the notes at the top of the script say more)
"""

repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[1:]
# 11/06/2026: --help; and an option it doesn't know stops it (it was taken
# as the disk's name)
if '-h' in args or '--help' in args:
    print(USAGE, end=''); sys.exit(0)
cols = 40
if '--cols' in args:
    i = args.index('--cols'); cols = int(args[i + 1]); del args[i:i + 2]
out = None
if '--out' in args:
    i = args.index('--out'); out = args[i + 1]; del args[i:i + 2]
drive9 = None
if '--drive9' in args:
    i = args.index('--drive9'); drive9 = args[i + 1]; del args[i:i + 2]
port = 6537
if '--port' in args:
    i = args.index('--port'); port = int(args[i + 1]); del args[i:i + 2]
hddrives = None
if '--hd-drives' in args:
    i = args.index('--hd-drives'); hddrives = args[i + 1]; del args[i:i + 2]
disk9 = None
if '--disk9' in args:
    i = args.index('--disk9'); disk9 = args[i + 1]; del args[i:i + 2]
disk10, drives10 = None, '5'
if '--disk10' in args:
    i = args.index('--disk10'); disk10 = args[i + 1]; del args[i:i + 2]
if '--drives10' in args:
    i = args.index('--drives10'); drives10 = args[i + 1]; del args[i:i + 2]
until = None
if '--until' in args:
    i = args.index('--until'); until = args[i + 1].lower(); del args[i:i + 2]
ltk = None
if '--ltk' in args:
    i = args.index('--ltk'); ltk = int(args[i + 1]); del args[i:i + 2]
ltkdrives = None
if '--ltk-drives' in args:
    i = args.index('--ltk-drives'); ltkdrives = args[i + 1]; del args[i:i + 2]
modem = None
if '--modem' in args:
    i = args.index('--modem'); modem = args[i + 1]; del args[i:i + 2]
vice = []
while '--vice' in args:
    i = args.index('--vice'); vice.append(args[i + 1]); del args[i:i + 2]
keep = '--keep' in args
# 12/01/2026: when files fail to copy, sub.su.copy's menu (R)e-copy, V)iew
# setup.log, G)o on, B)ack to the review) and then "Keep setup.log?":
# --copy-keys RVG presses R, then V, then G, one each time the menu waits;
# --keep-log N answers N. Default: G, and the log kept (Return)
copy_keys = ['G']
if '--copy-keys' in args:
    i = args.index('--copy-keys'); copy_keys = list(args[i + 1].upper()); del args[i:i + 2]
diskset = []
minutes = 15
if '--minutes' in args:
    i = args.index('--minutes'); minutes = int(args[i + 1]); del args[i:i + 2]
if '--set' in args:
    i = args.index('--set'); diskset = args[i + 1].split(','); del args[i:i + 2]
keep_log = None
if '--keep-log' in args:
    i = args.index('--keep-log'); keep_log = args[i + 1].upper()[:1]; del args[i:i + 2]
args = [a for a in args if a != '--keep']
bad = [a for a in args if a.startswith('-')]
if bad or len(args) > 1:
    print('setup_test.py: unknown ' + ('option ' + bad[0] if bad else 'argument ' + args[1]), file=sys.stderr)
    print(USAGE, end='', file=sys.stderr); sys.exit(2)
src = args[0] if args else os.path.join(repo, 'build', 'image128.d81')
disk = out or os.path.join(repo, 'build', 'setup-esc-test.d81')
# never the run disk (start-image-128.sh's), whatever --out says
if os.path.abspath(disk) == os.path.join(repo, 'build', 'setup-test.d81'):
    sys.exit('setup_test.py: build/setup-test.d81 is the run disk: give --out another name')
# 12/21/2026: a disk set: a copy of each, test-only; the first is booted
setcopies = []
if diskset:
    ext = os.path.splitext(diskset[0])[1].lower()
    for n, d in enumerate(diskset, 1):
        c = os.path.join(repo, 'build', 'setup-set-' + (f'{port}-' if port != 6537 else '') + f'{n}{ext}')
        shutil.copyfile(d, c); setcopies.append(c)
    disk = setcopies[0]
else:
    shutil.copyfile(src, disk)
drive8 = '1541' if disk.lower().endswith('.d64') else '1581'

# a DS12C887 RTC at $d700, as start-image-128.sh has (not -ds12c887rtcsave:
# the test leaves the saved RTC alone)
rtc = ['-ds12c887rtc', '-ds12c887rtcbase', '0xd700', '-ds12c887rtcrunning']
# 11/06/2026: a CMD HD needs its boot ROM and an image as well as the type
# (start-setup.sh -hd): a fresh copy of the partitioned base image, test-only
# 11/06/2026: another x128 on the monitor port would be the one this
# drives (its own couldn't listen there): stop instead
# (by listening on it, not connecting: a connection stops that emulator)
import re
import socket
_s = socket.socket()
# (SO_REUSEADDR: a quit x128's old connections, in TIME_WAIT, don't count;
# a listening one still does)
_s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
try:
    _s.bind(('127.0.0.1', port))
except OSError:
    sys.exit('setup_test.py: an x128 already has monitor port %d (another test run?): quit it, or --port another' % port)
finally:
    _s.close()
d9 = ['-drive9type', drive9] if drive9 else []
if disk9:
    copy9 = os.path.splitext(disk)[0] + '-9.d81'
    shutil.copyfile(disk9, copy9)
    d9 += ['-9', copy9]
if disk10:
    copy10 = os.path.splitext(disk)[0] + '-10.d81'
    shutil.copyfile(disk10, copy10)
    d9 += ['-drive10type', '1581', '-10', copy10]
if drive9 in ('4844', 'hd'):
    rom = os.path.join(repo, 'ROMs', 'cmd_hd_bootrom_v2.80.bin')
    base = os.path.join(repo, 'build', 'cmdhd-base.dhd')
    for f in (rom, base):
        if not os.path.exists(f):
            sys.exit('setup_test.py: --drive9 4844 needs ' + os.path.relpath(f, repo))
    hdimg = os.path.join(repo, 'build', 'setup-esc-test.dhd')
    shutil.copyfile(base, hdimg)
    d9 = ['-drive9type', '4844', '-dosCMDHD', rom, '-9', hdimg]
# the drives the Drives part puts on the HD: their Device questions get 9
# (the partition question then keeps the one named like the drive)
labels = ['system', 'e-mail', 'etcetera', 'directory', 'module', 'user']
# 12/21/2026: --hd-drives with any --drive9 (a 1581 with a disk, given
# with --vice -9 --vice disk.d81) puts those drives on device 9 too
if disk9 or drive9 in ('4844', 'hd') or (drive9 and hddrives):
    nums = [int(x) for x in (hddrives or '4,6').split(',') if x.strip()]
    tohd = [labels[n - 1] + ' device:' for n in nums]
    print('drives on device 9:', ', '.join(labels[n - 1] for n in nums))
else:
    tohd = []
to10 = [labels[int(n) - 1] + ' device:' for n in drives10.split(',')] if disk10 else []
if to10:
    print('drives on device 10:', ', '.join(t[:-8] for t in to10))
# 11/13/2026: --ltk: Image boots from an LU of VICE's Lt. Kernal (device 8):
# its drives' LU questions (the Drives part on the Lt. Kernal asks "LU") for
# the drives in --ltk-drives get the other LU
toltk = []
if ltk is not None:
    LTK = os.path.expanduser(os.environ.get('LTK_DIR', '~/Documents/c64/ltkernal/ltk128-images'))
    lw = os.path.join(repo, 'build', 'ltk')
    # each run from the drive images as tools/ltk_install.py left them
    inst = os.path.join(repo, 'build', 'ltk-installed')
    if not os.path.exists(os.path.join(inst, 'disk0.dlk')):
        sys.exit('setup_test.py: --ltk needs build/ltk-installed: run tools/ltk_install.py')
    for f in ('disk0.dlk', 'disk1.dlk', 'disk2.dlk'):
        shutil.copyfile(os.path.join(inst, f), os.path.join(lw, f))
    nums, ltkto = (ltkdrives or '1,3:6').split(':')
    ltkto = int(ltkto)
    toltk = [labels[int(n) - 1] + ' lu:' for n in nums.split(',') if n.strip()]
    print('booting from LU', ltk, 'of the Lt. Kernal; drives on LU', ltkto, ':', ', '.join(t[:-4] for t in toltk))
    v = X128(['-cartcrt', os.path.join(LTK, 'ltk.crt'),
              '-ltkimage0', os.path.join(lw, 'disk0.dlk'), '-ltkimage1', os.path.join(lw, 'disk1.dlk'),
              '-ltkimage2', os.path.join(lw, 'disk2.dlk'), '-drive8type', '0'] + d9 +
             rtc + vice + ['-warp'], cols=cols, wait=2, port=port)
    for _ in range(60):
        if 'c128 d#08' in '\n'.join(r.lower() for r in v.screen().split('\n')):
            break
        time.sleep(2)
    # LOAD, then RUN: BASIC 7's RUN "name" (as DLOAD) puts "0:" before the
    # name, which is LU 0 on a Lt. Kernal
    v.type(f'LU {ltk}\r'); time.sleep(3); v.type('LOAD"BOOT 128",8\r'); time.sleep(8); v.type('RUN\r')
else:
    v = X128(['-drive8type', drive8] + d9 +
             rtc + vice + ['-warp', '-autostart', disk + ':boot 128'], cols=cols, wait=2, port=port)
t0 = time.time()
# 11/06/2026: a crash in this script stops its x128 too (unless --keep), so
# the next run can have port 6537
import atexit
atexit.register(lambda: keep or v.p.poll() is not None or v.p.kill())


def ts():
    return '%6.1f' % (time.time() - t0)


def line():
    return int.from_bytes(v.mem('ram00', 0x3b, 2), 'little')


def rows():
    return [r for r in v.screen(25).split('\n')]


def press(ch):
    v.cmd('bank ram', '> 034a %02x' % ord(ch), '> 00d0 01')


def type_line(s):
    """s and Return into the keyboard buffer (10 keys at most)"""
    k = (s + '\r')[:10]
    v.cmd('bank ram', '> 034a ' + ' '.join('%02x' % ord(c) for c in k), '> 00d0 %02x' % len(k))


def buffer_empty():
    return v.mem('ram00', 0xd0, 1)[0] == 0


def frame():
    """the two lines inside the setup's frame (rows 3-4)"""
    r = rows()
    return tuple(x.strip(' .').strip() for x in r[3:5])


# 1. wait for the start-up menu (im's key loop at 3410), then press 1
deadline = time.time() + 120
while line() != 3410:
    if time.time() > deadline:
        print(ts(), 'never reached the start-up menu; at line', line())
        print('\n'.join(rows())); v.stop(); sys.exit(1)
    time.sleep(1)
print(ts(), 'start-up menu: pressing 1')
press('1')

# 2. the setup: Return at every prompt, until its last one ("Hit any key to
# continue") has been answered. (The line number can't tell: the setup's
# prompts run in im's subroutines too, lines 1-96, 3404 and 3414.)
# Prompts that need a key other than Return, by text on the screen; each
# is answered once.
# The clock: the DS12C887 at $d700, as start-image-128.sh runs x128 (11/06/2026)
special = [*([(q, k, 'modem: ' + k) for q, k in
              zip(('which modem?', 'what is it connected to?'), modem)] if modem else []),
           ('set the image bbs 128 system clock', '5', 'clock menu: 5 (DS12C887)'),
           ('ds12c887 base address', '1', 'DS12C887 base: 1 ($D700)'),
           ]
# The sysop's password (11/06/2026): typed at the Sysop part's Password
# prompt, wrong at "Password again", then both again, matching. Each step
# answers the prompt on the cursor's row (by how it starts: the Password
# prompt shows the current one, PASS, after it, which four DELs clear; the
# keyboard buffer holds 10 keys); the Password item is reached by Return
# (the 5th item)
dels = '\x14' * 4
pw = [('password:', dels + 'pw1', 'password: typing pw1'),
      ('password again:', 'bad', 'password again: typing bad'),
      ('password:', dels + 'pw1', 'password: typing pw1 again'),
      ('password again:', 'pw1', 'password again: typing pw1')]
answered = set()
put_at = 0
zone_at = 0
still = (None, 0)
seen = set(); deadline = time.time() + 60 * minutes   # 11/06/2026: 15 minutes (80 columns on a busy host took 10+)
while time.time() < deadline:
    for x in frame():
        if x and x not in seen:
            seen.add(x); print(ts(), 'frame:', x)
    # 11/06/2026: im's boot under way: the closing "Hit any key" was
    # answered (by a Return pressed before this saw it, on a slow run)
    if any(x.lower().startswith('reading drive configuration') for x in frame()):
        print(ts(), 'im booting: setup is over'); break
    screen = '\n'.join(rows()).lower()
    if until and until in screen:
        print(ts(), 'reached "%s": x128 left running (monitor on port %d)' % (until, port), flush=True)
        os._exit(0)
    for r in screen.split('\n'):
        # the parts' menus (su.pick, 11/06/2026): "1-5, D(one), Return=next item"
        if ('found:' in r or 'return=' in r or 'time zone....' in r or 'to change' in r
                or 'copied' in r or "didn't copy" in r or 'nothing to copy' in r
                or 'modem' in r or 'came back' in r or 'no answer' in r or 'no swiftlink' in r
                or 'lt. kernal' in r or 'use it anyway' in r or 'boot disk' in r
                or r.startswith('to device') or r.startswith('from device') or 'done!' in r) and r.strip() not in seen:
            seen.add(r.strip()); print(ts(), 'screen:', r.strip())
    if ('time zone:' in screen or 'more?' in screen) and screen not in seen:
        seen.add(screen); print(ts(), 'time zone list:')
        print('\n'.join('   |' + r for r in rows()))
    # 12/26/2026: a 128 that has stopped (waiting for good on a drive, as with
    # JiffyDOS's 1541 ROM: docs/packages.md): the same screen and PC for 10
    # minutes of its own time, with a key waiting or none asked for
    pc = re.search(r'\.;([0-9a-f]{4})', v.cmd('r'))
    sw = re.search(r'Stopwatch:\s+(\d+)', v.cmd('sw'))
    if pc and sw:
        now = (screen, pc[1])
        if now != still[0]:
            still = (now, int(sw[1]))
        elif int(sw[1]) - still[1] > 600 * 1022727:
            print(ts(), 'STOPPED at $' + pc[1] + ', line', line(), 'for 10 minutes of the 128\'s time:')
            print('\n'.join(rows()), flush=True)
            sys.exit(3)
    if buffer_empty():
        if 'hit any key to continue' in screen:
            press('\r'); print(ts(), 'Hit any key: pressing Return')
            break
        cur = rows()[v.mem('ram00', 0xeb, 1)[0]].strip().lower()   # tblx: the cursor's row
        # the time zone list's question, on the cursor's row (11/06/2026: a
        # one-time '5' matched on the screen could land on the list's own
        # "<Hit any key>" pause instead, and the zone stayed unset)
        # (not again within 5 seconds: until the 5 is echoed, the row still
        # reads "Which One?", and a second 5 and Return reached im's idle
        # screen after the boot: i/lo.misc's "Activity, Idle or Net Log?")
        if cur.startswith('which one?') and cur.rstrip().endswith('?') and time.time() - zone_at > 5:
            type_line('5'); print(ts(), 'time zone: 5'); zone_at = time.time()
            time.sleep(0.5); continue
        # a drive going on the HD: its Device question (edit mode: the
        # cursor's row is the bare prompt, the answer typed there)
        if cur in tohd:
            tohd.remove(cur); type_line('9'); print(ts(), cur, 'typing 9')
            time.sleep(0.5); continue
        if cur in to10:
            to10.remove(cur); type_line('10'); print(ts(), cur, 'typing 10')
            time.sleep(0.5); continue
        if cur in toltk:
            toltk.remove(cur); type_line(str(ltkto)); print(ts(), cur, 'typing', ltkto)
            time.sleep(0.5); continue
        # the copy's failures menu: a key each time it waits (the line ends
        # at the prompt, nothing typed after it yet)
        # 12/21/2026: a disk set: "Put disk n of x in device 8, then hit a
        # key": disk n attached, then a key (each disk asked for once a time)
        # (on the screen: in 40 columns the prompt wraps, the cursor on
        # its second row)
        put = re.search(r'put disk (\d+) of \d+', screen)
        if setcopies and put and time.time() - put_at > 8:
            put_at = time.time(); n = int(put.group(1)); cur = put.group(0)
            v.cmd(f'attach "{setcopies[n - 1]}" 8'); time.sleep(1); press('\r')
            print(ts(), cur.split(',')[0] + ': attached', os.path.basename(setcopies[n - 1]))
            time.sleep(3); continue
        if copy_keys and cur.rstrip().endswith('ack to the review:'):
            k = copy_keys.pop(0); press(k); print(ts(), 'copy failures menu:', k)
            time.sleep(2); continue
        if keep_log and 'keep setup.log?' in screen.lower() and 'yes' in screen.lower().split('keep setup.log?')[1][:8]:
            press(keep_log); print(ts(), 'keep setup.log?', keep_log); keep_log = None
            time.sleep(2); continue
        if pw and cur.startswith(pw[0][0]) and 'they don' not in cur:
            text, keys, note = pw.pop(0); type_line(keys); print(ts(), note)
            time.sleep(0.5); continue
        for text, key, note in special:
            if text in screen and text not in answered:
                answered.add(text); press(key); print(ts(), note)
                break
        else:
            press('\r')
    time.sleep(0.5)
else:
    print(ts(), 'setup still running after', minutes, 'minutes; at line', line())

# 3. im boots from the new configuration: wait until its line settles
history = []
deadline = time.time() + 240
while time.time() < deadline:
    n = line(); history.append(n)
    if len(history) >= 10 and len(set(history[-10:])) == 1:
        break
    time.sleep(1)
print(ts(), 'im settled at line', history[-1] if history else line())
print('\n'.join(r for r in rows() if r.strip()))
if pw:
    print('password steps not reached:', [p[0] for p in pw])

if keep:
    print('x128 left running (monitor on port %d)' % port)
else:
    v.cmd('quit', resume=False)
    v.p.wait(timeout=30)
    print('disk:', disk)
