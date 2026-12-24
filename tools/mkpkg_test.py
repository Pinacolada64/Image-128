#!/usr/bin/env python3
"""mkpkg_test.py: tries tools/mkpkg.py (python3 tools/mkpkg_test.py). Needs
nothing built; the disk test is skipped without c1541."""
import os, re, shutil, subprocess, sys, tempfile, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mkpkg
from mkpkg import Bad

LEVEL = 3
MODULE = b'\x01\x1c' + bytes(range(256)) * 3
LIST = b'^\r^\r\x1a\x00\xff'        # what ends a manifest, inside a file

RECIPE = """# a comment
n demo
t Demo: a Test
v 2 1.1 beta
a Someone
i What it does.
u base 1
f p 5 - i.demo = build/i.demo.prg
f p * - i/lo-demo = build/i.demo.prg
f s * c e.Demo list = list.seq
d 3 k e.demo.top
d 3 - e.demo.tmp
b i.demo = i.demo.old
r ecs DEMO demo 1023 0
r login 1023 o demo Play the demo
m Have fun.
"""


class Case(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)
        os.mkdir(os.path.join(self.dir, 'build'))
        self.put('build/i.demo.prg', MODULE)
        self.put('list.seq', LIST)

    def put(self, name, data):
        path = os.path.join(self.dir, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            f.write(data)
        return path

    def recipe(self, text=RECIPE):
        return mkpkg.read_recipe(self.put('demo.txt', text.encode()), self.dir, LEVEL)

    def package(self):
        manifest, contents, _ = self.recipe()
        return mkpkg.pack(manifest, contents)

    def scan(self, text):
        found = mkpkg.Scan(self.put('i.demo.lbl', text.encode())).found
        return sorted({(action, name) for action, name, _ in found})


class Package(Case):
    def test_round_trip(self):
        m, contents, problems = mkpkg.unpack(self.package())
        self.assertEqual((contents, problems), ([MODULE, MODULE, LIST], []))
        self.assertEqual((m.id, m.release, m.version, m.api), ('demo', 2, '1.1 beta', LEVEL))
        self.assertEqual([f.drive for f in m.files], [5, 5, 3])
        self.assertEqual(m.made, [(3, 'k', 'e.demo.top'), (3, '-', 'e.demo.tmp')])
        self.assertEqual(m.backups, {'i.demo': 'i.demo.old'})

    def test_layout(self):
        # as &,2,3 and ++ copier's &,16,2 read it: lines, then each file's
        # line, its length (3 bytes, low first) and its bytes
        data = self.package()
        self.assertTrue(data.startswith(b'IMAGE PACKAGE 1\rN DEMO\rT \xc4EMO: A \xd4EST\r'))
        line = b'F P 5 - %06d ' % len(MODULE) + b'%04X' % mkpkg.crc(MODULE) + b' I.DEMO\r'
        self.assertIn(b'^\r' + line + len(MODULE).to_bytes(3, 'little') + MODULE + b'F P 5', data)
        self.assertTrue(data.endswith(LIST + b'^\r'))

    def test_crc_is_xmodems(self):
        self.assertEqual(mkpkg.crc(b'123456789'), 0x31c3)

    def test_padding_after_the_end(self):
        self.assertEqual(mkpkg.unpack(self.package() + b'\x1a' * 100)[2], [])

    def test_cut_off_anywhere(self):
        data = self.package()
        for n in range(len(data)):
            with self.assertRaises(Bad, msg='cut at %d' % n):
                mkpkg.unpack(data[:n])

    def test_damaged_file(self):
        data = bytearray(self.package())
        at = data.find(MODULE)
        for bit in range(8):
            broken = bytearray(data)
            broken[at + 100] ^= 1 << bit
            self.assertEqual(len(mkpkg.unpack(bytes(broken))[2]), 1)


class Recipes(Case):
    def test_refused(self):
        for old, new in (
                ('n demo', 'n Demo'), ('n demo', 'n much-too-long'), ('n demo\n', ''),
                ('v 2 1.1 beta', 'v 1.1'), ('t Demo', 't D{emo}'), ('a Someone', 'a ' + 'x' * 78),
                ('a Someone', 'k 1'), ('a Someone', 'z what'),
                ('list.seq', 'none.seq'), ('e.Demo list', 'e.data'), ('e.Demo list', 'demo'),
                ('e.Demo list', 'e.seventeen chars'), ('e.Demo list', 'e.a,b'),
                ('e.Demo list', 'I.DEMO'), ('d 3 k e.demo.top', 'd 3 e.demo.top'),
                ('b i.demo', 'b i.other'), ('b i.demo', 'b e.Demo list'),
                ('i.demo.old', 'e.demo.top'),
                ('r ecs DEMO demo', 'r ecs DEMO other'), ('1023 0', '1024 0'),
                ('r login 1023 o', 'r login 1023 x'), ('r login', 'r idle')):
            self.assertIn(old, RECIPE)
            with self.assertRaises(Bad, msg=new):
                self.recipe(RECIPE.replace(old, new, 1))

    def test_too_short(self):
        for data in (b'', b'x'):
            self.put('list.seq', data)
            self.assertRaises(Bad, self.recipe)
        self.put('list.seq', b'xy')
        self.recipe()


class Scanning(Case):
    def test_im_lines(self):
        self.assertEqual(self.scan('''
3000 dr=3:a$="e.one":gosub 18:a$="e.two":gosub 19:a$=a$+",l,"+chr$(90):gosub 4
3002 a$="e.three,s,r":gosub 4:if e% then b$="four":a$="a":gosub 36
3004 b$="five":gosub 37
'''), [('a', 'e.four'), ('r', 'e.three'), ('s', 'e.two'),
       ('w', 'e.five'), ('w', 'e.one'), ('w', 'e.two')])

    def test_variables(self):
        # rf$ is set by the callers, after the line that uses it
        self.assertEqual(self.scan('''
4000 a$=rf$+",s,w":gosub 4:return
4010 rf$="e.one":gosub 4000:rf$="e.two":gosub 4000
4020 a$="m."+na$+",s,a":gosub 4
'''), [('a', 'm.*'), ('w', 'e.one'), ('w', 'e.two')])

    def test_own_io(self):
        self.assertEqual(self.scan('''
4000 open 6,dv%,6,dr$+"e.log,s,w":open 2,dv%,0,"$"+dr$+"e.*":print#15,"s"dr$"e.old"
4002 print#15,"r"dr$"e.new="dr$"e.tmp":&,60,3,0,s%(0,0),80,dr$+"e.save",dv%
4004 &"gosub 18: a$":rem a$="e.no":gosub 18
' a$="e.no":gosub 18
\tb$="six":a$="w":gosub {$33}6
'''), [('s', 'e.old'), ('s', 'e.tmp'), ('w', 'e.log'), ('w', 'e.new'),
       ('w', 'e.save'), ('w', 'e.six')])

    def test_warnings(self):
        path = self.put('i.demo.lbl', b'3000 a$="e.demo.top":gosub 18:a$="e.extra":gosub 18\n'
                                      b'3002 a$="m."+na$+",s,w":gosub 4\n')
        out = mkpkg.scan_warnings(self.recipe()[0], [path])
        self.assertEqual(len(out), 3)
        self.assertIn('"e.extra"', out[0])
        self.assertIn('"m.*"', out[1])
        self.assertIn('e.demo.tmp', out[2])


class System(Case):
    def test_api_on_the_bbs(self):
        """i.PK's own number for the level is packages/api.txt's"""
        with open(os.path.join(mkpkg.REPO, 'modules', 'i.PK.lbl'), encoding='latin-1') as f:
            self.assertEqual(re.findall(r':ak=([0-9]+)', f.read()), [str(mkpkg.api_read()[0])])

    def test_api(self):
        root = os.path.join(self.dir, 'copy')
        for d in ('asm', 'modules'):
            os.makedirs(os.path.join(root, d))
        shutil.copy(os.path.join(mkpkg.REPO, '3_0-preface.lbl'), root)
        shutil.copy(os.path.join(mkpkg.REPO, 'im 128.bas'), root)
        with open(os.path.join(mkpkg.REPO, 'asm', 'equates.asm'), encoding='latin-1') as f:
            text = f.read()
        path = os.path.join(root, 'asm', 'equates.asm')
        for new, good in ((text, True), (text.replace('idletool= $0aef', 'idletool= $0bef'), False)):
            with open(path, 'w', encoding='latin-1') as f:
                f.write(new)
            if good:
                mkpkg.api_level(root)
            else:
                self.assertRaisesRegex(Bad, 'sym idletool', mkpkg.api_level, root)

    def test_level_in_pk(self):
        """i.PK has the level as a constant, ak"""
        with open(os.path.join(mkpkg.REPO, 'packages', 'api.txt')) as f:
            level = re.search(r'^level (\d+)$', f.read(), re.M)[1]
        with open(os.path.join(mkpkg.REPO, 'modules', 'i.PK.lbl')) as f:
            self.assertIn(':ak=%s\n' % level, f.read())

    @unittest.skipUnless(shutil.which('c1541'), 'no c1541')
    def test_names_as_c1541_writes_them(self):
        disk, names = os.path.join(self.dir, 't.d64'), ['i/GF.wordle', 'e.Demo list', '++ x-1']
        args = ['c1541', '-format', 'test,id', 'd64', disk]
        for name in names:
            args += ['-write', os.path.join(self.dir, 'list.seq'), name]
        subprocess.run(args, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with open(disk, 'rb') as f:
            directory = f.read()[(17 * 21 + 1) * 256:][:256]
        for i, name in enumerate(names):
            self.assertEqual(directory[i * 32 + 5:i * 32 + 21].rstrip(b'\xa0'), mkpkg.petscii(name))


if __name__ == '__main__':
    unittest.main()
