#!/usr/bin/env python3
"""mkpkg.py: build, list, check and extract Image BBS 128 packages (.pkg):
an add-on's files in one file, for the BBS's package manager (the design and
the format: docs/packages.md).

    tools/mkpkg.py build packages/wordle.txt            writes build/wordle.pkg
    tools/mkpkg.py build packages/wordle.txt --from DIR [-o FILE]
    tools/mkpkg.py list build/wordle.pkg                what it is, its files
    tools/mkpkg.py check build/wordle.pkg               every file's CRC
    tools/mkpkg.py extract build/wordle.pkg DIR         its files, into DIR
    tools/mkpkg.py scan modules/i_GF.wordle.lbl         files its code makes
    tools/mkpkg.py api [--from DIR]                     the API level still right?
    tools/mkpkg.py api --update                         record additions
    tools/mkpkg.py api --bump                           a new level

A recipe (packages/<id>.txt) is the package's manifest with two differences:

- an f line has the file on the PC in place of its length and CRC:
      f p 5 - i/GF.wordle = build/i_GF.wordle.prg
  (type, Image drive, flag, name on the BBS = file, from the top of the
  checkout). "*" for the drive goes by the name's prefix (DATA_FILES.md).
- no "image package" line and no k line (the API level): build adds them.

Blank lines and lines starting with # are left out. Build a package's modules
with asm/build.sh first. --from takes the files from another checkout (a
worktree with the add-on's branch), and checks the API level against that
checkout's equates.asm, as its modules were built with it.

"scan" reads a module's source for the files it makes, adds to, scratches,
renames and reads: through im's lines 4, 18, 19, 32, 36 and 37, its own opens,
&,60,3 saves and the command channel. It follows strings only as far as plain
assignments go: "*" is a part it can't tell, and a name that's all "*" is
listed by its line for you to look at. "build" does the same with each build/
module whose .lbl is there, and warns of a file the code makes that has no d
or f line, and of a d line no code seems to make.

The API level (packages/api.txt) says which systems a built module works on.
It has the value of each equates.asm name the modules use, and the im lines
3_0-preface.lbl names. One that's gone or has changed stops "build", until
"api --bump" gives the new set the next level. A new name only needs
"api --update". It can't see a change in what an im line or an & call does:
bump the level by hand for those.

Text is ASCII in the recipe and PETSCII in the package, as {alpha:alt} and
c1541 have it: lowercase $41-$5a, capitals $c1-$da.
"""
import argparse, binascii, fnmatch, glob, os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = os.path.join(REPO, 'packages', 'api.txt')

MAGIC = 'image package 1'
MAXLINE = 79        # &,2 reads 80 characters at most: one left for the Return
MAXFILES = 254      # the installer keeps an answer per file in one string
MINFILE = 2         # a 1581 doesn't end a 1-byte file at its byte: it can't be checked
TYPES = {'p': 'prg', 's': 'seq', 'u': 'usr'}
DRIVES = {1: 'System', 2: 'E-Mail', 3: 'Etcetera', 4: 'Directory', 5: 'Module', 6: 'User'}
# names by prefix, the first that fits (DATA_FILES.md, sub.su.copy's {:drive})
PREFIXES = (('s.', 1), ('nm.times', 3), ('nm.', 2), ('m.', 2), ('f.', 2), ('e.', 3),
            ('today.', 3), ('d.', 4), ('u.', 6), ('i.', 5), ('i/', 5), ('sub.', 5))
# never in a package: the system's own (docs/packages.md, "Installing"), and
# the installer's working file, receipts and log
PROTECTED = re.compile(r'im 128|boot 128|bd\.data|ml\..*|\+\+ .*|e\.(data|access|stats)'
                       r'|u\.(config|index)|pk\.tmp|e\.pk\..*|installer\.log')


class Bad(Exception):
    """what's wrong with a recipe or a package"""


# --- text ------------------------------------------------------------------

def petscii(text):
    out = bytearray()
    for c in text:
        if c.islower() and c.isascii():
            out.append(ord(c) - 32)
        elif c.isupper() and c.isascii():
            out.append(ord(c) + 128)
        elif ' ' <= c <= '@' or c in '[]^':
            out.append(ord(c))
        else:
            raise Bad('no PETSCII for %r in "%s"' % (c, text))
    return bytes(out)


def ascii_(data):
    out = []
    for c in data:
        if 0x41 <= c <= 0x5a:
            out.append(chr(c + 32))
        elif 0xc1 <= c <= 0xda:
            out.append(chr(c - 128))
        elif 0x20 <= c <= 0x40 or c in b'[]^':
            out.append(chr(c))
        else:
            raise Bad('a character that is not text: $%02x' % c)
    return ''.join(out)


def crc(data):
    """Xmodem's: CCITT, $1021, from 0"""
    return binascii.crc_hqx(data, 0)


def blocks(n):
    return (n + 253) // 254


# --- the manifest's lines --------------------------------------------------

def number(text, low, high, what):
    if not re.fullmatch(r'[0-9]+', text) or not low <= int(text) <= high:
        raise Bad('%s: "%s" is not a number from %d to %d' % (what, text, low, high))
    return int(text)


def check_name(name):
    if not 1 <= len(name) <= 16:
        raise Bad('"%s": a file name has 1 to 16 characters' % name)
    if name != name.strip() or re.search(r'[,:*?="@$^]', name):
        raise Bad('"%s": not a name for a CBM file' % name)
    if PROTECTED.fullmatch(name.lower()):
        raise Bad('"%s" is one of the system\'s own files' % name)
    petscii(name)


def drive_for(name):
    for prefix, drive in PREFIXES:
        if name.startswith(prefix):
            return drive
    raise Bad('"%s": no drive goes by that prefix; give its number' % name)


class File:
    """an f line: type, Image drive, flag, length, CRC, name"""

    def __init__(self, type_, drive, flag, length, sum_, name):
        if type_ not in TYPES:
            raise Bad('"%s": file type "%s" is not p, s or u' % (name, type_))
        if flag not in ('-', 'c'):
            raise Bad('"%s": flag "%s" is not - or c' % (name, flag))
        check_name(name)
        if not MINFILE <= length <= 999999:
            raise Bad('"%s" is %d bytes: %d to 999999 can be packed' % (name, length, MINFILE))
        self.type, self.drive, self.flag = type_, drive, flag
        self.length, self.crc, self.name = length, sum_, name

    def line(self):
        return 'f %s %d %s %06d %04x %s' % (self.type, self.drive, self.flag,
                                            self.length, self.crc, self.name)

    @classmethod
    def parse(cls, line):
        m = re.fullmatch(r'f (.) ([1-6]) (.) ([0-9]{6}) ([0-9a-f]{4}) (.+)', line)
        if not m:
            raise Bad('not a file line: "%s"' % line)
        return cls(m[1], int(m[2]), m[3], int(m[4]), int(m[5], 16), m[6])

    def pcname(self):
        return self.name.replace('/', '_') + '.' + TYPES[self.type]


def check_hook(text):
    """an r line's text; returns the module it runs, as named on the disk"""
    kind, _, rest = text.partition(' ')
    if kind == 'ecs':           # command, module, access, credits
        w = rest.split(' ')
        if len(w) != 4 or not 1 <= len(w[0]) <= 7 or not 1 <= len(w[1]) <= 14:
            raise Bad('r ecs: command (7 characters) module (14) access credits')
        number(w[2], 1, 1023, 'r ecs: access')
        number(w[3], 0, 255, 'r ecs: credits')
        return 'i.' + w[1]
    if kind in ('login', 'logoff'):     # access, o or f, module, then its text
        m = re.fullmatch(r'([0-9]+) ([of]) (\S{1,11}) (.{1,16})', rest)
        if not m:
            raise Bad('r %s: access, o (optional) or f (forced), module (11), text (16)' % kind)
        number(m[1], 1, 1023, 'r %s: access' % kind)
        return 'i/lo-' + m[3]
    if kind == 'maint':         # when (days, month, date; i/IM.logon 4370), module
        m = re.fullmatch(r'([0-9]{3})([0-9]{2})([0-9]{2}) (\S{1,11})', rest)
        if not m or int(m[1]) > 255 or int(m[2]) > 12 or int(m[3]) > 31:
            raise Bad('r maint: when (7 digits, 0000000 each night) module (11)')
        return 'i/lo/' + m[4]
    if kind == 'gf':            # module, title
        m = re.fullmatch(r'(\S{1,11}) (.{1,28})', rest)
        if not m:
            raise Bad('r gf: module (11) title (28)')
        return 'i/GF.' + m[1]
    raise Bad('r %s: not ecs, login, logoff, maint or gf' % kind)


class Manifest:
    """the checked lines of a manifest, and what they say"""

    def __init__(self, lines):
        self.lines, self.files = lines, []
        self.id = self.title = self.author = self.release = self.version = self.api = None
        self.info, self.needs, self.made, self.hooks, self.notes = [], [], [], [], []
        self.backups = {}           # name: what an old file of that name becomes
        for line in lines:
            if len(line) > MAXLINE:
                raise Bad('over %d characters: "%s"' % (MAXLINE, line))
            petscii(line)
            if len(line) < 3 or line[1] != ' ' or line != line.rstrip():
                raise Bad('not a manifest line: "%s"' % line)
            self.take(line[0], line[2:], line)
        for what, have in (('n (id)', self.id), ('t (title)', self.title),
                           ('v (version)', self.version), ('k (API level)', self.api)):
            if have is None:
                raise Bad('no %s line' % what)
        if not 1 <= len(self.files) <= MAXFILES:
            raise Bad('%d files: a package has 1 to %d' % (len(self.files), MAXFILES))
        seen = set()
        for name in [f.name for f in self.files] + [n for _, _, n in self.made] + \
                list(self.backups.values()):
            if name.lower() in seen:
                raise Bad('"%s" is there twice' % name)
            seen.add(name.lower())
        names = {f.name.lower() for f in self.files}
        for name in self.backups:
            if not any(f.name == name and f.flag == '-' for f in self.files):
                raise Bad('b %s: no f line (with flag -) has that name' % name)
        for hook, module in self.hooks:
            if module.lower() not in names:
                raise Bad('"r %s" runs %s, which is not in the package' % (hook, module))

    def once(self, attr, value, key):
        if getattr(self, attr) is not None:
            raise Bad('more than one %s line' % key)
        setattr(self, attr, value)

    def take(self, key, text, line):
        if key == 'n':
            if not re.fullmatch(r'[a-z0-9][a-z0-9.-]{0,10}', text):
                raise Bad('n: an id is 1 to 11 of a-z, 0-9, . and -: "%s"' % text)
            self.once('id', text, key)
        elif key == 't':
            self.once('title', text, key)
        elif key == 'a':
            self.once('author', text, key)
        elif key == 'v':
            release, _, shown = text.partition(' ')
            self.once('release', number(release, 1, 9999, 'v: release'), key)
            if not shown:
                raise Bad('v: the release number, then the version to show')
            self.version = shown
        elif key == 'k':
            self.once('api', number(text, 1, 9999, 'k'), key)
        elif key == 'i':
            self.info.append(text)
        elif key == 'u':
            m = re.fullmatch(r'([a-z0-9][a-z0-9.-]{0,10}) ([0-9]+)', text)
            if not m:
                raise Bad('u: an id and its lowest release: "%s"' % text)
            self.needs.append((m[1], number(m[2], 1, 9999, 'u: release')))
        elif key == 'f':
            self.files.append(File.parse(line))
        elif key == 'd':
            m = re.fullmatch(r'([1-6]) ([-k]) (.+)', text)
            if not m:
                raise Bad('d: drive (1-6), k (keep) or -, name: "%s"' % text)
            check_name(m[3])
            self.made.append((int(m[1]), m[2], m[3]))
        elif key == 'b':
            name, _, old = text.partition(' = ')
            check_name(old)
            if name in self.backups:
                raise Bad('b %s: there twice' % name)
            self.backups[name] = old
        elif key == 'r':
            self.hooks.append((text, check_hook(text)))
        elif key == 'm':
            self.notes.append(text)
        else:
            raise Bad('not a manifest line: "%s"' % line)


# --- the package -----------------------------------------------------------

def pack(manifest, contents):
    """the package's bytes: contents are the files' bytes, in order"""
    out = bytearray()
    for line in [MAGIC] + manifest.lines + ['^']:
        out += petscii(line) + b'\r'
    for f, data in zip(manifest.files, contents):
        out += petscii(f.line()) + b'\r' + len(data).to_bytes(3, 'little') + data
    return bytes(out + petscii('^') + b'\r')


class Reader:
    def __init__(self, data):
        self.data, self.at = data, 0

    def line(self):
        end = self.data.find(b'\r', self.at, self.at + MAXLINE + 1)
        if end < 0:
            raise Bad('cut off' if len(self.data) - self.at <= MAXLINE else
                      'no Return within %d characters at byte %d' % (MAXLINE, self.at))
        text = ascii_(self.data[self.at:end])
        self.at = end + 1
        return text

    def take(self, n):
        part = self.data[self.at:self.at + n]
        self.at += len(part)
        return part


def unpack(data):
    """(manifest, contents, problems): a file that fails its CRC is a
    problem; a package that can't be read to its end raises Bad"""
    r = Reader(data)
    if not data.startswith(petscii(MAGIC) + b'\r'):
        raise Bad('not a package: it doesn\'t start with "%s"' % MAGIC)
    r.line()
    lines = []
    while (line := r.line()) != '^':
        lines.append(line)
    manifest = Manifest(lines)
    contents, problems = [], []
    for f in manifest.files:
        try:
            line = r.line()
        except Bad as e:
            raise Bad('%s, before %s' % (e, f.name))
        if line != f.line():
            raise Bad('"%s" where %s should be' % (line, f.name))
        if int.from_bytes(r.take(3), 'little') != f.length:
            raise Bad('%s: its length differs from its file line' % f.name)
        part = r.take(f.length)
        if len(part) < f.length:
            raise Bad('cut off in %s, after %d of its %d bytes' % (f.name, len(part), f.length))
        if crc(part) != f.crc:
            problems.append('%s: its CRC is %04x, not %04x' % (f.name, crc(part), f.crc))
        contents.append(part)
    if r.line() != '^':         # past it: anything (Xmodem's padding)
        raise Bad('no ^ line after the last file')
    return manifest, contents, problems


# --- the API level ---------------------------------------------------------

def equates(root):
    """equates.asm's names and values, as a module has them ({else} of
    {ifdef:direct_rom}, which only the parts in bank 15 define)"""
    values, waiting, skip = {}, {}, False
    with open(os.path.join(root, 'asm', 'equates.asm'), encoding='latin-1') as f:
        for line in f:
            if line.startswith('{ifdef:'):
                skip = True
            elif line.startswith(('{else}', '{endif}')):
                skip = False
            m = re.match(r'\s*(\w+)\s*=\s*([^;]+)', line)
            if m and not skip:
                waiting[m[1]] = m[2].strip()
    moved = True
    while waiting and moved:
        moved = False
        for name, text in list(waiting.items()):
            expr = re.sub(r'\$([0-9a-fA-F]+)', lambda m: str(int(m[1], 16)), text)
            expr = re.sub(r'%([01]+)', lambda m: str(int(m[1], 2)), expr)
            expr = re.sub(r'\b[A-Za-z_]\w*', lambda m: str(values.get(m[0], '?')), expr)
            expr = re.sub(r'\b0+(?=[0-9])', '', expr)
            if re.fullmatch(r'[0-9+*() \t-]+', expr):
                values[name] = eval(expr)
                del waiting[name]
                moved = True
    return values


def api_now(root):
    """the API as root has it: {"sym name": "$value", "line n": "im"}"""
    values, api = equates(root), {}
    used = set()
    for path in glob.glob(os.path.join(root, 'modules', '*.lbl')):
        if os.path.basename(path).startswith('.'):
            continue
        with open(path, encoding='latin-1') as f:
            used.update(re.findall(r'\{sym:(\w+)\}', f.read()))
    for name in used | {k[4:] for k in api_read()[1] if k.startswith('sym ')}:
        if name in values:
            api['sym ' + name] = '$%04x' % values[name]
    with open(os.path.join(root, 'im 128.bas'), encoding='latin-1') as f:
        im = set(re.findall(r'^\s*([0-9]+)', f.read(), re.M))
    with open(os.path.join(root, '3_0-preface.lbl'), encoding='latin-1') as f:
        for n in re.findall(r'^\{assign:\s*([0-9]+)\s*=', f.read(), re.M):
            if n in im:
                api['line ' + n] = 'im'
    return api


def api_read():
    """(level, api) from packages/api.txt"""
    level, api = 0, {}
    if os.path.exists(API):
        with open(API) as f:
            for line in f:
                w = line.split()
                if not w or w[0] == '#':
                    continue
                if w[0] == 'level':
                    level = int(w[1])
                else:
                    api[w[0] + ' ' + w[1]] = w[2]
    return level, api


def api_write(level, api):
    with open(API, 'w') as f:
        f.write('# the API level, and what it stands for: the equates.asm values the\n'
                '# modules use, and the im lines 3_0-preface.lbl names. Written by\n'
                '# tools/mkpkg.py api --update or --bump: not edited by hand.\n'
                'level %d\n' % level)
        for key in sorted(api, key=lambda k: (k.split()[0], k.split()[1].zfill(6)
                                              if k.startswith('line') else k)):
            f.write('%s %s\n' % (key, api[key]))


def api_compare(root):
    """(level, recorded, now, what changed, what's new)"""
    level, old = api_read()
    now = api_now(root)
    changed = ['%s: was %s, now %s' % (k, v, now.get(k, 'gone'))
               for k, v in old.items() if now.get(k) != v]
    return level, old, now, changed, sorted(set(now) - set(old))


def api_level(root):
    level, _, _, changed, _ = api_compare(root)
    if not level:
        raise Bad('no packages/api.txt: make it with "mkpkg.py api --bump"')
    if changed:
        raise Bad('API level %d no longer fits %s:\n  %s\nSee "api --bump" (mkpkg.py --help)'
                  % (level, root, '\n  '.join(changed)))
    return level


# --- the files a module's code makes ----------------------------------------

def statements(path):
    """a module source's BASIC statements: (line in the .lbl, text)"""
    with open(path, encoding='latin-1') as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if line.startswith("'"):
                continue
            # jumps to im are written "gosub {$31}9" in some modules
            line = re.sub(r'\{\$3([0-9])\}', r'\1', line)
            line = re.sub(r'^[0-9]+\s*', '', line)
            part, quoted = '', False
            for piece in re.split(r'("|:|\bthen\b|\belse\b)', line):
                if piece == '"':
                    quoted = not quoted
                if not quoted and piece in (':', 'then', 'else'):
                    yield n, part.strip()
                    part = ''
                else:
                    part += piece
                if not quoted and re.match(r'\s*rem\b', part):
                    part = ''
                    break
            if part.strip():
                yield n, part.strip()


def split_args(text):
    """text at its commas, but not those in quotes or brackets"""
    out, depth, quoted = [''], 0, False
    for c in text:
        if c == '"':
            quoted = not quoted
        elif not quoted:
            depth += (c == '(') - (c == ')')
            if c == ',' and depth == 0:
                out.append('')
                continue
        out[-1] += c
    return out


class Scan:
    """the files a module's code makes (w), adds to (a), scratches (s) and
    reads (r): self.found, [(action, name, line)]"""

    MANY = 16       # a variable with more values than this is "*"

    def __init__(self, path):
        self.found, self.all, self.here = [], {}, {}
        code = list(statements(path))
        for _ in range(3):      # every value each string variable is given
            for n, text in code:
                self.assign(n, text, True)
        for n, text in code:
            if not self.assign(n, text, False):
                self.files(n, text)

    def assign(self, n, text, learn):
        m = re.match(r'([a-z][a-z0-9]*\$)\s*=(.*)', text)
        if not m:
            return False
        values = self.expand(m[2], n)
        if learn:
            self.all.setdefault(m[1], set()).update(values)
        self.here[m[1]] = (n, values)
        return True

    def expand(self, expr, n):
        """the strings expr can be, "*" for what can't be told"""
        out = {''}
        expr = re.sub(r'[a-z]+\$?\((?:[^()"]|"[^"]*"|\([^()]*\))*\)', '?',
                      ''.join(p if i % 2 else p.replace('?', ' ')
                              for i, p in enumerate(re.split(r'("[^"]*"?)', expr))))
        for part in re.findall(r'"[^"]*"?|[a-z][a-z0-9]*\$|[^\s"+;]+', expr):
            if part[0] == '"':
                values = {part.strip('"')}
            elif part == 'dr$':
                values = {''}
            elif part in self.here and (part in ('a$', 'b$') or self.here[part][0] == n):
                values = self.here[part][1]
            else:
                values = self.all.get(part, {'*'})
            out = {re.sub(r'\*+', '*', a + b) for a in out for b in values or {'*'}}
            if len(out) > self.MANY:
                out = {'*'}
        return out

    def add(self, action, name, n):
        name = re.sub(r'^([0-9*]+:)', '', name).strip()
        if name and (action, name, n) not in self.found:
            self.found.append((action, name, n))

    def opened(self, text, n):
        """a name as open takes it: name,type,mode (or name,l,length)"""
        name, _, how = text.partition(',')
        how = how.split(',')
        if how[0] == 'l' or how[-1] == 'w':
            self.add('w', name, n)
        elif how[-1] == 'a':
            self.add('a', name, n)
        else:
            self.add('r', name, n)

    def files(self, n, text):
        m = re.search(r'\b(?:gosub|goto)\s*([0-9]+)$', text)
        line = int(m[1]) if m else 0
        # print#15,"s"dr$a$ and print#15,"r"dr$new$"="old$
        command = re.match(r'print#\s*[0-9a-z]+\s*,\s*("[sr][0-9:]*".*)', text)
        if line in (4, 18, 19, 36, 37, 32):
            for a in self.expand('a$', n):
                if line == 4:
                    self.opened(a, n)
                elif line == 18:
                    self.add('w', a, n)
                elif line == 19:
                    self.add('s', a, n)
                elif line == 32:
                    self.opened('m.*,s,' + a, n)
                else:
                    for b in self.expand('b$', n):
                        self.opened('e.%s,s,%s' % (b, 'w' if line == 37 else a), n)
        elif command:
            for value in self.expand(command[1], n):
                if value[0] == 's':
                    self.add('s', value[1:], n)
                elif '=' in value:
                    new, old = value[1:].split('=', 1)
                    self.add('w', new, n)
                    self.add('s', old, n)
        elif re.match(r'open\b', text):
            args = split_args(text)
            if len(args) > 3 and not args[3].strip().startswith('"$'):
                for value in self.expand(','.join(args[3:]), n):
                    self.opened(value, n)
        elif re.match(r'&,60,3,', text):
            for value in self.expand(split_args(text)[-2], n):
                self.add('w', value, n)


def scan_warnings(manifest, paths):
    """what the modules' code makes that the manifest doesn't say, and back"""
    made, out = {}, []
    for path in paths:
        for action, name, n in Scan(path).found:
            if action in 'wa' and name != '*':
                made.setdefault(name.lower(), '%s line %d' % (os.path.basename(path), n))
    listed = [f.name.lower() for f in manifest.files] + [n.lower() for _, _, n in manifest.made]
    for name, where in made.items():
        if not PROTECTED.fullmatch(name) and \
                not any(fnmatch.fnmatchcase(have, name) for have in listed):
            out.append('%s makes "%s", which has no d or f line' % (where, name))
    for _, _, name in manifest.made:
        if paths and not any(fnmatch.fnmatchcase(name.lower(), m) for m in made):
            out.append('d line "%s": no module seems to make it' % name)
    return out


# --- the commands ----------------------------------------------------------

def source_of(root, built):
    """a build/ file's module source, if it has one"""
    m = re.fullmatch(r'build/(.+)\.prg', built)
    lbl = m and os.path.join(root, 'modules', m[1] + '.lbl')
    return lbl if lbl and os.path.exists(lbl) else None


def stale(root, built):
    """is a build/ file older than its module source?"""
    lbl = source_of(root, built)
    return lbl and os.path.getmtime(lbl) > os.path.getmtime(os.path.join(root, built))


def read_recipe(path, root, level):
    """(manifest, contents, the modules' sources)"""
    lines, contents, sources = [], [], []
    with open(path, encoding='utf-8') as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip()
            if not line or line.startswith('#'):
                continue
            try:
                if line[0] in '^k' or line == MAGIC:
                    raise Bad('build adds this line itself: "%s"' % line)
                if line.startswith('f '):
                    m = re.fullmatch(r'f (\S) ([1-6*]) (\S) (.+?) = (.+)', line)
                    if not m:
                        raise Bad('f: type drive flag name = file: "%s"' % line)
                    drive = drive_for(m[4]) if m[2] == '*' else int(m[2])
                    source = os.path.join(root, m[5])
                    if not os.path.isfile(source):
                        raise Bad('no file %s (asm/build.sh builds the modules)' % source)
                    with open(source, 'rb') as g:
                        data = g.read()
                    if stale(root, m[5]):
                        print('mkpkg.py: warning: %s is older than its source: run asm/build.sh'
                              % m[5], file=sys.stderr)
                    line = File(m[1], drive, m[3], len(data), crc(data), m[4]).line()
                    contents.append(data)
                    if source_of(root, m[5]):
                        sources.append(source_of(root, m[5]))
            except Bad as e:
                raise Bad('line %d: %s' % (n, e))
            lines.append(line)
            if line.startswith('v '):
                lines.append('k %d' % level)
    return Manifest(lines), contents, sources


def show(m, size):
    print('%s %s (release %d)%s' % (m.title, m.version, m.release,
                                    ', by ' + m.author if m.author else ''))
    print('id %s, API level %d, %d bytes' % (m.id, m.api, size))
    for text in m.info:
        print('  ' + text)
    for id_, release in m.needs:
        print('needs %s, release %d or later' % (id_, release))
    print('files:')
    for f in m.files:
        print('  %-16s %s  %-9s %6d bytes %4d blocks  %04x%s' % (
            f.name, TYPES[f.type], DRIVES[f.drive], f.length, blocks(f.length), f.crc,
            '  (kept on an upgrade)' if f.flag == 'c' else ''))
    print('  %d files, %d blocks' % (len(m.files), sum(blocks(f.length) for f in m.files)))
    for name, old in m.backups.items():
        print('an old %s becomes %s' % (name, old))
    for flag, text in (('k', 'makes, kept on removal: '), ('-', 'makes, removed with it: ')):
        names = [name for _, f, name in m.made if f == flag]
        if names:
            print(text + ', '.join(names))
    for text, _ in m.hooks:
        print('hook: ' + text)
    for text in m.notes:
        print('then: ' + text)


def read_package(path):
    with open(path, 'rb') as f:
        data = f.read()
    return unpack(data) + (len(data),)


def cmd_build(a):
    root = os.path.abspath(a.root)
    manifest, contents, sources = read_recipe(a.recipe, root, api_level(root))
    out = a.output or os.path.join(REPO, 'build', manifest.id + '.pkg')
    data = pack(manifest, contents)
    m, again, problems = unpack(data)       # what the BBS will read
    if problems or again != contents or m.lines != manifest.lines:
        raise Bad('the package does not read back as it was written')
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, 'wb') as f:
        f.write(data)
    show(m, len(data))
    print('wrote ' + os.path.relpath(out))
    for text in scan_warnings(manifest, sources):
        print('mkpkg.py: warning: ' + text, file=sys.stderr)


def cmd_scan(a):
    for path in a.source:
        names, unknown = {}, set()
        for action, name, n in Scan(path).found:
            if name == '*':
                unknown.add(n)
            else:
                names.setdefault(name, {}).setdefault(action, []).append(n)
        print(os.path.basename(path) + ':')
        for name in sorted(names):
            print('  %-18s %s' % (name, '; '.join(
                '%s %s' % (what, ', '.join(map(str, names[name][key])))
                for key, what in (('w', 'made'), ('a', 'added to'), ('s', 'scratched'),
                                  ('r', 'read')) if key in names[name])))
        if unknown:
            print('  a name it can\'t tell: line ' + ', '.join(map(str, sorted(unknown))))


def cmd_list(a):
    m, _, problems, size = read_package(a.package)
    show(m, size)
    report(problems)


def cmd_check(a):
    m, _, problems, _ = read_package(a.package)
    report(problems)
    print('%s %s: %d files, all good' % (m.title, m.version, len(m.files)))


def report(problems):
    if problems:
        raise Bad('\n'.join(problems))


def cmd_extract(a):
    m, contents, problems, _ = read_package(a.package)
    report(problems)
    paths = [os.path.join(a.dir, f.pcname()) for f in m.files]
    for path in paths:
        if os.path.exists(path):
            raise Bad('%s is already there' % path)
    os.makedirs(a.dir, exist_ok=True)
    for path, data in zip(paths, contents):
        with open(path, 'xb') as f:
            f.write(data)
        print(path)


def cmd_api(a):
    level, old, now, changed, new = api_compare(os.path.abspath(a.root))
    if a.bump:
        api_write(level + 1, now)
        print('API level %d: %d names and lines' % (level + 1, len(now)))
    elif changed:
        raise Bad('changed since API level %d:\n  %s\nModules built before this won\'t work '
                  'with it: "api --bump"' % (level, '\n  '.join(changed)))
    elif a.update:
        api_write(level, now)
        print('API level %d: %d added' % (level, len(new)))
    else:
        print('API level %d fits' % level +
              (', new: %s ("api --update")' % ', '.join(new) if new else ''))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('build')
    p.add_argument('recipe')
    p.add_argument('--from', dest='root', default=REPO, metavar='DIR')
    p.add_argument('-o', '--output')
    p.set_defaults(run=cmd_build)
    for name, run in (('list', cmd_list), ('check', cmd_check), ('extract', cmd_extract)):
        p = sub.add_parser(name)
        p.add_argument('package')
        if name == 'extract':
            p.add_argument('dir')
        p.set_defaults(run=run)
    p = sub.add_parser('scan')
    p.add_argument('source', nargs='+')
    p.set_defaults(run=cmd_scan)
    p = sub.add_parser('api')
    p.add_argument('--from', dest='root', default=REPO, metavar='DIR')
    g = p.add_mutually_exclusive_group()
    g.add_argument('--update', action='store_true')
    g.add_argument('--bump', action='store_true')
    p.set_defaults(run=cmd_api)
    a = ap.parse_args()
    try:
        a.run(a)
    except (Bad, OSError) as e:
        sys.exit('mkpkg.py: %s' % e)


if __name__ == '__main__':
    main()
