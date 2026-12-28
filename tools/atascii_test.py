#!/usr/bin/env python3
"""atascii_test.py: the bytes outmod (asm/modem.asm) sends an Atari caller, with
t.atascii's tables loaded, then an ASCII one, with t.ascii's back
(tests/standin/atascii.bas, through an x128's SwiftLink).

    tools/standin.sh tests/standin/atascii.bas
    tools/atascii_test.py [--port N] [--tcp N]

Every PETSCII code 1-255, each between "<" and ">", against the table
(tools/transtables.py); then reverse: bit 7 of characters, not of control
codes, until Rvs Off or Return.
"""
import argparse, os, shutil, sys, threading, time

repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(repo, 'tools'))
from vmon import X128
from ansiout import listen
from transtables import ascii_tables, atascii_tables


def atascii(codes):
    out, rvs, table = bytearray(), 0, atascii_tables()[1]
    for c in codes:
        if c in (13, 0x92):
            rvs = 0
        if c == 0x12:
            rvs = 0x80
        b = table[c]
        if b:
            out.append(b | (rvs if b < 27 or 32 <= b < 125 else 0))
    return bytes(out)


def ascii_(codes):
    """plain ASCII with line feeds: Return, delete, form feed and what's over
    31; the other control codes send nothing"""
    out, table = bytearray(), ascii_tables()[1]
    for c in codes:
        b = table[c]
        if b == 13:
            out += b'\r\n'
        elif b == 8:
            out += b'\x08 \x08'
        elif b & 0x7f >= 32 or b == 12:
            out.append(b)
    return bytes(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--port', type=int, default=6541)
    ap.add_argument('--tcp', type=int, default=25241)
    args = ap.parse_args()
    disk = os.path.join(repo, 'build', 'atascii-test.d81')
    shutil.copy(os.path.join(repo, 'build', 'standin-atascii.d81'), disk)
    got, stop = bytearray(), threading.Event()
    threading.Thread(target=listen, args=(args.tcp, got, stop), daemon=True).start()
    v = X128(['-warp', '-ntsc', '-drive8type', '1581', '-acia1', '-acia1base', '0xde00', '-acia1irq', '1',
              '-acia1mode', '1', '-myaciadev', '0', '-rsdev1', '127.0.0.1:%d' % args.tcp, '-rsdev1ip232',
              '-rsdev1baud', '19200', '-userportdevice', '0', '-autostart', disk + ':boot 128'],
             cols=40, wait=2, port=args.port)

    def until(value, limit):
        end = time.time() + limit
        while v.mem('ram00', 0x0b01, 1)[0] != value:
            if time.time() > end:
                print(v.screen())
                sys.exit('atascii_test.py: $0b01 never got to %d' % value)
            time.sleep(0.5)
    try:
        until(1, 90)
        time.sleep(1)
        got.clear()
        v.cmd('bank ram', '> 0b00 01')
        until(2, 60)
        time.sleep(1)
    finally:
        v.cmd('quit', resume=False)
        stop.set()
    data = bytes(got).replace(b'\xff\xff', b'\xff')
    codes = [c for i in range(1, 256) for c in (60, i, 62)]
    rvs = [18, 65, 32, 192, 145, 13, 65, 18, 65, 146, 65]
    want = [atascii(codes), atascii(rvs), ascii_(codes), ascii_(rvs)]
    bad = 0
    for name, w in zip(('ATASCII, 1-255', 'ATASCII, reverse', 'ASCII again, 1-255', 'ASCII, reverse'), want):
        g, data = data[:len(w)], data[len(w):]
        at = next((i for i in range(len(w)) if g[i:i + 1] != w[i:i + 1]), None)
        bad += at is not None
        print('%-20s %d bytes: %s' % (name, len(w), 'ok' if at is None else
              'differs at %d: got %r, want %r' % (at, g[max(0, at - 4):at + 6], w[max(0, at - 4):at + 6])))
    print('left over: %r' % data if data else 'nothing left over')
    return 1 if bad or data else 0


if __name__ == '__main__':
    sys.exit(main())
