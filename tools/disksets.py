#!/usr/bin/env python3
"""disksets.py: the distribution disk sets, from the build's boot disk and
Image BBS 3.0's data disk.

    tools/disksets.py [--release ZIP] [--build DIR] [--pkg FILE ...]

--pkg puts another package (tools/mkpkg.py build) on the 1581 set's disk 2,
beside those two; it can be given more than once.

Writes, in build/:
  image128-disk-1-of-2.d81   the boot disk (build/image128.d81, renamed)
  image128-disk-2-of-2.d81   3.0's data files (MASTER D2: the s. and e.
                             files), and image-tests.pkg, a
                             package for the BBS's PK: the test modules
                             (i.test*, i/test*, from build/features.d81).
                             Also today-hist.pkg, Today in History, which
                             asm/build.sh makes (packages/today-hist.txt)
  image-tests.pkg            the same package, by itself
  image128-disk-N-of-X.d64   the same files on 1541 disks, by kind: boot
                             and setup, networking, login, sysop, the main
                             modules, the other i/ modules, then 3.0's s.
                             and e. files
  image128-today.d64         today-hist.pkg on a 1541 disk of its own, to
                             install with PK. Not one of the numbered disks,
                             so setup never asks for it
  disksets.txt               what's on each disk

Each disk's name is "image 128 N/X": setup's file copy (sub.su.copy)
reads it, copies the disk's files, and asks for the next one, then for
disk 1 again. "++ copier" and "++ 2", which the copy loads from the disk
in the drive, are on every disk.

From 3.0's data disk: every s. and e. file and nm. file that the boot disk
hasn't got (the boot disk's own e.lightbar, e.ecs.main... are the 128's),
not "read me", not e.errmsg (nothing opens it), and not the today. files
(they're in today-hist.pkg).
The release is ~/Documents/c64/image30-231231.zip (asm/build.sh's
RELEASE_ZIP in ImageBBS3); without it, the sets have no 3.0 data and a
warning says so.
"""
import argparse, os, re, sys, time, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mkpkg
from cbmdisk import CbmFile, Disk

D2 = 'MASTER D2 231231.d81'
# 3.0's files not taken: nothing opens e.errmsg (DATA_FILES.md)
SKIP30 = {'e.errmsg'}
# disk 2's package (docs/packages.md): its lines but for the f lines
PKG_ID = 'image-tests'
PKG_LINES = ['n ' + PKG_ID, 't Image 128 Tests', 'a Image BBS 128',
             'i Test modules: the & calls, the clocks and clock rate, Esc codes and the',
             'i lightbar.']
PKG_NOTES = ['m To run the tests: R at the main prompt, class 3, tests.']
# packages made from recipes (packages/), in build/ already
PACKAGES = ['today-hist']
D64_ENTRIES = 144   # 18 directory blocks of 8
D81_ENTRIES = 296


def show(raw):
    """a disk name as text: PETSCII's unshifted letters lower case"""
    out = []
    for ch in raw:
        c = ord(ch)
        if 0x41 <= c <= 0x5a:
            out.append(chr(c + 32))
        elif 0xc1 <= c <= 0xda:
            out.append(chr(c - 0x80))
        else:
            out.append(ch)
    return ''.join(out)


# the 1541 set's groups, in order: (title, test on the shown name). A file
# goes in the first group whose test it passes
NET = re.compile(r'^(\+\+ (net|path|netsub|netlist)|i\.nm/|i/nm\.|i/im\.netmail|i/lo-net|'
                 r'i/sm\.(netfile|scan netlog|conmenu))', re.I)
# not needed to boot or to run setup, so with the other modules: disk 1 is full
LATER = {'++ xmodem', '++ punter', '++ chatmode', '++ visual'}
GROUPS = [
    ('Boot and setup', lambda n: bool(re.match(r'^(boot 128|ml\.|im 128|sub\.|i/su\.|\+\+ |e\.|s\.|nm\.)', n))
        and not NET.match(n) and n not in LATER),
    ('Networking', lambda n: bool(NET.match(n))),
    ('Login', lambda n: n.startswith('i/lo')),
    ('Sysop', lambda n: bool(re.match(r'^i/(im|sm)\.', n, re.I))),
    ('Main modules', lambda n: n.startswith('i.')),
    ('Other modules', lambda n: n.startswith('i/')),
    ('3.0 system files', lambda n: n.startswith('s.')),
    ('3.0 etcetera files', lambda n: True),
]
# on every disk: the copy loads them from the disk in the drive
EVERY = ('++ copier', '++ 2')


def group_of(name, from30):
    if from30:
        return 6 if name.startswith('s.') else 7
    for i, (_, test) in enumerate(GROUPS[:6]):
        if test(name):
            return i
    return 5


def pack(files, kind, cap, entries, every):
    """the 1541 set: groups in order, a group that doesn't fit what's left
    starting a new disk (one bigger than a disk goes on as far as it must);
    networking has a disk of its own (as Image 1.2's disks had). Each disk: a list of (group, file)"""
    ev = sum(f.blocks(kind) for f in every)
    room = lambda d: cap - ev - sum(f.blocks(kind) for _, f in d)
    disks = [[]]
    byg = {}
    for g, f in files:
        byg.setdefault(g, []).append(f)
    for g in sorted(byg):
        fs = byg[g]
        size = sum(f.blocks(kind) for f in fs)
        cur = disks[-1]
        fits = size <= room(cur) and len(cur) + len(fs) + len(every) <= entries
        if cur and (g in (1, 2) or not fits):   # networking on a disk of its own
            disks.append([])
        for f in fs:
            cur = disks[-1]
            if f.blocks(kind) > room(cur) or len(cur) + 1 + len(every) > entries:
                disks.append([])
            disks[-1].append((g, f))
    return disks


def package(tests):
    """the test modules' package: its bytes, and how many files"""
    lines, contents = [], []
    for f in tests:
        name = show(f.name)
        data = bytes(f.data)
        lines.append(mkpkg.File(f.type[0], mkpkg.drive_for(name), '-', len(data),
                                mkpkg.crc(data), name).line())
        contents.append(data)
    # the version is the release's number and the build's date
    head = PKG_LINES[:2] + [f'v 1 {time.strftime("%Y-%m-%d")}', f'k {mkpkg.api_level(mkpkg.REPO)}']
    manifest = mkpkg.Manifest(head + PKG_LINES[2:] + lines + PKG_NOTES)
    made = mkpkg.pack(manifest, contents)
    _, back, problems = mkpkg.unpack(made)
    if problems or back != contents:
        sys.exit(f'disksets.py: {PKG_ID}.pkg does not read back: {problems}')
    return made, len(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--release', default=os.path.expanduser('~/Documents/c64/image30-231231.zip'))
    ap.add_argument('--build', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build'))
    ap.add_argument('--pkg', action='append', default=[], metavar='FILE',
                    help="another package for the 1581 set's disk 2")
    a = ap.parse_args()
    extra = []
    for p in [os.path.join(a.build, n + '.pkg') for n in PACKAGES] + a.pkg:
        if not os.path.exists(p):
            sys.exit(f'disksets.py: no {p}: tools/mkpkg.py build makes it')
        with open(p, 'rb') as h:
            data = h.read()
        _, _, problems = mkpkg.unpack(data)
        if problems:
            sys.exit(f'disksets.py: {p}: {problems}')
        extra.append(CbmFile(mkpkg.petscii(os.path.basename(p)).decode('latin-1'), 'seq', data))
    build = os.path.abspath(a.build)
    boot = Disk.open(os.path.join(build, 'image128.d81'))
    ours = boot.files()
    have = {show(f.name) for f in ours}

    data30 = []
    if os.path.exists(a.release):
        with zipfile.ZipFile(a.release) as z:
            d2 = os.path.join(build, 'release30', D2)
            os.makedirs(os.path.dirname(d2), exist_ok=True)
            open(d2, 'wb').write(z.read(D2))
        for f in Disk.open(d2).files():
            n = show(f.name)
            if re.match(r'^(s|e|nm)\.', n) and n not in have and n not in SKIP30:
                data30.append(f)
    else:
        print(f'disksets.py: no {a.release}: the sets have no 3.0 data files', file=sys.stderr)

    every = [f for f in ours if show(f.name) in EVERY]
    if len(every) != len(EVERY):
        sys.exit(f'disksets.py: {", ".join(EVERY)} not all on image128.d81')
    report = []

    # the 1581 set: the boot disk, renamed, and 3.0's data
    for old in os.listdir(build):
        if re.match(r'image128-disk-\d+-of-\d+\.d(64|81)$', old):
            os.remove(os.path.join(build, old))
    d1 = Disk.open(os.path.join(build, 'image128.d81'))
    d1.set_name('image 128 1/2')
    d1.save(os.path.join(build, 'image128-disk-1-of-2.d81'))
    d2 = Disk.blank('d81', 'image 128 2/2', 'ib')
    tests = [f for f in Disk.open(os.path.join(build, 'features.d81')).files()
             if re.match(r'^i[./]test', show(f.name))]
    made, count = package(tests)
    open(os.path.join(build, PKG_ID + '.pkg'), 'wb').write(made)
    pkg = CbmFile(mkpkg.petscii(PKG_ID + '.pkg').decode('latin-1'), 'seq', made)
    for f in every + data30 + [pkg] + extra:
        d2.add(f)
    d2.save(os.path.join(build, 'image128-disk-2-of-2.d81'))
    report.append('1581 set:')
    report.append(f'  image128-disk-1-of-2.d81  the boot disk: {len(ours)} files, {d1.free_blocks()} blocks free')
    report.append(f'  image128-disk-2-of-2.d81  3.0\'s data files ({len(data30)} files), {PKG_ID}.pkg (the tests: {count} files){"".join(", " + show(f.name) for f in extra)}, {d2.free_blocks()} blocks free')

    # the 1541 set
    files = [(group_of(show(f.name), False), f) for f in ours if show(f.name) not in EVERY]
    files += [(group_of(show(f.name), True), f) for f in data30]
    disks = pack(files, 'd64', 664, D64_ENTRIES, every)
    x = len(disks)
    report.append(f'1541 set ({x} disks; ++ copier and ++ 2 on each):')
    for i, content in enumerate(disks, 1):
        d = Disk.blank('d64', f'image 128 {i}/{x}', 'ib')
        fs = [f for _, f in content]
        for f in every + fs:
            d.add(f)
        name = f'image128-disk-{i}-of-{x}.d64'
        d.save(os.path.join(build, name))
        groups = []
        for g, _ in content:
            if GROUPS[g][0] not in groups:
                groups.append(GROUPS[g][0])
        report.append(f'  {name}  {", ".join(groups)}: {len(fs) + len(every)} files, {d.free_blocks()} blocks free')

    # Today in History for a 1541, apart from the set: PK installs it, and
    # setup would copy nothing from it (a .pkg has no drive to go to)
    today = next(f for f in extra if show(f.name) == 'today-hist.pkg')
    d = Disk.blank('d64', 'image 128 today', 'ib')
    d.add(today)
    d.save(os.path.join(build, 'image128-today.d64'))
    report.append('For a 1541, optional (install it with PK):')
    report.append(f'  image128-today.d64  Today in History: today-hist.pkg, {d.free_blocks()} blocks free')
    open(os.path.join(build, 'disksets.txt'), 'w').write('\n'.join(report) + '\n')
    print('\n'.join(report))


if __name__ == '__main__':
    main()
