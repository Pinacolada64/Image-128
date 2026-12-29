#!/usr/bin/env python3
"""bbs_auto.py: play through the BBS by rules ("when this prompt shows, type
this"), logging every row that appears. For a BBS that's already running in
x128 (tools/bbs_session.py boot DISK).

    tools/bbs_auto.py [-p PORT] [-t SECS] RULES.py [MORE_RULES.py...]

-p: x128's monitor port (6590, or BBS_PORT); -t: give up after SECS (300).

A rules file is Python that sets Q, a dict: a regular expression, looked for
in the screen's last row in lowercase, and the replies to it, one each time it
shows; the last one repeats. \\r is Return, None stops:

    Q = {r'main:': ['R\\r', None],            # R the first time, then stop
         r'which class': ['3\\r'],
         r'your command, lord': ['?\\r', 'L\\r', 'Q\\r'],
         r'more\\?': ['Y']}

The first rule that matches is used, and the files' rules in the order given,
so a file of general rules goes last: tools/bbs_auto_empire.py has Empire's.
SPACE = [regex, count] presses the space bar while the last row matches, up to
count times (to stop a battle, or a long list).

A prompt that wraps ends in a short row (or a few rows, in 40 columns): a last
row of 3 characters or less is read with the one above it, and one no rule
matches, after a few seconds, with the two above it.

The log: seconds, then a new row, or <keys> typed. Exit status: 0 stopped by a
rule, 1 a prompt with no rule (it's shown, with BASIC's line), 2 out of time.

Only new rows are logged, so one that's on the screen already doesn't show
again. In warp mode, rows that scroll by between two looks at the screen can be
missed: a row not in the log may still have been printed.
"""
import argparse, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vmon import X128

WRAPPED = 5     # seconds an unanswered row waits before it's read with those above
UNKNOWN = 90    # and before giving up (a module's load, or 24 records read, is quiet)
# each look stops the 128 for a moment: many a second, and the BBS crawls. So
# they're further apart the longer nothing changes
FIRST, LONGEST = .2, 2
AGAIN = 10      # seconds before a screen the last keys didn't change is answered again


def load(files):
    """the files' rules and SPACE: an earlier file's come first"""
    rules, space = [], None
    for f in files:
        ns = {}
        with open(f) as h:
            exec(compile(h.read(), f, 'exec'), ns)
        rules += [(re.compile(k), list(r)) for k, r in ns.get('Q', {}).items()]
        if space is None and 'SPACE' in ns:
            space = [re.compile(ns['SPACE'][0]), ns['SPACE'][1]]
    return rules, space


def match(rules, text):
    return next(((k, r) for k, r in rules if k.search(text)), None)


def is_answer(row, prompt):
    """is row the prompt last answered, with its answer? (what's typed
    replaces a .No. or .Yes. default: "Again? .No." is then "Again? No")"""
    start = re.sub(r'\.(no|yes)\.$', '', prompt, flags=re.I).rstrip()
    return bool(start) and row != prompt and row.startswith(start)


def candidates(rows, quiet, answered=''):
    """what the rules are tried on: the last row (with the one above, if it's
    short), then, if nothing has matched for a while, the last three as one:
    only those below the prompt already answered"""
    if not rows or is_answer(rows[-1], answered):
        return []
    out = [rows[-1] if len(rows[-1].strip()) > 3 else ' '.join(rows[-2:])]
    if quiet >= WRAPPED:
        new = []
        for r in reversed(rows[-3:]):
            if is_answer(r, answered):
                break
            new.insert(0, r.strip())
        out.append(' '.join(new))
    return [t.lower() for t in out]


def play(v, rules, space, secs):
    t0 = time.time()
    prev, last, echo, answered = [], None, None, ''
    before, sent = None, t0     # the screen the last keys answered, and when
    since, pause = t0, FIRST

    def log(s):
        print('%4d %s' % (time.time() - t0, s), flush=True)

    def key(k):
        v.cmd('bank ram', *('> %04x %02x' % (0x34a + j, ord(c)) for j, c in enumerate(k[:10])),
              '> 00d0 %02x' % len(k[:10]))

    while time.time() - t0 < secs:
        rows = [r for r in v.screen(16).split('\n') if r.strip()]
        for r in rows:
            if r not in prev:
                log(r)
        prev = rows
        tail = rows[-1] if rows else ''
        if space and space[1] > 0 and space[0].search(tail.lower()):
            space[1] -= 1
            key(' '); log('    <space>')
            time.sleep(.2)
            continue
        if rows != last:            # still printing
            last, since, pause = rows, time.time(), FIRST
            time.sleep(pause)
            continue
        quiet = time.time() - since
        hit = None
        # our own keys, echoed after the prompt, aren't a prompt to answer
        # nor is the screen just answered, till the 128 acts on it
        if not (echo and tail.replace(' ', '') == echo) and not (rows == before and time.time() - sent < AGAIN):
            for text in candidates(rows, quiet, answered):
                hit = hit or match(rules, text)
        if hit and v.mem('ram00', 0xd0, 1)[0] == 0:     # the last keys were read
            k, replies = hit
            a = replies.pop(0) if len(replies) > 1 else replies[0]
            if a is None:
                log('=== stopped: ' + k.pattern)
                return 0
            log('    <%s>' % repr(a)[1:-1])
            key(a)
            echo = (tail + a.strip()).replace(' ', '') if a.strip() else None
            answered, last = tail, None
            before, sent = rows, time.time()
            time.sleep(1.2)
            continue
        if quiet >= UNKNOWN:
            log('=== no rule for this prompt (BASIC line %d): %s'
                % (int.from_bytes(v.mem('ram00', 0x3b, 2), 'little'), tail))
            return 1
        time.sleep(pause)
        pause = min(pause * 1.5, LONGEST)
    log('=== out of time')
    return 2


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('-p', '--port', type=int, default=int(os.environ.get('BBS_PORT', 6590)))
    p.add_argument('-t', '--time', type=float, default=300)
    p.add_argument('rules', nargs='+')
    a = p.parse_args()
    v = X128.__new__(X128)      # attach to the one that's running
    v.port = a.port
    sys.exit(play(v, *load(a.rules), a.time))
