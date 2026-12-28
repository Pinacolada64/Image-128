; &,13,3,n (12/28/2026): which other station has the Lt. Kernal's lock n,
; without waiting: its port + $80 in .a, which usetbl0 puts in sareg, for
; BASIC's peek(6). 0: nobody, this station, no lockfile, or no lock n. For
; i.lo 3396, AutoMaint's "Station #n has already started".
;
; Here at the end, not in miscl.asm with &,13's others, so that nothing after
; them moved: every ++ overlay would have had to be copied again. &,13 comes
; here first (jmptb.asm)

arbit3:
	cpx #3
	beq owner
	jmp arbit

owner:
	sty ltklock
	lda ltkflag
	beq owner1
	cpy #lk_locks
	bcs owner0
	clc
	jsr ltklkblk
	cmp ltkport
	bne owner1
owner0:
	lda #0
owner1:
	rts
