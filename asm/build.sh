#!/bin/bash
# build.sh -- Linux build of Image BBS 128 (make.bat's job, plus the boot
# disk): the module .bin files, the ML (cut into the parts boot.asm loads),
# boot 128, im 128 and the modules, written to build/image128.d81: a 1581
# disk (3160 blocks: the i.* and i/* modules alone are 2200), which the
# 128 KERNAL loads in burst mode too.
#
#   asm/build.sh            (from anywhere)
#   asm/build.sh ml [disk.d81 ...]
#
# "ml" builds only the ML, boot 128, ml.rs232 and the "++" overlays, and
# replaces those files on build/image128.d81 (from a full build) and on
# each disk named after it (e.g. build/setup-test.d81, a configured system:
# its other files stay as they are). im and the modules don't change with
# the ML: they reach it through the fixed addresses in equates.asm.
#
# 12/23/2026: EXTRA_MODULES=DIR asm/build.sh also builds the modules in DIR
# (named as in modules/: i_xx.name.lbl; they can include what modules/ can),
# for modules kept outside this repo. They go on a disk of their own,
# build/extra.d81, never on image128.d81 or the disk sets.
#
# C64List runs under wine: 4.04 for the assembly (as make.bat), 4.06 for
# "im 128.bas" (4.04 ignores {tokenizer}, so BASIC 7.0 keywords wouldn't be
# tokenized). Override where they are with C64LIST and C64LIST_406.
#
# 12/17/2026: with no 4.04, 4.06 builds it all, from copies converted for it: the
# assembly in build/asm406 (tools/asm406.py), and each module's (tools/basic7.py
# convert ... all). The ML comes out the same size as 4.04's.
#
# 11/19/2026: the compiles run in parallel, JOBS at a time (default: the
# number of CPUs; JOBS=1 builds one file at a time, as before). Each wine
# run took a second or more to start, ~240 of them one after another (about
# 11.5 minutes on a 4-CPU machine). The order: the ML's module .bin files and
# the two RS-232 drivers first (ml.asm and rs232.asm embed them), then
# everything else at once: ml.asm, rs232.asm, the overlays, boot, im 128 and
# every module (they read only source files: equates.asm, the preface,
# quoters, Basic70). A failure stops the build after the running compiles
# finish, with every failed file's errors. One wineserver serves the build
# (-p30: it stays 30 seconds after the last compile), not one per compile.

set -e
mode=all
if [ "$1" = ml ]; then
	mode=ml
	shift
fi
mldisks=()
for d in "$@"; do
	mldisks+=("$(cd "$(dirname "$d")" && pwd)/$(basename "$d")")
done
C64LIST=${C64LIST:-$HOME/bin/c64list4_04.exe}
C64LIST_406=${C64LIST_406:-$HOME/bin/C64List4.06/c64List.exe}
convert_all=
if [ ! -f "$C64LIST" ]; then
	[ -f "$C64LIST_406" ] || { echo "build.sh: no C64List: neither $C64LIST nor $C64LIST_406" >&2; exit 1; }
	echo "build.sh: no C64List 4.04 ($C64LIST): building everything with 4.06"
	C64LIST=$C64LIST_406
	convert_all=all
fi
here=$(cd "$(dirname "$0")" && pwd)
repo=$(dirname "$here")
build="$repo/build"
mkdir -p "$build"
if [ -n "$EXTRA_MODULES" ]; then
	extradir=$(cd "$EXTRA_MODULES" && pwd) || exit 1
	compgen -G "$extradir/*.lbl" >/dev/null || { echo "build.sh: EXTRA_MODULES: no .lbl modules in $extradir" >&2; exit 1; }
fi
if [ -n "$convert_all" ]; then
	python3 "$repo/tools/asm406.py" "$here" "$build/asm406"
	asm=$here
	here=$build/asm406
fi

JOBS=${JOBS:-$(nproc 2>/dev/null || echo 2)}
jobdir=$(mktemp -d "${TMPDIR:-/tmp}/image128-build.XXXXXX")
trap 'rm -rf "$jobdir" "$repo"/modules/.extra.* "$repo"/modules/.406..extra.*' EXIT
WINEDEBUG=-all wineserver -p30 2>/dev/null || true

compile() {
	# compile DIR NAME EXE ARGS...: one C64List run in DIR; on an error
	# (or a jump to a line C64List can't find), its messages go in
	# $jobdir/NAME.err for finish to show
	local dir=$1 name=$2 exe=$3 log
	shift 3
	cd "$dir"
	log=$(WINEDEBUG=-all wine "$exe" "$@" 2>&1) || true
	if ! grep -q "^0 Errors" <<<"$log" || grep -q "Can't locate target line" <<<"$log"; then
		{
			grep -E "^Error|Errors;|Can't locate" <<<"$log" | sed 's/.*\\//'
			echo "build.sh: $name failed"
		} >"$jobdir/${name//\//_}.err"
	fi
}

spawn() {
	# spawn DIR NAME EXE ARGS...: compile in the background, at most JOBS at once
	while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do
		wait -n || true
	done
	compile "$@" &
}

finish() {
	# wait for every compile; stop the build if any failed
	wait || true
	if compgen -G "$jobdir/*.err" >/dev/null; then
		cat "$jobdir"/*.err >&2
		exit 1
	fi
}

# the ML's module .bin files and the RS-232 drivers, which ml.asm and
# rs232.asm embed
# (atascii.bin: t.atascii's code, tools/transtables.py)
for module in wedge editor gc ecs struct swap1 swap2 swap3 atascii; do
	spawn "$here" "$module.asm" "$C64LIST" "$module.asm" "-bin:$module.bin" -ovr
done
spawn "$here" rs232_user.asm "$C64LIST" rs232_user.asm -bin:rs232_user.bin -ovr
spawn "$here" rs232_swift.asm "$C64LIST" rs232_swift.asm -bin:rs232_swift.bin -ovr
finish

# where rs232.asm expects each driver's vectbl: its first entry is NMI's, $18
[ "$(od -An -tu1 -j48 -N1 "$here/rs232_user.bin" | tr -d ' ')$(od -An -tu1 -j28 -N1 "$here/rs232_swift.bin" | tr -d ' ')" = 2424 ] ||
	{ echo "build.sh: an RS-232 driver's vectbl moved: user_vectbl, swift_vectbl in rs232.asm" >&2; exit 1; }

# then the rest at once: the ML, ml.rs232 (the loader, rs232.asm, with
# both drivers embedded; im loads it at protostart and runs it with &,16:
# 0 user port, 1 SwiftLink), the overlays, boot; and for a full build im
# 128 and the modules
spawn "$here" ml.asm "$C64LIST" ml.asm -prg:ml.prg -sym:ml.sym -ovr
spawn "$here" rs232.asm "$C64LIST" rs232.asm -prg:rs232.prg -ovr
# the "++" overlays: im loads them at protostart (&,7,dv%,2), each on the
# disk as "++ <name>"; extra disk names for the same file after a ":"
overlays="index:4 clock menu2 2 read post path net netsub netlist copier visual chatmode xmodem punter"
ovlwrites=()
for o in $overlays; do
	name=${o%%:*}
	spawn "$here" "$name.asm" "$C64LIST" "$name.asm" "-prg:$name.prg" -ovr
	ovlwrites+=(-write "$build/++ $name.prg" "++ $name")
	extra=${o#"$name"}
	for alias in ${extra//:/ }; do
		ovlwrites+=(-write "$build/++ $name.prg" "++ $alias")
	done
done
spawn "$here" boot.asm "$C64LIST" boot.asm -prg:boot.prg -ovr

modwrites=()
# the test modules (i.test*, and the pages i.test calls loads, i/test*) go
# on features.d81, not image128.d81: they're for trying the BBS, not
# running it, and tools/disksets.py makes a package of them. So do Today in
# History's two modules, which go with its today. files (12/26/2026: a package
# too, packages/today-hist.txt), and Empire 6 (12/27/2026: image128.d81 had
# no room for it)
featwrites=()
extrawrites=()
if [ $mode = all ]; then
	# imdate: the build's date and time as im's clock strings have it (z$,
	# d1$): the weekday (1 = Sunday), YYMMDD, the hour 1-12 plus 80 after
	# noon (im line 3354: noon is 92, midnight 12), the minute. im line 3153
	# starts the clock with it when no clock chip or drive answers.
	h=$(date +%-H)
	h12=$(( h % 12 == 0 ? 12 : h % 12 ))
	[ "$h" -ge 12 ] && h12=$(( h12 + 80 ))
	imdate="$(( $(date +%w) + 1 ))$(date +%y%m%d)$(printf %02d $h12)$(date +%M)"
	# 10/29/2026: -crunch when the file asks for it, as for the modules below:
	# C64List 4.06 ignores {crunch:on} too
	imcrunch=; grep -q '{crunch:on}' "$repo/im 128.bas" && imcrunch=-crunch
	spawn "$repo" "im 128.bas" "$C64LIST_406" "im 128.bas" "-prg:build\\im 128.prg" \
		"-def:imdate=\"$imdate\"" $imcrunch -ovr

	# the modules (modules/): sub.* (im loads them at line 60000), i.* (3000)
	# and i/* (4000; the listing names have "_" for "/"), the same way; a jump
	# to a line C64List can't find stops the build too
	cd "$repo/modules"
	# EXTRA_MODULES' are built from copies here, .extra.<name>.lbl (not in
	# git; removed at exit), so their includes' paths are the modules' own
	extras=()
	if [ -n "$EXTRA_MODULES" ]; then
		rm -f .extra.*
		for f in "$extradir"/*.lbl; do
			n=$(basename "$f")
			[ ! -e "$n" ] || { echo "build.sh: EXTRA_MODULES: $n is in modules/ too" >&2; exit 1; }
			cp "$f" ".extra.$n"
			extras+=(".extra.$n")
		done
	fi
	for f in sub.*.lbl i.*.lbl i_*.lbl "${extras[@]}"; do
		m=${f%.lbl}
		m=${m#.extra.}
		disk=${m//_//}
		crunch=; grep -q '{crunch:on}' "$f" && crunch=-crunch
		# a module that includes Basic70.bas (BASIC 7.0 keywords: dec, do...)
		# needs C64List 4.06, which tokenizes them; 4.06 won't take the
		# preface's numeric {assign}s, so such a module can't {uses:} it
		list=$C64LIST; grep -qi 'Basic70\.bas' "$f" && list=$C64LIST_406
		# ISU_CONFIG: another copy of i_su.config.lbl (the setup) to build in its
		# place, in modules/ too, e.g. the last committed one while it's being
		# edited (11/13/2026: the setup moved here from the top directory)
		src=$f; [ "$f" = i_su.config.lbl ] && [ -n "$ISU_CONFIG" ] && src=$ISU_CONFIG
		# 11/24/2026: a 4.04 module (the preface's) that uses BASIC 7.0's
		# keywords (print using, pudef, instr(...) is built from a copy made
		# for 4.06 (tools/basic7.py, to406.py's conversion), .406.<name>.lbl
		# here (not in git; .. paths as the module's own), so its source keeps
		# the preface's jumps by number. Exit 1: no BASIC 7.0 ("|| r=$?": set -e);
		# 2: keywords in its crunched code that 4.06 would tokenize too
		# (basic7.py says where): stop
		# (with no 4.04, the modules that use none are converted too)
		if ! grep -qi 'Basic70\.bas' "$f"; then
			r=0; python3 "$repo/tools/basic7.py" convert "$src" ".406.$f" $convert_all || r=$?
			case $r in
			0) src=.406.$f; list=$C64LIST_406 ;;
			2) exit 1 ;;
			esac
		fi
		spawn "$repo/modules" "modules/$f" "$list" "$src" "-prg:..\\build\\$m.prg" $crunch -ovr
		case $f in
		.extra.*) extrawrites+=(-write "$m.prg" "$disk"); continue ;;
		esac
		case $disk in
		i.test*|i/test*|i/lo-today|i/lo/today|i.empire|i/emp.*) featwrites+=(-write "$m.prg" "$disk") ;;
		*) modwrites+=(-write "$m.prg" "$disk") ;;
		esac
	done
fi
finish

# 11/25/2026: C64List writes a {sym:name}'s value right-justified in a field
# ("peek( 2670+2)", "<   14"): close those spaces up in im and the modules
# (tools/tighten.py; only spaces before a number, outside strings, REM and
# DATA; it checks that nothing else changed, and stops the build if it did).
# 12/14/2026: only in a full build, which compiles them: "ml" doesn't, and in
# a checkout with no full build yet (a new worktree) tighten.py stopped it
# with "No such file or directory: build/im 128.prg"
if [ $mode = all ]; then
	python3 "$repo/tools/tighten.py" "$build/im 128.prg" "$build"/sub.*.prg "$build"/i.*.prg "$build"/i_*.prg ||
		{ echo "build.sh: tools/tighten.py failed" >&2; exit 1; }
fi

cd "$here"
cp rs232.prg "$build/ml.rs232.prg"
for o in $overlays; do
	name=${o%%:*}
	cp "$name.prg" "$build/++ $name.prg"
done
# ++ xmodem's 1K block buffer (xbuf) and its CRC tables (512 bytes) follow
# its code: all must end below protobuf ($2b00), so the code (the file less
# its 2-byte load address) may be up to $f00 - $600 = 2304 bytes
xsize=$(( $(stat -c %s xmodem.prg) - 2 ))
[ $xsize -le 2304 ] || { echo "build.sh: ++ xmodem is $xsize bytes: with its 1K buffer and CRC tables it runs past protobuf" >&2; exit 1; }
# ++ visual's code ends below protobuf too, where it keeps text it's moving
vsize=$(( $(stat -c %s visual.prg) - 2 ))
[ $vsize -le 3840 ] || { echo "build.sh: ++ visual is $vsize bytes: past protobuf ($((vsize - 3840)) too many)" >&2; exit 1; }
python3 "$repo/tools/split-ml.py" ml.prg ml.sym "$build"
# (the tools read the symbols and the .prg files from asm/)
[ -z "$convert_all" ] || cp ./*.prg ml.sym atascii.bin "$asm/"
cp boot.prg "$build/boot 128.prg"

if [ $mode = ml ]; then
	[ -f "$build/image128.d81" ] || { echo "build.sh: no build/image128.d81: run asm/build.sh first" >&2; exit 1; }
	# each file by name: delete it (if it's there), then write it
	mlfiles=("boot 128.prg:boot 128" ml.buf:ml.buf ml.low:ml.low ml.mod:ml.mod
		ml.res1:ml.res1 ml.res2:ml.res2 ml.io:ml.io ml.rs232.prg:ml.rs232)
	for ((i = 1; i < ${#ovlwrites[@]}; i += 3)); do
		mlfiles+=("$(basename "${ovlwrites[i]}"):${ovlwrites[i+1]}")
	done
	args=()
	for f in "${mlfiles[@]}"; do
		args+=(-delete "${f#*:}" -write "$build/${f%%:*}" "${f#*:}")
	done
	for d in "$build/image128.d81" "${mldisks[@]}"; do
		c1541 "$d" "${args[@]}" >/dev/null 2>&1
		echo "$d:"
		c1541 "$d" -list | grep -E '"(boot 128|ml\.[a-z0-9]+|\+\+ [^"]+)"'
	done
	exit 0
fi

cd "$repo/modules"
# Today in History (disk/today.<Mon>.seq): c1541 writes the capital in
# "today.Oct" as the PETSCII capital, as i/lo/today's "today."+zm$ has it
todaywrites=()
for m in Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec; do
	todaywrites+=(-write "$repo/disk/today.$m.seq" "today.$m,s")
done

# 11/05/2026: s.timezones and s.dstrules (tools/dstfiles.py), which a new
# system needs before any s.* files are copied: setup's Clock part lists the
# zones from s.timezones (sub.info im=8), and sub.clocks reads s.dstrules
python3 "$repo/tools/dstfiles.py" "$build/dst" >/dev/null
# 12/18/2026: t.ascii and t.atascii, the translation tables im line 27 loads
python3 "$repo/tools/transtables.py" "$build/trans"

# Empire 6's texts (disk/s.emp6.*.seq: the quests', from Empire Deluxe),
# for features.d81, with its modules
empwrites=()
for f in "$repo"/disk/s.emp6.*.seq; do
	n=$(basename "$f" .seq)
	empwrites+=(-write "$f" "$n,s")
done

cd "$build"
rm -f image128.d64 image128.d71 image128.d81
c1541 -format "image bbs 128,ib" d81 image128.d81 \
	-write "boot 128.prg" "boot 128" \
	-write ml.buf ml.buf -write ml.low ml.low -write ml.mod ml.mod \
	-write ml.res1 ml.res1 -write ml.res2 ml.res2 -write ml.io ml.io \
	-write ml.rs232.prg ml.rs232 \
	-write "im 128.prg" "im 128" \
	-write "$repo/disk/e.lightbar.prg" e.lightbar \
	-write "$repo/disk/e.lightdefs.seq" "e.lightdefs,s" \
	-write "$repo/disk/e.ecs.main.prg" e.ecs.main \
	-write "$repo/disk/e.printmodes.prg" e.printmodes \
	-write "$repo/disk/e.alarms.prg" e.alarms \
	-write "$repo/disk/nm.times.prg" nm.times \
	-write "$repo/disk/e.fkeys.seq" "e.fkeys,s" \
	-write "$repo/disk/s.visual.seq" "s.visual,s" \
	-write "$repo/disk/s.visual 80.seq" "s.visual 80,s" \
	-write "$repo/disk/s.m.protos.seq" "s.m.protos,s" \
	-write "$repo/disk/s.menu 4.seq" "s.menu 4,s" \
	-write "$repo/disk/s.lightdefs.seq" "s.lightdefs,s" \
	-write "$build/dst/s.timezones" "s.timezones,s" \
	-write "$build/dst/s.dstrules" "s.dstrules,s" \
	-write "$build/trans/t.ascii" t.ascii \
	-write "$build/trans/t.atascii" t.atascii \
	"${modwrites[@]}" "${ovlwrites[@]}" >/dev/null
c1541 image128.d81 -list
# 11/05/2026: the optional features' files on a disk of their own, which
# setup's Optional Features part will copy from (Today in History's 12 files
# are ~550 blocks; on image128.d81 they left 84 free, and a 1581 with that
# little room hangs extending a REL file: setup's u.config write), and the
# test modules (featwrites, above)
rm -f features.d81
c1541 -format "image bbs 128 features,if" d81 features.d81 "${todaywrites[@]}" "${featwrites[@]}" "${empwrites[@]}" >/dev/null
c1541 features.d81 -list | tail -1
# EXTRA_MODULES' disk (none without it: not one left from an earlier build)
rm -f extra.d81
if [ ${#extrawrites[@]} -gt 0 ]; then
	c1541 -format "image 128 extra,ix" d81 extra.d81 "${extrawrites[@]}" >/dev/null
	c1541 extra.d81 -list
fi
# 12/21/2026: the distribution sets (the user's): two 1581 disks (this one
# and 3.0's data files) and 1541 disks, image128-disk-N-of-X.d81/.d64;
# disksets.txt says what's on each (tools/disksets.py)
# 12/26/2026: Today in History's package, which goes on the 1581 set's disk 2
python3 "$repo/tools/mkpkg.py" build "$repo/packages/today-hist.txt" >/dev/null
python3 "$repo/tools/disksets.py" --build "$build"
