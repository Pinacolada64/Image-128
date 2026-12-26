#!/usr/bin/env python3
"""release.py: the files for a GitHub release, ready to look over. It
publishes nothing.

    tools/release.py VERSION [--no-build] [--allow-dirty]
    tools/release.py v1.0-alpha.1

Builds everything (asm/build.sh and "make manual", at the same time), then
writes in build/release/VERSION/:

  image128-VERSION-1581.zip   the disk sets (tools/disksets.py), each with
  image128-VERSION-1541.zip   a README.txt that lists its disks. The 1541
                              set's has Today in History's disk too
                              (image128-today.d64), if the build made one
  Image128-Sysop-Manual.pdf, Image128-Programmers-Reference.pdf
  SHA256SUMS.txt
  notes.md                    docs/releases/VERSION.md, with @VERSION@ and
                              @COMMIT@ filled in

and prints the command that would make a draft pre-release of them. It stops
if there are changes or new modules that aren't committed, VERSION isn't the
version in asm/equates.asm, a disk is missing from a set, or the sets have
no Image BBS 3.0 files.

--no-build     package what's in build/ already: only to try this script
--allow-dirty  go on with uncommitted changes: only to try this script
"""
import argparse, glob, hashlib, os, re, shutil, subprocess, sys, time, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cbmdisk import Disk
from disksets import show

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(REPO, 'build')
MANUALS = ['Image128-Sysop-Manual.pdf', 'Image128-Programmers-Reference.pdf']
SETS = {'1581': 'd81', '1541': 'd64'}
SITE = 'https://pinacolada64.github.io/Image-128/'
# disks that aren't numbered, so setup doesn't ask for them; disksets.txt
# lists each one the build made
OPTIONAL = {'1541': ['image128-today.d64']}

README = """Image BBS 128 {version}: the disk set for a {drive}

This is alpha software: test on copies of your disks.

{disks}

To start: put disk 1 in the drive and type RUN "BOOT 128" on a Commodore 128
in 128 mode, then press 1 at the start-up menu to set up a new system. Setup
asks for the other numbered disks. "Setting up a new system" in the Sysop's
Manual has the details: {site}

Found a problem? https://github.com/Pinacolada64/Image-128/issues/new/choose

Built from commit {commit}.
"""


def git(*args):
    return subprocess.run(['git', '-C', REPO, *args], capture_output=True, text=True, check=True).stdout.strip()


def source_version():
    """asm/equates.asm's version as a tag: 1.0 and " alpha 1" are v1.0-alpha.1"""
    text = open(os.path.join(REPO, 'asm', 'equates.asm'), encoding='latin-1').read()
    number, stage = (re.search(r'\{def:%s = "([^"]*)"\}' % n, text).group(1).strip()
                     for n in ('version_number', 'version_stage'))
    return 'v' + number + ('-' + stage.replace(' ', '.') if stage else '')


def build():
    """asm/build.sh and the manuals at the same time; a failure shows its log"""
    jobs = []
    for name, cmd in (('disks', ['asm/build.sh']), ('manuals', ['make', 'manual'])):
        log = os.path.join(BUILD, f'release-{name}.log')
        print(f'building the {name} ({os.path.relpath(log, REPO)})...', flush=True)
        with open(log, 'w') as out:
            jobs.append((name, log, subprocess.Popen(cmd, cwd=REPO, stdout=out, stderr=subprocess.STDOUT)))
    failed = [(name, log) for name, log, p in jobs if p.wait()]
    for name, log in failed:
        print(f'--- {name}: the end of its log', *open(log, errors='replace').readlines()[-15:], sep='\n')
    if failed:
        sys.exit('release.py: the build failed')


def disk_set(drive):
    """the set's disks in order, checked: all there, each with its own name"""
    ext = SETS[drive]
    found = {}
    for path in glob.glob(os.path.join(BUILD, f'image128-disk-*-of-*.{ext}')):
        n, x = map(int, re.search(r'-disk-(\d+)-of-(\d+)\.', path).groups())
        found[n] = (x, path)
    if not found or {x for x, _ in found.values()} != {len(found)} or sorted(found) != list(range(1, len(found) + 1)):
        sys.exit(f'release.py: the {drive} set is not complete: {sorted(p for _, p in found.values())}')
    disks = [found[n][1] for n in sorted(found)]
    names = []
    for n, path in enumerate(disks, 1):
        files = [show(f.name) for f in Disk.open(path).files()]
        if n == 1 and not {'boot 128', 'im 128'} <= set(files):
            sys.exit(f'release.py: {os.path.basename(path)} is not a boot disk')
        names += files
    # 3.0's files come loose or in a package. e.text is a REL file, which a
    # package can't have, so it's always on a disk by itself
    if 'e.text' not in names:
        sys.exit(f"release.py: the {drive} set has no Image BBS 3.0 files: tools/disksets.py didn't find the release")
    listed = open(os.path.join(BUILD, 'disksets.txt')).read().split()
    for name in OPTIONAL.get(drive, []):
        path = os.path.join(BUILD, name)
        if name in listed:
            if not os.path.exists(path):
                sys.exit(f'release.py: disksets.txt lists {name}, but it is not in build/')
            disks.append(path)
        elif os.path.exists(path):
            print(f'release.py: left out {name}: from an older build, not in disksets.txt')
    return disks


def write_zip(path, drive, disks, version, commit, stamp):
    """the disks and a README.txt, dated by the commit: the same files make
    the same zip"""
    report = open(os.path.join(BUILD, 'disksets.txt')).read().split('\n')
    lines = [l.strip() for l in report if any(l.strip().startswith(os.path.basename(d)) for d in disks)]
    if len(lines) != len(disks):
        sys.exit('release.py: build/disksets.txt does not list the same disks')
    text = README.format(version=version, drive=drive, disks='\n'.join(lines), commit=commit, site=SITE)
    contents = [('README.txt', text.replace('\n', '\r\n').encode())]
    contents += [(os.path.basename(d), open(d, 'rb').read()) for d in disks]
    folder = os.path.basename(path)[:-4]
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in contents:
            info = zipfile.ZipInfo(f'{folder}/{name}', stamp)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
    with zipfile.ZipFile(path) as z:
        if z.testzip() or [z.read(f'{folder}/{n}') for n, _ in contents] != [d for _, d in contents]:
            sys.exit(f'release.py: {path} does not read back')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('version')
    ap.add_argument('--no-build', action='store_true')
    ap.add_argument('--allow-dirty', action='store_true')
    a = ap.parse_args()
    if a.version != source_version():
        sys.exit(f'release.py: asm/equates.asm says {source_version()}, not {a.version}')
    template = os.path.join(REPO, 'docs', 'releases', a.version + '.md')
    if not os.path.exists(template):
        sys.exit(f'release.py: write the notes first: {os.path.relpath(template, REPO)}')
    # and a new file in modules/ or disk/, which the build would pick up
    dirty = '\n'.join(filter(None, [git('status', '--porcelain', '--untracked-files=no'),
                                    git('ls-files', '--others', '--exclude-standard', 'modules', 'disk')]))
    if dirty and not a.allow_dirty:
        sys.exit('release.py: commit these first:\n' + dirty)
    full = git('rev-parse', 'HEAD')
    commit = full[:10] + (' with uncommitted changes' if dirty else '')
    stamp = time.gmtime(int(git('log', '-1', '--format=%ct')))[:6]

    os.makedirs(BUILD, exist_ok=True)
    if not a.no_build:
        build()
    sets = {drive: disk_set(drive) for drive in SETS}
    out = os.path.join(BUILD, 'release', a.version)
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    for drive, disks in sets.items():
        write_zip(os.path.join(out, f'image128-{a.version}-{drive}.zip'), drive, disks, a.version, commit, stamp)
    for m in MANUALS:
        shutil.copyfile(os.path.join(BUILD, 'docs', m), os.path.join(out, m))
    assets = sorted(os.listdir(out))
    with open(os.path.join(out, 'SHA256SUMS.txt'), 'w') as f:
        for name in assets:
            digest = hashlib.sha256(open(os.path.join(out, name), 'rb').read()).hexdigest()
            f.write(f'{digest}  {name}\n')
    notes = open(template).read().replace('@VERSION@', a.version).replace('@COMMIT@', commit)
    open(os.path.join(out, 'notes.md'), 'w').write(notes)

    where = os.path.relpath(out, REPO)
    for name in assets:
        print(f'{os.path.getsize(os.path.join(out, name)):>9}  {where}/{name}')
    if a.no_build or dirty:
        print('\nA trial (--no-build or --allow-dirty): not for a release.')
        return
    print('\nNothing is published. After reading notes.md, this makes a draft that only the')
    print("repository's maintainers can see (the commit has to be on GitHub):\n")
    print(f'  gh release create {a.version} --draft --prerelease --target {full} \\\n'
          f'    --title "Image BBS 128 {a.version}" --notes-file {where}/notes.md \\\n'
          f'    {where}/*.zip {where}/*.pdf {where}/SHA256SUMS.txt')


if __name__ == '__main__':
    main()
