#!/usr/bin/env python3
"""pkgcrc.py: run tests/standin/pkgcrc.bas in x128, in 80 and in 40 columns:
++ copier's &,16,2, &,16,4 and &,16,5 on packages tools/mkpkg.py makes
(docs/packages.md). Exits 0 if both runs end in "0 differ".

    asm/build.sh; tools/standin.sh tests/standin/pkgcrc.bas; tools/pkgcrc.py
    tools/pkgcrc.py --cols 80       just one of them

It makes the packages' disk, build/pkgcrc.d81 (device 9): test.pkg, whose
files are lengths that could go wrong (2 bytes, around ++ copier's 254-byte
block, over 64K) and all 256 byte values, then Xmodem-like padding; cut.pkg,
the same cut off in its last file; and zero, a length of 0 with "ok" after it.
The expected CRCs are the packages' own, so Python's and the 128's have to
agree. The copier's blocks are on rows 2-8 and its counters on row 15; the
results scroll in a window between them, with any failures listed again at the
end. The stand-in's disk is copied first, as it writes to it.
"""
import argparse, os, random, shutil, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mkpkg
from vmon import X128

build = os.path.join(mkpkg.REPO, 'build')
standin = os.path.join(build, 'standin-pkgcrc.d81')
disk8, disk9 = os.path.join(build, 'pkgcrc-8.d81'), os.path.join(build, 'pkgcrc.d81')
LENGTHS = (2, 253, 254, 255, 508, 4000, 66000, 700)


def make_disk():
    rnd = random.Random(128)
    contents = [bytes([13, 0])] + [bytes(rnd.randrange(256) for _ in range(n)) for n in LENGTHS[1:]]
    lines = ['n crctest', 't CRC test', 'v 1 1.0', 'k 1']
    for i, data in enumerate(contents):
        lines.append(mkpkg.File('ps'[i % 2], 3, '-', len(data), mkpkg.crc(data),
                                't.%d' % len(data)).line())
    data = mkpkg.pack(mkpkg.Manifest(lines), contents)
    files = {'test.pkg': data + b'\x1a' * 90, 'cut.pkg': data[:-300], 'zero': bytes(3) + b'OK'}
    args = ['c1541', '-format', 'pkgcrc,pk', 'd81', disk9]
    for name, data in files.items():
        path = os.path.join(build, 'pkgcrc-' + name)
        with open(path, 'wb') as f:
            f.write(data)
        args += ['-write', path, name + ',s']
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL)


def run(cols, port, limit):
    shutil.copy(standin, disk8)
    x = X128(['-drive8type', '1581', '-drive9type', '1581', '-9', disk9, '-warp',
              '-autostart', disk8 + ':boot 128'], cols=cols, port=port)
    s = ''
    try:
        end = time.time() + limit
        while time.time() < end and 'differ' not in s:
            time.sleep(2)
            s = x.screen()
    finally:
        x.stop()
    print('%d columns:' % cols)
    print('\n'.join('  ' + line for line in s.split('\n') if line.strip()))
    return ' 0 differ' in s


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--cols', type=int, choices=(40, 80))
    ap.add_argument('--limit', type=int, default=240, help='seconds to wait for a run')
    a = ap.parse_args()
    if not os.path.exists(standin):
        sys.exit(standin + ': run tools/standin.sh tests/standin/pkgcrc.bas first')
    make_disk()
    port = int(os.environ.get('VMON_PORT', '6593'))
    good = [run(cols, port, a.limit) for cols in ((a.cols,) if a.cols else (80, 40))]
    sys.exit(0 if all(good) else 1)


if __name__ == '__main__':
    main()
