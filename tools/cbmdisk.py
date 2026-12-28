#!/usr/bin/env python3
"""cbmdisk.py: read and write the files of a .d64 (1541) or .d81 (1581)
disk image, REL files included (c1541 can't read or write those).

    from cbmdisk import Disk
    d = Disk.blank('d64', 'image 128 1/6', 'ib')   # formatted by c1541
    src = Disk.open('build/image128.d81')
    for f in src.files():                          # CbmFile: name, type, data, reclen
        d.add(f)
    d.save('build/image128-disk-1-of-6.d64')

A blank disk comes from c1541 -format, so its header and BAM are the DOS's
own; this only allocates blocks in the BAM, writes the chains and adds the
directory entries. A REL file gets its side sectors (and on a 1581 its
super side sector), so the DOS can position in it: each side sector has
its number in the group, the record length, the group's six side sectors
and up to 120 data blocks; a 1581's super side sector points at the first
side sector of each group of six. Blocks go on the tracks nearest the
directory first, ten sectors apart on a 1541 (its interleave), one apart on
a 1581, as the DOS lays them out.

Names are bytes as on the disk (PETSCII); Disk.files() decodes them as
latin-1 and add() encodes them back, so a name round-trips unchanged.
"""
import os, subprocess, tempfile

TYPES = {'del': 0, 'seq': 1, 'prg': 2, 'usr': 3, 'rel': 4}
TYPE_NAMES = {v: k for k, v in TYPES.items()}


class CbmFile:
    def __init__(self, name, type, data, reclen=0):
        self.name, self.type, self.data, self.reclen = name, type, bytes(data), reclen

    def blocks(self, kind):
        """the blocks it takes on a disk of this kind (side sectors too)"""
        n = max(1, -(-len(self.data) // 254))
        if self.type == 'rel':
            ss = -(-n // 120)
            n += ss + (1 if kind == 'd81' else 0)
        return n

    def __repr__(self):
        return f'CbmFile({self.name!r}, {self.type}, {len(self.data)} bytes)'


class Disk:
    def __init__(self, kind, image):
        self.kind = kind
        self.img = bytearray(image)
        if kind == 'd64':
            self.tracks, self.dirtrack = 35, 18
            self.bam_t, self.bam_s, self.dir_s = 18, 0, 1
            self.interleave, self.dir_interleave = 10, 3
        else:
            self.tracks, self.dirtrack = 80, 40
            self.bam_t, self.bam_s, self.dir_s = 40, 1, 3
            self.interleave, self.dir_interleave = 1, 1

    # ---- making and opening
    @classmethod
    def blank(cls, kind, name, id):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'blank.' + kind)
            subprocess.run(['c1541', '-format', f'{name},{id}', kind, p],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return cls(kind, open(p, 'rb').read())

    @classmethod
    def open(cls, path):
        kind = 'd81' if path.lower().endswith('.d81') else 'd64'
        return cls(kind, open(path, 'rb').read())

    def save(self, path):
        open(path, 'wb').write(self.img)

    # ---- geometry
    def spt(self, t):
        if self.kind == 'd81':
            return 40
        return 21 if t <= 17 else 19 if t <= 24 else 18 if t <= 30 else 17

    def off(self, t, s):
        if not (1 <= t <= self.tracks and 0 <= s < self.spt(t)):
            raise ValueError(f'block {t}/{s} is off the disk')
        if self.kind == 'd81':
            return ((t - 1) * 40 + s) * 256
        return (sum(self.spt(x) for x in range(1, t)) + s) * 256

    def block(self, t, s):
        o = self.off(t, s)
        return self.img[o:o + 256]

    def put(self, t, s, data):
        assert len(data) == 256
        o = self.off(t, s)
        self.img[o:o + 256] = data

    # ---- BAM: (block, offset) of a track's entry: the free count, then
    # the bitmap (a bit set: the sector is free)
    def bam_entry(self, t):
        if self.kind == 'd64':
            return self.off(18, 0) + 4 + 4 * (t - 1)
        if t <= 40:
            return self.off(40, 1) + 0x10 + 6 * (t - 1)
        return self.off(40, 2) + 0x10 + 6 * (t - 41)

    def is_free(self, t, s):
        e = self.bam_entry(t)
        return bool(self.img[e + 1 + s // 8] & (1 << (s % 8)))

    def take(self, t, s):
        e = self.bam_entry(t)
        if not self.is_free(t, s):
            raise ValueError(f'block {t}/{s} is in use')
        self.img[e + 1 + s // 8] &= ~(1 << (s % 8)) & 0xff
        self.img[e] -= 1

    def free_blocks(self):
        return sum(self.img[self.bam_entry(t)] for t in range(1, self.tracks + 1)
                   if t != self.dirtrack)

    def track_order(self):
        d = self.dirtrack
        order = []
        for i in range(1, self.tracks):
            for t in (d - i, d + i):
                if 1 <= t <= self.tracks:
                    order.append(t)
        return order

    def alloc(self, near=None):
        """a free block, ten (or one) sectors on from `near` on its track if
        that's free, else the first free one nearest the directory"""
        if near:
            t, s = near
            n = self.spt(t)
            for i in range(n):
                c = (s + self.interleave + i) % n
                if self.is_free(t, c):
                    self.take(t, c)
                    return t, c
        for t in self.track_order():
            for c in range(self.spt(t)):
                if self.is_free(t, c):
                    self.take(t, c)
                    return t, c
        raise OSError('disk full')

    # ---- the directory
    def dir_blocks(self):
        t, s, seen = self.dirtrack, self.dir_s, set()
        while t and (t, s) not in seen:
            seen.add((t, s))
            yield t, s
            b = self.block(t, s)
            t, s = b[0], b[1]

    def entries(self):
        for t, s in self.dir_blocks():
            b = self.block(t, s)
            for i in range(8):
                yield t, s, i * 32, b[i * 32:i * 32 + 32]

    def chain(self, t, s):
        """the data of a chain from t/s"""
        out, seen = bytearray(), set()
        while t:
            if (t, s) in seen:
                raise ValueError('the chain loops')
            seen.add((t, s))
            b = self.block(t, s)
            if b[0]:
                out += b[2:]
            else:
                out += b[2:b[1] + 1]
            t, s = b[0], b[1]
        return bytes(out)

    def files(self):
        """the closed PRG, SEQ, USR and REL files, in directory order"""
        out = []
        for t, s, o, e in self.entries():
            typ = e[2]
            if not typ & 0x80 or (typ & 7) not in (1, 2, 3, 4):
                continue
            name = bytes(e[5:21]).rstrip(b'\xa0').decode('latin-1')
            kind = TYPE_NAMES[typ & 7]
            out.append(CbmFile(name, kind, self.chain(e[3], e[4]),
                               e[23] if kind == 'rel' else 0))
        return out

    def names(self):
        return [f.name for f in self.files()]

    def name(self):
        if self.kind == 'd64':
            b = self.block(18, 0)[0x90:0xa0]
        else:
            b = self.block(40, 0)[4:20]
        return bytes(b).rstrip(b'\xa0').decode('latin-1')

    def set_name(self, name):
        """name as ASCII, written in PETSCII as c1541 -format does (12/21/2026:
        written as it was, 'image' read as 'IMAGE' on the 128)"""
        n = name.swapcase().encode('latin-1')[:16].ljust(16, b'\xa0')
        o = self.off(18, 0) + 0x90 if self.kind == 'd64' else self.off(40, 0) + 4
        self.img[o:o + 16] = n

    def free_slot(self):
        """(t, s, offset) of an unused directory entry, adding a directory
        block on the directory track when they're all used"""
        last = None
        for t, s, o, e in self.entries():
            if e[2] == 0:
                return t, s, o
            last = (t, s)
        t, s = last
        nt, ns = self.dirtrack, None
        n = self.spt(nt)
        for i in range(1, n):
            c = (s + self.dir_interleave * i) % n if self.kind == 'd64' else (s + i) % n
            if self.is_free(nt, c):
                ns = c
                break
        if ns is None:
            raise OSError('directory full')
        self.take(nt, ns)
        b = bytearray(self.block(t, s))
        b[0], b[1] = nt, ns
        self.put(t, s, b)
        nb = bytearray(256)
        nb[1] = 0xff
        self.put(nt, ns, nb)
        return nt, ns, 0

    # ---- writing a file
    def write_chain(self, data):
        """data in a chain of blocks; their t/s in order"""
        chunks = [data[i:i + 254] for i in range(0, len(data), 254)] or [b'']
        blocks, prev = [], None
        for _ in chunks:
            prev = self.alloc(prev)
            blocks.append(prev)
        for i, c in enumerate(chunks):
            b = bytearray(256)
            if i + 1 < len(blocks):
                b[0], b[1] = blocks[i + 1]
            else:
                b[0], b[1] = 0, len(c) + 1
            b[2:2 + len(c)] = c
            self.put(*blocks[i], b)
        return blocks

    def write_side_sectors(self, data_blocks, reclen):
        """the side sectors for a REL file's data blocks; returns the t/s the
        directory entry points at (the super side sector on a 1581)"""
        groups_of = [data_blocks[i:i + 120] for i in range(0, len(data_blocks), 120)]
        if self.kind == 'd64' and len(groups_of) > 6:
            raise OSError('REL file too big for a 1541')
        ss = []
        prev = data_blocks[-1]
        for _ in groups_of:
            prev = self.alloc(prev)
            ss.append(prev)
        for i, blocks in enumerate(groups_of):
            g = i // 6
            group = ss[g * 6:g * 6 + 6]
            b = bytearray(256)
            if i + 1 < len(ss):
                b[0], b[1] = ss[i + 1]
            else:
                b[0], b[1] = 0, 16 + 2 * len(blocks) - 1
            b[2], b[3] = i % 6, reclen
            for j, (t, s) in enumerate(group):
                b[4 + 2 * j], b[5 + 2 * j] = t, s
            for j, (t, s) in enumerate(blocks):
                b[16 + 2 * j], b[17 + 2 * j] = t, s
            self.put(*ss[i], b)
        if self.kind == 'd64':
            return ss[0], len(ss)
        sup = self.alloc(ss[-1])
        b = bytearray(256)
        b[0], b[1], b[2] = ss[0][0], ss[0][1], 0xfe
        for g in range(0, len(ss), 6):
            k = g // 6
            b[3 + 2 * k], b[4 + 2 * k] = ss[g]
        self.put(*sup, b)
        return sup, len(ss) + 1

    def add(self, f):
        if f.name in self.names():
            raise ValueError(f'{f.name!r} is on the disk already')
        need = f.blocks(self.kind)
        if need > self.free_blocks():
            raise OSError(f'no room for {f.name!r}: {need} blocks, {self.free_blocks()} free')
        slot = self.free_slot()
        blocks = self.write_chain(f.data)
        n = len(blocks)
        side = (0, 0)
        if f.type == 'rel':
            if not f.reclen:
                raise ValueError(f'{f.name!r}: a REL file needs its record length')
            side, k = self.write_side_sectors(blocks, f.reclen)
            n += k
        t, s, o = slot
        b = bytearray(self.block(t, s))
        e = bytearray(30)
        e[0] = 0x80 | TYPES[f.type]
        e[1], e[2] = blocks[0]
        e[3:19] = f.name.encode('latin-1')[:16].ljust(16, b'\xa0')
        e[19], e[20] = side
        e[21] = f.reclen if f.type == 'rel' else 0
        e[28], e[29] = n & 0xff, n >> 8
        b[o + 2:o + 32] = e
        self.put(t, s, b)
