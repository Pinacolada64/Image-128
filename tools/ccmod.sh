#!/bin/bash
# ccmod.sh -- compile only the modules you name, as asm/build.sh does: seconds,
# not a full build. Run from anywhere in the repo:
#
#   tools/ccmod.sh i.empire i_emp.combat     (or modules/i_emp.combat.lbl)
#
# Each modules/NAME.lbl goes to build/NAME.prg; the disk images aren't
# changed. To put one on a disk x128 has attached:
#   tools/bbs_session.py update DISK build/i_emp.combat.prg
#
# It works before any full build. After changing i.empire, run
# tools/empcheck.py; before a release, still run asm/build.sh.
# C64LIST, C64LIST_406 and JOBS as for asm/build.sh. Exit status: 1 if any
# module failed.
repo=$(cd "$(dirname "$0")/.." && pwd)
export repo
[ $# -gt 0 ] || { sed -n '2,/^repo=/{/^#/s/^# \{0,1\}//p}' "$0"; exit 1; }
C64LIST=${C64LIST:-$HOME/bin/c64list4_04.exe}
C64LIST_406=${C64LIST_406:-$HOME/bin/C64List4.06/c64List.exe}
convert_all=
if [ ! -f "$C64LIST" ]; then
	[ -f "$C64LIST_406" ] || { echo "ccmod.sh: no C64List: neither $C64LIST nor $C64LIST_406" >&2; exit 1; }
	C64LIST=$C64LIST_406
	convert_all=all
fi
export C64LIST C64LIST_406 convert_all
export WINEDEBUG=-all
mkdir -p "$repo/build"
wineserver -p30 2>/dev/null

one() {
	local m=$1 src list r crunch= log out
	cd "$repo/modules" || exit 1
	[ -f "$m.lbl" ] || { echo "$m: no modules/$m.lbl"; return 1; }
	src=$m.lbl; list=$C64LIST
	grep -q '{crunch:on}' "$m.lbl" && crunch=-crunch
	if grep -qi 'Basic70\.bas' "$m.lbl"; then
		list=$C64LIST_406
	else
		# BASIC 7.0's keywords: a copy for 4.06 (1: it has none, 2: an error)
		r=0; out=$(python3 "$repo/tools/basic7.py" convert "$m.lbl" ".406.$m.lbl" $convert_all 2>&1) || r=$?
		case $r in
		0) src=.406.$m.lbl; list=$C64LIST_406 ;;
		1) ;;
		*) echo "$m: basic7.py: $out"; return 1 ;;
		esac
	fi
	# to a file of its own, moved into build/ once it's whole
	rm -f "../build/.cc.$m.prg"
	log=$(wine "$list" "$src" "-prg:..\\build\\.cc.$m.prg" $crunch -ovr 2>&1)
	if ! grep -q '^0 Errors' <<<"$log" || grep -q "Can't locate target line" <<<"$log"; then
		grep -aE "^Error|Errors;|Can't locate" <<<"$log" | sed "s/.*\\\\//; s/^/$m: /"
		echo "$m: failed (build/$m.prg not changed)"
		rm -f "../build/.cc.$m.prg"
		return 1
	fi
	out=$(python3 "$repo/tools/tighten.py" "../build/.cc.$m.prg" 2>&1) ||
		{ echo "$m: tighten.py: $out"; rm -f "../build/.cc.$m.prg"; return 1; }
	mv "../build/.cc.$m.prg" "../build/$m.prg"
	echo "$m: ok, $(stat -c %s "../build/$m.prg") bytes"
}
export -f one

names=()
for m in "$@"; do m=${m##*/}; names+=("${m%.lbl}"); done
printf '%s\0' "${names[@]}" | xargs -0 -P "${JOBS:-$(nproc 2>/dev/null || echo 2)}" -I{} bash -c 'one "$1"' _ {} || exit 1
