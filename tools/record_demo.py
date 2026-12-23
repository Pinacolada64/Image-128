#!/usr/bin/env python3
"""record_demo.py: record a movie of the BBS in x128, its keys typed by a script.

    tools/record_demo.py DEMO OUT.mp4 [--disk D81] [--id N] [--password PW]
        [--title TEXT] [--port N] [--frames DIR]
    e.g. tools/record_demo.py lightbar ~/Videos/sub.lightbar.mp4
         tools/record_demo.py mydemo.py mydemo.mp4

DEMO is lightbar (i.test lightbar), columns (i.test calls, 74) or a Python
file of your own. The disk (default build/setup-test.d81) is a configured
1581 system, as tools/setup_test.py leaves one; a copy of it is booted, so
it isn't changed. Account --id (1) is logged on at the console with
--password (PW1), in 80 columns. Anything on that screen is in the movie:
use a test account, not your own.

The movie is silent, 20 frames a second at the BBS's own speed, with a strip
below the screen: the title, and each key as it's pressed. --frames DIR keeps
the frames it's made from (PNG files: also the place to get a still).

A demo file has a function, and a title if you like:

    title = 'Image BBS 128: my demo'
    def demo(b):
        b.run('test lightbar')          # R from Main, class 3, this module
        b.until(r'Which\\W*$')           # wait for this text (a regex)
        b.start()                       # record from here
        b.type('S')                     # keys; caption: the text typed
        b.until('RETURN choose')
        b.settle()                      # wait until the screen stops changing
        b.key(DOWN)                     # one key, captioned CRSR DOWN
        b.type('74\\r', 'option 74')     # another caption; '' for none
        b.wait(2)                       # seconds
                                        # the movie ends when demo() does

How it works: the monitor stops x128 about 20 times a second for a
screenshot, the cycle count and the clock on the status line. The cycles
place each frame between two ticks of the clock (cycles alone run fast: the
CPU is at 2 MHz some of the time). So x128 is slow while it records, and the
movie isn't. Everything goes over one connection to the monitor: x128 can
hang if a connection is dropped in the middle of a command.

Needs x128, ffmpeg and Python's Pillow, and asm/ml.sym (asm/build.sh).
"""
import argparse, json, os, re, runpy, shutil, socket, subprocess, sys, tempfile, time

here = os.path.dirname(os.path.abspath(__file__))
repo = os.path.dirname(here)
sys.path.insert(0, here)
from vmon import X128, PROMPT

HZ = 1022727        # NTSC cycles a second at 1 MHz
FPS = 20
CHKTBL = 0x1300     # chktbl: flag 4 (Loc) is bit 4 of its first byte
CLOCK = 24 * 80     # the status line with the date and time: the last row
CAPTION = 1.1       # seconds a key stays in the strip
DOWN, UP, RIGHT, LEFT, HOME, CLR = '\x11', '\x91', '\x1d', '\x9d', '\x13', '\x93'
NAMES = {DOWN: 'CRSR DOWN', UP: 'CRSR UP', RIGHT: 'CRSR RIGHT', LEFT: 'CRSR LEFT',
         HOME: 'HOME', CLR: 'CLR', '\r': 'RETURN', ' ': 'SPACE'}


def sym(name):
    """an address from asm/ml.sym (asm/build.sh writes it)"""
    for l in open(os.path.join(repo, 'asm', 'ml.sym')):
        m = re.match(r'(\S+)\s*=\s*\$([0-9a-f]+)', l)
        if m and m.group(1) == name:
            return int(m.group(2), 16)
    raise SystemExit(f'record_demo.py: {name} is not in asm/ml.sym')


class Recorder(X128):
    """an x128 on one lasting monitor connection, its frames kept once start()ed"""

    def __init__(self, args, port, frames):
        super().__init__(args, cols=80, wait=3, port=port)
        self.dir, self.recording = frames, False
        self.frames, self.keys, self.cycles = [], [], 0
        for i in range(15):
            try:
                self.s = socket.create_connection(('127.0.0.1', port), timeout=5)
                break
            except OSError:
                if i == 14 or self.p.poll() is not None:
                    self.stop()
                    raise SystemExit("record_demo.py: x128's monitor doesn't answer")
                time.sleep(2)
        self.s.settimeout(0.02)

    def cmd(self, *cmds, resume=True):
        out = b''
        for c in cmds:
            self.s.sendall(c.encode() + b'\n')
            out += self._until_prompt(self.s, b'', 10, quiet=0.015)
        if resume:
            self.s.sendall(b'x\n')
        return out.decode('latin-1')

    # --- frames

    def start(self):
        """record from here"""
        self.tick()
        self.recording = True

    def tick(self, key=None):
        """one frame (if recording) and the cycle count; key: press it too"""
        c, f = ['stopwatch'], None
        if self.recording:
            f = os.path.join(self.dir, '%05d.png' % (len(self.frames) + 1))
            c += [f'screenshot "{f}" 2', 'bank vdc', 'm %04x %04x' % (CLOCK, CLOCK + 47)]
        if key is not None:
            c += ['bank ram', '> 034a %02x' % ord(key), '> 00d0 01']
        out = self.cmd(*c)
        m = re.search(r'Stopwatch:\s*(\d+)', out)
        if m:
            self.cycles = int(m.group(1))
            if f and os.path.exists(f):
                self.frames.append((f, self.cycles, self._clock(out)))
        time.sleep(0.01)

    @staticmethod
    def _clock(out):
        """seconds since midnight (12-hour) from the memory dump, or None"""
        b = []      # 48 bytes: three full lines of 16, then each line's text
        for a, rest in re.findall(r'>C:([0-9a-f]{4})\s+(.*)', out):
            if int(a, 16) >= CLOCK:
                b += [int(x, 16) & 0x7f for x in rest.split()[:16]]
        t = ''.join(chr(c) if 0x20 <= c < 0x40 else 'x' for c in b[:40])
        m = re.search(r'(\d\d?):(\d\d):(\d\d)', t)
        return int(m[1]) % 12 * 3600 + int(m[2]) * 60 + int(m[3]) if m else None

    # --- what a demo uses

    def text(self, rows=16):
        """the screen above the lightbar"""
        return self.screen(rows)

    def wait(self, sec):
        self.tick()
        end = self.cycles + sec * HZ
        while self.cycles < end:
            self.tick()

    def until(self, rx, limit=90):
        """wait until the regex is on the screen (its end: the last text on it)"""
        self.tick()
        end = self.cycles + limit * HZ
        while self.cycles < end:
            if re.search(rx, self.text().rstrip(), re.S):
                return
            for _ in range(3):
                self.tick()
        raise RuntimeError(f'not on the screen after {limit} seconds: {rx}\n{self.text()}')

    def settle(self, quiet=0.6, limit=60):
        """wait until the screen hasn't changed for `quiet` seconds"""
        self.tick()
        since, end, last = self.cycles, self.cycles + limit * HZ, None
        while self.cycles < end:
            now = self.text()
            self.tick()
            if now != last:
                last, since = now, self.cycles
            elif self.cycles - since > quiet * HZ:
                return

    def key(self, k, caption=None, after=0.3):
        """press a key once the one before it has been read; caption '' for none"""
        while self.mem('ram00', 0xd0, 1) != b'\0':
            self.tick()
        self.tick(k)
        caption = NAMES.get(k, k) if caption is None else caption
        if self.recording and caption:
            self.keys.append((self.cycles, caption))
        self.wait(after)

    def type(self, text, caption=None):
        """type text; its caption shows from the first key"""
        if caption is None:
            caption = text.rstrip('\r') or None
        for i, c in enumerate(text):
            self.key(c, caption if i == 0 else '', 0.2)

    def run(self, module):
        """from Main: R, class 3 (a module), its name, the drive and mm as given"""
        self.until(r'MAIN:$')
        for ask, answer in ((None, 'R\r'), (r'Which Class[^:]*:$', '3\r'), (r'Run: i\.$', module + '\r'),
                            (r'Drive:$', '\r'), (r'for mm:$', '\r')):
            if ask:
                self.until(ask)
                self.wait(0.5)
            self.type(answer.upper())

    # --- logging on

    def logon(self, number, password):
        """to Main from a boot in warp mode, as tools/visual_wf.py does it"""
        end = time.time() + 400
        while 'Feedback' not in self.screen(25):
            if time.time() > end:
                raise RuntimeError("it didn't reach the idle screen:\n" + self.screen(25))
            time.sleep(2)
        self.cmd('warp off')    # the idle limit runs out at warp speed
        b = self.mem('ram00', CHKTBL, 1)[0]
        self.cmd('bank ram', '> %04x %02x' % (CHKTBL, b | 0x10), '> %04x 01' % (sym('irq7') + 1))
        seen, asked, end = None, False, time.time() + 400
        while time.time() < end:
            time.sleep(2)
            s = self.text().upper()
            rows = [r.strip() for r in s.split('\n') if r.strip()]
            last, two = rows[-1] if rows else '', ' '.join(rows[-2:])
            if 'MAIN:' in last:
                return
            if last.endswith('INSTANT LOGIN:'):     # again if it was typed too soon
                X128.type(self, 'I')
                asked = True
                continue
            if not asked:
                continue
            if two == seen:
                continue
            seen = two
            if 'LOGIN ID#' in two:
                a = f'{number}\r'
            elif 'PASSWORD' in two:
                a = password.upper() + '\r'
            elif re.search('HIT ANY KEY|PRESS A KEY|MORE', last):
                a = ' '
            elif 'LINES' in two:
                a = '23\r'
            elif 'ZONE' in s or 'PACIFIC' in s:
                a = '4\r'
            elif last[-1:] in ('?', ':'):
                a = '\r'
            else:
                continue
            X128.type(self, a)
        raise RuntimeError("it didn't get to Main:\n" + self.text())


# --- the demos

def lightbar(b):
    def ready():
        b.until(r'Quit.*Which\W*$')
        b.wait(2)
    b.run('test lightbar')
    ready()
    b.start()
    b.wait(1)
    b.type('S')
    b.until('RETURN choose')
    b.settle(1)
    for k in (DOWN, DOWN, DOWN, DOWN, UP, UP, RIGHT, DOWN, DOWN, RIGHT, LEFT, CLR, UP, UP, UP, '\r'):
        b.key(k)
        b.settle()
    b.until('Press a key')
    b.wait(2.5)


def columns(b):
    def list_in(width, yn):
        b.type('74\r', '74: sub.columns')
        b.until(r'Width[^\n]*:$')
        b.wait(0.8)
        b.type(width + '\r', 'width ' + width)
        b.until(r'Numbered[^\n]*$')
        b.wait(1)
        b.key(yn, 'numbered: ' + ('Yes' if yn == 'Y' else 'No'))
        b.wait(3)
        while True:
            b.until(r'(Option:|Hit any key\W)$')
            if b.text().rstrip().endswith('Option:'):
                break
            b.wait(2)
            b.key(' ', 'SPACE (more)')
            b.wait(1.5)
        b.wait(2.5)
    b.run('test calls')
    b.until(r'Option:$')
    b.wait(2)
    b.start()
    b.wait(1)
    for width, yn in (('80', 'Y'), ('80', 'N'), ('40', 'Y')):
        list_in(width, yn)


DEMOS = {'lightbar': (lightbar, 'Image BBS 128: sub.lightbar'),
         'columns': (columns, 'Image BBS 128: sub.columns')}


# --- the movie

def clock_times(frames):
    """a function from a cycle count to seconds, by the clock's ticks. The clock
    stands still while a module loads, then jumps: its reading counts, not
    how often it changed."""
    ticks, day, last = [], 0, None
    for _, cyc, sec in frames:
        if sec is None:
            continue
        if last is not None and sec < last - 6 * 3600:      # past 12:59:59
            day += 12 * 3600
        # (a lesser step back, or a long jump, is a time read half drawn)
        if last is None or sec != last and 0 < sec + day - ticks[-1][1] < 60:
            ticks.append((cyc, sec + day))
            last = sec
    ticks = ticks[1:]       # the first reading isn't a tick
    if len(ticks) < 2:
        print("record_demo.py: no clock on the status line: the movie's speed is approximate")
        return lambda c: c / HZ
    # every 4th: a tick is seen up to a frame late
    points = ticks[::4] + ([ticks[-1]] if (len(ticks) - 1) % 4 else [])

    def seconds(c):
        i = 0
        while i < len(points) - 2 and c > points[i + 1][0]:
            i += 1
        (c0, t0), (c1, t1) = points[i], points[i + 1]
        return t0 + (c - c0) * (t1 - t0) / (c1 - c0)
    return seconds


def movie(frames, keys, title, out):
    from PIL import Image, ImageDraw, ImageFont
    def font(size):
        try:
            return ImageFont.truetype('DejaVuSans.ttf', size)
        except OSError:
            return ImageFont.load_default(size)
    small, big = font(24), font(26)
    at = clock_times(frames)
    times = [at(c) for _, c, _ in frames]
    keys = [(at(c), k) for c, k in keys]
    w, h = Image.open(frames[0][0]).size
    w, h, strip = w * 3 // 4 * 2, int(h * 1.8) * 2, 72      # the VDC's pixels are tall
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-s', f'{w}x{h + strip}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '16',
                          '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out],
                         stdin=subprocess.PIPE)
    i, shown, data = 0, None, b''
    count = int((times[-1] - times[0]) * FPS)
    for n in range(count):
        t = times[0] + n / FPS
        while i + 1 < len(times) and times[i + 1] <= t:
            i += 1
        k = ([''] + [k for kt, k in keys if kt <= t < kt + CAPTION])[-1]
        if shown != (i, k):
            shown = (i, k)
            im = Image.new('RGB', (w, h + strip), (24, 24, 28))
            im.paste(Image.open(frames[i][0]).convert('RGB').resize((w, h), Image.LANCZOS), (0, 0))
            d = ImageDraw.Draw(im)
            d.text((24, h + strip // 2), title, font=small, fill=(170, 170, 180), anchor='lm')
            if k:
                kw = d.textlength(k, font=big)
                d.rounded_rectangle((w - kw - 60, h + 12, w - 20, h + strip - 12), 8, fill=(235, 235, 235))
                d.text((w - kw - 40, h + strip // 2), k, font=big, fill=(20, 20, 20), anchor='lm')
            data = im.tobytes()
        p.stdin.write(data)
    p.stdin.close()
    if p.wait():
        raise SystemExit('record_demo.py: ffmpeg failed')
    print(f'{out}: {count / FPS:.1f} seconds, {os.path.getsize(out) // 1024} KB')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('demo', help='lightbar, columns or a Python file')
    ap.add_argument('out', help='the movie to write (.mp4)')
    ap.add_argument('--disk', default=os.path.join(repo, 'build', 'setup-test.d81'))
    ap.add_argument('--id', type=int, default=1)
    ap.add_argument('--password', default='PW1')
    ap.add_argument('--title')
    ap.add_argument('--port', type=int, default=6541)
    ap.add_argument('--frames', metavar='DIR', help='keep the frames here (a new directory)')
    a = ap.parse_args()
    for need in ('x128', 'ffmpeg'):
        if not shutil.which(need):
            raise SystemExit(f'record_demo.py: {need} is needed')
    try:
        import PIL
    except ImportError:
        raise SystemExit("record_demo.py: Python's Pillow is needed (python3-pil)")
    if not os.path.exists(a.disk):
        raise SystemExit(f'record_demo.py: no {a.disk}: set one up with tools/setup_test.py, or --disk')
    sym('irq7')
    if a.demo in DEMOS:
        demo, title = DEMOS[a.demo]
    elif os.path.exists(a.demo):
        g = runpy.run_path(a.demo, {k: globals()[k] for k in ('DOWN', 'UP', 'RIGHT', 'LEFT', 'HOME', 'CLR')})
        if 'demo' not in g:
            raise SystemExit(f'record_demo.py: {a.demo} has no demo(b)')
        demo, title = g['demo'], g.get('title', 'Image BBS 128')
    else:
        raise SystemExit(f'record_demo.py: no demo {a.demo}: {", ".join(DEMOS)} or a Python file')
    with socket.socket() as s:
        if s.connect_ex(('127.0.0.1', a.port)) == 0:
            raise SystemExit(f'record_demo.py: port {a.port} is in use (another x128?): try --port')
    if a.frames:
        os.makedirs(a.frames)       # not one that's there: its files would mix in
    with tempfile.TemporaryDirectory(prefix='record_demo-') as tmp:
        disk = os.path.join(tmp, 'demo.d81')
        shutil.copyfile(a.disk, disk)
        frames = os.path.abspath(a.frames or tmp)
        b = Recorder(['+saveres', '-ntsc', '-drive8type', '1581', '-ds12c887rtc', '-ds12c887rtcbase', '0xd700',
                      '-ds12c887rtcrunning', '-warp', '-autostart', disk + ':boot 128'], a.port, frames)
        try:
            print('booting', flush=True)
            b.logon(a.id, a.password)
            print('logged on: running the demo', flush=True)
            demo(b)
            b.tick()
        except RuntimeError as e:
            raise SystemExit(f'record_demo.py: {e}')
        finally:
            b.stop()
        if len(b.frames) < 2:
            raise SystemExit("record_demo.py: nothing recorded (the demo didn't call start()?)")
        if a.frames:
            json.dump({'frames': b.frames, 'keys': b.keys}, open(os.path.join(frames, 'frames.json'), 'w'))
        movie(b.frames, b.keys, a.title or title, a.out)


if __name__ == '__main__':
    main()
