#!/usr/bin/env python3
"""ep11_test.py: EP's option 11, C128 Esc Codes, as a caller, in the whole BBS.

    tools/ep11_test.py DISK [--terminal 128|64|ascii] [--cols 40|80]
                       [--user N] [--password PW] [--port N] [--log FILE]

A copy of DISK (a 1581 with a configured BBS: e.data, u.config and e.i.modem)
boots in an x128 with tcpser as its modem (tools/vmon.py's Modem), and this
calls it over telnet, with a terminal of its own (class Terminal) as the
caller's screen:

  128    a Commodore 128 in 128 mode: carries out Esc D, I, Q, P and so on.
         Option 11: off; the test's line 2 vanishes; Yes, on; the visual
         editor (writing e-mail to themselves) gets vesc 1, and its Esc I and Esc D reach the caller as
         the 128's codes; the caller's page is what was typed, and what the
         console shows. Then hang up and call again: still on. 11 again: off.
  64     Commodore graphics, but Esc means nothing to it: line 2 stays; No,
         and it stays off. The editor's Esc I and Esc D send the rows again,
         with no Esc in them, and the page is right all the same.
  ascii  plain ASCII: option 11 refuses, and stays off.

Each is a run of its own; give each a --port to run them at once (the modem
takes --port + 100 and + 19000).

It runs in warp mode, but at normal speed while the BBS answers, while the
caller types and in the editor: in warp the SwiftLink loses the odd byte sent to the BBS. The console's flags are poked as the lightbar would set them:
carrier from Dsr (flag 60), as VICE puts the modem's DCD there, not Dcd (58).
"""
import argparse, os, re, shutil, socket, sys, threading, time

repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(repo, 'tools'))
from vmon import X128, Modem

CHKTBL, VIS = 0x1300, 0x1c03    # the lightbar's flags; ++ visual's "vis", vesc
MARK = '*** End of Text ***'


class Terminal:
    """the caller: a telnet connection and the screen it draws.

    esc: a C128's screen editor (its Esc codes); else Esc is dropped and the
    letter after it shows. ascii: ASCII, not PETSCII"""

    def __init__(self, port, cols, esc=False, ascii=False):
        self.cols, self.esc, self.ascii = cols, esc, ascii
        self.rows = 25
        self.scr = [[' '] * cols for _ in range(self.rows)]
        self.x = self.y = 0
        self.pend = False       # the last byte was Esc
        self.odd = set()        # Esc codes seen that this doesn't carry out
        self.raw, self.iac = bytearray(), 0
        self.saved = False
        self.lock, self.last = threading.Lock(), time.time()
        self.s = socket.create_connection(('127.0.0.1', port), timeout=10)
        self.s.settimeout(0.2)
        self.open = True
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        while self.open:
            try:
                d = self.s.recv(4096)
            except socket.timeout:
                continue
            except OSError:
                break
            if not d:
                break
            with self.lock:
                for b in d:
                    # telnet: IAC and two bytes are dropped, IAC IAC is $ff
                    if self.iac == 0 and b == 255:
                        self.iac = 1
                        continue
                    if self.iac == 1:
                        self.iac = 2 if 251 <= b <= 254 else 0
                        if b != 255:
                            continue
                    elif self.iac == 2:
                        self.iac = 0
                        continue
                    self.raw.append(b)
                    self._put(b)
                self.last = time.time()
        self.open = False

    def _down(self):
        if self.y == self.rows - 1:
            self.scr.pop(0)
            self.scr.append([' '] * self.cols)
        else:
            self.y += 1

    def _char(self, c):
        self.scr[self.y][self.x] = c
        self.x += 1
        if self.x == self.cols:
            self.x = 0
            self._down()

    def _escape(self, c):
        blank, y = [' '] * self.cols, self.y
        if c == 'D':
            self.scr.pop(y); self.scr.append(blank); self.x = 0
        elif c == 'I':
            self.scr.insert(y, blank); self.scr.pop(); self.x = 0
        elif c == 'Q':
            self.scr[y][self.x:] = blank[self.x:]
        elif c == 'P':
            self.scr[y][:self.x + 1] = blank[:self.x + 1]
        elif c == '@':
            self.scr[y][self.x:] = blank[self.x:]
            for r in range(y + 1, self.rows):
                self.scr[r] = blank[:]
        elif c == 'J':
            self.x = 0
        elif c in 'KVWTBGHEFLMNRSUXYZACO':
            self.odd.add(c)     # the 128 has it, but nothing here should send it

    def _put(self, b):
        if self.pend:
            self.pend = False
            return self._escape(chr(b & 0x7f).upper())
        if b == 27:
            self.pend = self.esc
            return
        if b == 13 or (b == 141 and not self.ascii):
            self.x = 0
            if not self.ascii:
                self._down()
        elif b == 10:
            self._down()
        elif self.ascii:
            if b == 8:
                self.x = max(self.x - 1, 0)
            elif b == 12:
                self._clear()
            elif 32 <= b < 127:
                self._char(chr(b))
        elif b == 147:
            self._clear()
        elif b == 19:
            self.x = self.y = 0
        elif b == 17:
            self._down()
        elif b == 145:
            self.y = max(self.y - 1, 0)
        elif b == 29:
            self.x += 1
            if self.x == self.cols:
                self.x = 0
                self._down()
        elif b in (157, 20):
            if self.x or self.y:
                self.x -= 1
                if self.x < 0:
                    self.x, self.y = self.cols - 1, self.y - 1
            if b == 20:
                r = self.scr[self.y]
                del r[self.x]
                r.append(' ')
        elif b == 148:
            r = self.scr[self.y]
            r.insert(self.x, ' ')
            r.pop()
        elif 32 <= b < 128 or b >= 160:
            c = b & 0x7f if b >= 192 else b
            self._char(chr(b + 32) if 65 <= b <= 90 else chr(c) if c < 128 else ' ' if b == 160 else '#')

    def _clear(self):
        self.scr = [[' '] * self.cols for _ in range(self.rows)]
        self.x = self.y = 0

    def lines(self):
        with self.lock:
            return [''.join(r).rstrip() for r in self.scr]

    def text(self):
        return '\n'.join(l for l in self.lines() if l)

    def mark(self):
        return len(self.raw)

    def since(self, m):
        with self.lock:
            return bytes(self.raw[m:])

    def plain(self, m):
        """what came since mark m, as lower-case ASCII text"""
        return ''.join(chr(b & 0x7f if self.ascii or b < 192 else b - 128).lower() for b in self.since(m)
                       if self.ascii or b < 128 or b >= 192)

    def quiet(self, secs=1.5, limit=40):
        end = time.time() + limit
        while time.time() < end and time.time() - self.last < secs:
            time.sleep(0.1)

    def type(self, keys, gap=0.15, again=True):
        """keys: str or PETSCII bytes; letters go as unshifted ones. again:
        not for a key that shows nothing (Esc)"""
        self.warp(False)
        time.sleep(0.3)
        for b in keys.encode('latin-1') if isinstance(keys, str) else keys:
            for _ in range(3):      # sent again if nothing at all comes back
                m = self.mark()
                self.s.sendall(bytes([b]))
                time.sleep(gap)
                end = time.time() + 4
                while self.mark() == m and time.time() < end:
                    time.sleep(0.05)
                if self.mark() != m or not again:
                    break
        time.sleep(0.4)
        self.warp(True)

    def hangup(self):
        self.open = False
        self.s.close()


class Failed(Exception):
    pass


class Run:
    def __init__(self, args):
        self.args, self.t, self.results = args, None, []
        self.warping = self.fast = True
        self.sent = self.read = False

    def check(self, what, ok, more=''):
        self.results.append(bool(ok))
        print('%-58s %s' % (what, 'PASS' if ok else 'FAIL'), flush=True)
        if not ok:
            if more:
                print('      ' + more)
            self.show()

    def save(self):
        """--log: what the caller was sent, a call at a time"""
        if self.args.log and self.t and not self.t.saved:
            with open(self.args.log, 'ab') as f:
                f.write(self.t.since(0))
            self.t.saved = True

    def show(self):
        print('      the caller sees:')
        for i, l in enumerate(self.t.lines() if self.t else []):
            if l:
                print('      %2d|%s' % (i, l))
        print('      the console (BASIC line %d):' % self.line())
        for i, l in enumerate(self.v.screen(25).split('\n')):
            if l.strip():
                print('      %2d|%s' % (i, l.rstrip()), flush=True)

    def warp(self, on):
        on = on and self.fast
        if on != self.warping:
            self.v.cmd('warp ' + ('on' if on else 'off'))
            self.warping = on

    def line(self):
        return int.from_bytes(self.v.mem('ram00', 0x3b, 2), 'little')

    def see(self, what, secs=40):
        """wait for the caller's screen to show text (any of a tuple)"""
        what = (what,) if isinstance(what, str) else what
        end = time.time() + secs
        while time.time() < end:
            s = self.t.text().lower()
            for w in what:
                if w.lower() in s:
                    self.t.quiet(0.8)
                    return w
            if not self.t.open:
                break
            time.sleep(0.2)
        raise Failed('the caller never saw %s' % ' or '.join(repr(w) for w in what))

    def idle(self, secs):
        """the idle screen, for 3 looks running (AutoMaintenance leaves it)"""
        end, n = time.time() + secs, 0
        while time.time() < end:
            n = n + 1 if 'system idle' in self.v.screen(25).lower() else 0
            if n == 3:
                return
            time.sleep(2)
        raise Failed('never got to the idle screen')

    def at(self, prompt, secs, other=None):
        """wait for prompt on the caller's last line; other: a key for any
        question on the way there"""
        end, seen = time.time() + secs, -1
        while time.time() < end:
            self.t.quiet(1.5)
            last = ([l.lower() for l in self.t.lines() if l] or [''])[-1]
            if last.rstrip().endswith(prompt):
                return
            if other and last.rstrip().endswith(('?', ']')) and self.t.mark() != seen:
                self.t.type(other)
                seen = self.t.mark()
            time.sleep(0.3)
        raise Failed('the caller never got to %r' % prompt)

    def flags(self):
        b = self.v.mem('ram00', CHKTBL + 7, 1)[0]
        self.v.cmd('bank ram', '> %04x %02x' % (CHKTBL + 7, (b | 0x10) & ~0x04))

    def call(self):
        """dial, log on, and answer its questions as far as the main prompt"""
        a = self.args
        self.fast = False       # answered at normal speed
        self.warp(False)
        self.t = t = Terminal(a.port + 100, a.cols, esc=a.terminal == '128', ascii=a.terminal == 'ascii')
        t.warp = self.warp
        self.see('DELETE KEY', 90)
        self.fast = True
        t.type(b'\x08' if a.terminal == 'ascii' else b'\x14')
        end, seen, pw = time.time() + 240, -1, False
        while time.time() < end:
            t.quiet(1.2)
            if not t.open:
                raise Failed('the BBS hung up during the logon')
            if t.mark() == seen:
                # nothing new since the last answer: it may have come too soon
                if time.time() - t.last < 12:
                    time.sleep(0.3)
                    continue
            rows = [l.strip().lower() for l in t.lines() if l.strip()]
            last, last2 = (rows or [''])[-1], ' '.join(rows[-2:])
            seen = t.mark()
            if 'main:' in last:
                return
            if a.log_prompts:
                print('  logon: %r' % last2, flush=True)
            if 'password' in last2:
                t.type(a.password + '\r')
                pw = True
            elif 'login id#' in last2 or 'login id' in last2:
                t.type('%d\r' % a.user)
            elif '80 columns' in last:
                t.type('Y' if a.cols == 80 else 'N')
            elif 'ansi color' in last or 'ibm style' in last:
                t.type('N')
            elif 'press return' in ' '.join(rows[-3:]):
                t.type('\r')
            elif 'more?' in last:
                t.type('N')
            elif last.endswith('e-mail:'):
                # Return reads the message this sent; then leave
                t.type('\r' if not self.read and self.sent else 'Q\r')
                self.read = True
            elif 'hit any key' in last:
                t.type(' ')
            elif 'which one' in last:       # the time zone, on a first call
                t.type('4\r')
            elif 'lines' in last2:
                t.type('23\r')
            elif last.endswith(('?', ':', ']', ')', '>')) or time.time() - t.last > 11:
                t.type('\r')
        raise Failed('never got to the main prompt')

    def item(self, name):
        """what the Parameters menu says for an option"""
        for l in self.t.lines():
            m = re.search(re.escape(name.lower()) + r'\s+(\w+)', l.lower())
            if m:
                return m.group(1)
        return ''

    def menu(self):
        self.see('RETURN if OK')
        self.t.quiet(1.5)

    def parameters(self):
        self.t.type('EP\r')
        self.t.quiet(2)
        self.t.type('P')
        self.menu()

    def option(self, n):
        """choose option n; back at the menu, or at the Esc D test"""
        m = self.t.mark()
        self.t.type('%d\r' % n)
        end = time.time() + 40
        while time.time() < end:
            new = self.t.plain(m)
            if 'under 1' in new or 'if ok' in new or 'only with' in new:
                break
            time.sleep(0.2)
        self.t.quiet(1.5)

    def under_test(self):
        """the rows of the Esc D test, from line 1"""
        rows = [l.strip().lower() for l in self.t.lines()]
        i = [n for n, r in enumerate(rows) if r.startswith('1 line one')]
        return rows[i[-1]:i[-1] + 3] if i else []

    def pages(self, want):
        """the caller's page and the console's, against what was typed"""
        self.t.quiet(1.5)
        for _ in range(3):
            got = [l.lower() for l in self.t.lines()][:len(want)]
            con = [l.rstrip().lower() for l in self.v.screen(25).split('\n')][:len(want)]
            if got == con == want:
                break
            time.sleep(1)
        return got, con

    def editor(self, on):
        """write e-mail: 5 lines, delete the third, insert one there"""
        # not WF: from a modem that needs pseudo-local mode (ZZ)
        t, v = self.t, self.v
        t.type('EM\r')
        self.see('E-Mail:')
        t.type('S\r')
        self.see('Send Mail To:')
        t.type(self.args.to.upper() + '\r')
        self.see('Subject:')
        t.type('TEST\r')
        self.see('Carbon Copy?')
        t.type('N')
        self.see(MARK, 90)
        self.fast = False
        self.warp(False)
        t.quiet(2)
        mem = v.mem('ram00', VIS, 4)
        self.check('the visual editor has vesc %d' % on, mem == b'VIS' + bytes([on]), repr(mem))
        names = ['ONE', 'TWO', 'THREE', 'FOUR', 'FIVE']
        for i, w in enumerate(names):
            t.type(w + ('\r' if i < 4 else ''))
            t.quiet(0.5)
        low = [n.lower() for n in names]
        for what, keys, want in (
                ('five lines typed', b'', low + [MARK.lower()]),
                ('Esc D on line 3', b'\x91\x91\x1bD', low[:2] + low[3:] + [MARK.lower()]),
                ('Esc I on line 3', b'\x1bI', low[:2] + [''] + low[3:] + [MARK.lower()])):
            t.type(keys[:-2])
            t.quiet(1)
            m = t.mark()
            t.type(keys[-2:-1], again=False)
            t.type(keys[-1:])
            got, con = self.pages(want)
            self.check('%s: the page' % what, got == con == want,
                       'want %r\n      caller %r\n      console %r' % (want, got, con))
            if keys:
                sent = t.since(m)
                code = b'\x1b' + keys[-1:]
                if on:
                    ok = code in sent.upper()
                else:
                    ok = b'\x1b' not in sent and (b'FOUR' in sent.upper())
                self.check('%s: %s (%d bytes)' % (what, "sent as the 128's Esc code" if on else
                                                 'the rows sent again, no Esc', len(sent)), ok, repr(sent))
        self.onekey(low)

    def onekey(self, low):
        """Ctrl-K, Ctrl-O, Return in a line, Delete at column 1: the text ends
        as it began, one, two, a blank line, four, five"""
        rest = low[3:] + [MARK.lower()]
        for what, keys, want in (
                ('Ctrl-K on the blank line', '\x0b', low[:2] + rest),
                ('Ctrl-O', '\x0f', low[:2] + [''] + rest),
                ('Return in "two"', '\x91\x1d\r', ['one', 't', 'wo', ''] + rest),
                ('Delete at its start', '\x14', ['one', 't wo', ''] + rest),
                ('Delete the space', '\x14', low[:2] + [''] + rest)):
            m = self.t.mark()
            self.t.type(keys)
            got, con = self.pages(want)
            self.check('%s: the page (%d bytes)' % (what, self.t.mark() - m), got == con == want,
                       'want %r\n      caller %r\n      console %r' % (want, got, con))

    def go(self):
        a = self.args
        self.call()
        self.check('logged on as a caller', True)
        self.parameters()
        self.check('option 11 is on the menu, off', self.item('C128 Esc Codes') == 'off')
        if a.terminal == 'ascii':
            m = self.t.mark()
            self.option(11)
            self.check('option 11 refuses an ASCII caller', 'only with commodore' in self.t.plain(m),
                       repr(self.t.since(m)))
            self.menu()
            self.check('and stays off', self.item('C128 Esc Codes') == 'off')
            return
        self.option(11)
        rows = self.under_test()
        if a.terminal == '64':
            self.check('the test: line 2 is still there', rows[1:2] and 'vanish' in ' '.join(rows), repr(rows))
            self.t.type('N')
            self.t.quiet(2)
            self.menu()
            self.check('No: it stays off', self.item('C128 Esc Codes') == 'off')
        else:
            self.check('the test: line 2 vanished, 3 is under 1', rows[1:2] == ['3 line three'], repr(rows))
            self.t.type('Y')
            self.t.quiet(2)
            self.menu()
            self.check('Yes: it goes on', self.item('C128 Esc Codes') == 'on')
        for _ in range(2):              # option 10 to Visual
            if self.item('Text Editor') != 'visual':
                self.option(10)
        self.check('option 10: the visual editor', self.item('Text Editor') == 'visual')
        self.t.type('\r')
        self.see('main:')
        self.editor(int(a.terminal == '128'))
        if a.terminal == '64':
            return
        self.fast = True
        self.warp(True)
        # save the text and send it, then log off, so the account is saved;
        # then call again
        self.t.type(b'\x18')
        self.see('Receipt?', 60)
        self.t.type('N')
        self.at('e-mail:', 60)
        self.check('the message sent', True)
        self.sent = True
        self.t.type('Q\r')
        self.at('main:', 60, 'N')
        # the BBS has let go of the call once it resets the modem ("AT"); tcpser
        # keeps the line up till the caller hangs up, and shows them that
        m = self.t.mark()
        self.t.type('O!\r')
        end = time.time() + 60
        while self.t.open and b'\rat' not in self.t.since(m).lower() and time.time() < end:
            time.sleep(0.5)
        self.check('logged off', not self.t.open or b'\rat' in self.t.since(m).lower(), repr(self.t.since(m)))
        self.save()
        self.t.hangup()
        self.idle(120)
        self.flags()
        self.call()
        # the lines as they were left: line 3 blank
        text = re.sub(rb'[^\r A-Za-z]', b'', self.t.since(0))
        self.check('the next call: the message, as edited', b'ONE\rTWO\r\rFOUR\rFIVE' in text,
                   repr(text[text.find(b'ONE') - 40:][:120]))
        self.parameters()
        self.check('the next call: still on', self.item('C128 Esc Codes') == 'on')
        self.option(11)
        self.menu()
        self.check('11 again: off, without a test', self.item('C128 Esc Codes') == 'off')

    def main(self):
        a = self.args
        disk = os.path.join(repo, 'build', 'ep11-%d.d81' % a.port)
        shutil.copy(a.disk, disk)
        modem = Modem(a.port + 19000, a.port + 100, disk + '.log')
        self.v = X128([*modem.args, '-warp', '-ntsc', '-power60', '-drive8type', '1581',
                       '-ds12c887rtc', '-ds12c887rtcbase', '0xd700', '-ds12c887rtcrunning',
                       '-autostart', disk + ':boot 128'], cols=a.cols, wait=3, port=a.port)
        try:
            self.idle(180)
            self.flags()
            self.go()
        except Failed as e:
            self.check(str(e), False)
        finally:
            self.save()
            if self.t:
                self.t.hangup()
            self.v.stop()
            modem.stop()
            for f in (disk, disk + '.log'):
                if os.path.exists(f):
                    os.remove(f)
        print('%d of %d passed (%s, %d columns)' % (sum(self.results), len(self.results), a.terminal, a.cols))
        return 0 if all(self.results) else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('disk')
    ap.add_argument('--terminal', default='128', choices=('128', '64', 'ascii'))
    ap.add_argument('--cols', type=int, default=80, choices=(40, 80))
    ap.add_argument('--user', type=int, default=1)
    ap.add_argument('--to', default='IMAGE SYSOP', help="the handle the e-mail goes to (the caller's own)")
    ap.add_argument('--password', default='PW1')
    ap.add_argument('--port', type=int, default=6538)
    ap.add_argument('--log', help='add what the caller was sent to this file')
    ap.add_argument('--log-prompts', action='store_true', help="show the logon's prompts as they're answered")
    return Run(ap.parse_args()).main()


if __name__ == '__main__':
    sys.exit(main())
