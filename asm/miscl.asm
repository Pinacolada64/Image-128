stcount:
	byte 0
stsize:
	byte 0

lodstruc:
	jsr fnvar
	tya
	pha
	txa
	pha
	jsr evalfil
	jsr strucbnk
	pla
	tax
	pla
	tay
	lda #0
	jmp loadf

savstruc:
	jsr fnvar
	tya
	pha
	txa
	pha
	jsr evalint	; the number of bytes, in .x .y (and linnum)
	stx strucsz
	sty strucsz+1
	jsr evalfil
	jsr strucbnk
	pla		; the end: the start + the bytes (c64: + linnum,
	sta $69		; $14, after evalfil, carry as it fell; the 128's
	clc		; linnum is $16, and its filename parser may use it)
	adc strucsz
	tax
	pla
	sta $6a
	adc strucsz+1
	tay
	lda #$69
	jmp savef

strucsz:
	word 0

; the array is in BASIC's variables, bank 1, and so is the filename (a
; BASIC string): SETBNK both to 1 for LOAD and SAVE. getfile (BASIC's own
; filename parser) leaves the data bank at 0, where LOAD puts a program,
; and in bank 0, at the array's address, is the BASIC program text: a
; struct load wrote its file over im or a module, and a save wrote out
; that text (e.last, the lightbar's, ...). c64: one bank.
strucbnk:
	lda #1
	ldx #1
	jmp setbnk

struct:
	sty stcount
	cpx #0
	beq putstruc
	cpx #1
	beq getstruc
	cpx #2
	beq lodstruc
	cpx #3
	beq savstruc
	cpx #14
	beq putfloat
	cpx #15
	beq getfloat
	lda #68
	jmp usetbl1

putstruc:
	jsr fnvar1
	jsr evalstr
	sta stsize
	ldy #0
	tax
	beq puts2
puts1:
	lda (index_24),y	; the string, from evalstr (c64: $22)
	sta (linnum),y
	iny
	cpy stcount
	bcs puts3
	dex
	bne puts1
puts2:
	lda #0
	sta (linnum),y
	iny
	cpy stcount
	bcc puts2
puts3:
	rts

getstruc:
	jsr fnvar1
	jsr fnvar
	ldy #0
gets1:
	lda (linnum),y
	beq gets2
	iny
	cpy stcount
	bcc gets1
gets2:
	sty stcount
	tya
	jsr makeroom
	ldy #0
gets3:
	cpy stcount
	beq gets4
	lda (linnum),y
	sta (var+1),y	; ($62),y
	iny
	bne gets3
gets4:
	jmp putvar2	; 128: strold, the descriptor, strnew (varbl.asm), as
			; putvar; keeps free_fb/fc

putfloat:
	jsr fnvar1
	jsr fnvar
	ldy #4
putf1:
	lda (varpnt),y	; ($47),y
	sta (linnum),y
	dey
	bpl putf1
	rts

getfloat:
	jsr fnvar1
	jsr fnvar
	ldy #4
getf1:
	lda (linnum),y
	sta (varpnt),y	; ($47),y
	dey
	bpl getf1
	rts

cursposn:
	sty cursp0+1
	stx cursp2+1
	jsr cursmode
	beq cursp4
	jsr cursans	; 11/15/2026: the console, and Home or for ANSI all of it (ansicup.asm)
cursp0:
	ldx #0
	beq cursp2
cursp1:
	lda #cursor_down
	jsr cursmdm
	dex
	bne cursp1
cursp2:
	ldx #0
	beq cursp4
cursp3:
	lda #cursor_right
	jsr cursmdm
	dex
	bne cursp3
cursp4:
	rts

cursmode:
	ldx #16
	jsr chkflag ;asc
	bne cursmod1
	lda #1
	rts
cursmod1:
	ldx #18
	jsr chkflag ;ans
	beq cursmod2
	lda #2
	rts
cursmod2:
	lda #0
	rts

calcgoto:
	txa
	pha
	ldx #var_a_integer
	jsr usevar
	ldx varbuf+1
	ldy varbuf
	pla
	bne calcgot1
	jmp mlgoto
calcgot1:
	jmp mlgosub

ecschk:
	stx stsize
	sty stcount
	jsr evalint
	sty ecsc5+1
	stx ecsc6+1
	jsr fnvar
	stx ecsc3+1
	sty ecsc4+1
	jsr evalstr
	sta index
	ldy #0
ecsc1:
	lda #0
	cpy index
	bcs ecsc2
	lda (index_24),y	; c64: ($22),y. 11/20/2026: evalstr leaves the string's
			; address at $24 on the 128; ($22) never matched
ecsc2:
	sta buf2,y
	iny
	cpy #8
	bcc ecsc1
	lda index
	beq ecsquit
	ldy #0
ecsc3:
	lda #0
	sta varbuf+3
ecsc4:
	lda #0
	sta varbuf+4
	lda #0
	sta varbuf+0
	lda #1
	sta varbuf+1
ecsscan:
	ldy #2
	lda (varbuf+3),y
ecsc5:
	and #0
	bne ecsscan1
	ldy #3
	lda (varbuf+3),y
ecsc6:
	and #0
	beq ecsnext
ecsscan1:
	ldy #6
	ldx #0
ecsscan2:
	lda (varbuf+3),y
	iny
	cmp buf2,x
	bne ecsnext
	cpy stsize
	bcs ecsdone
	inx
	cpx #8
	bcc ecsscan2
	jmp ecsdone

ecsnext:
	lda varbuf+3
	clc
	adc stsize
	sta varbuf+3
	lda varbuf+4
	adc #0
	sta varbuf+4
	inc varbuf+1
	dec stcount
	bne ecsscan
ecsquit:
	lda #0
	sta varbuf
	sta varbuf+1
ecsdone:
	ldx #var_a_integer
	jmp putvar

; &,13,x,n: a lock between the stations of a multiplexed Lt. Kernal hard
; drive (x 1 take lock n, waiting while another station has it; x 2 give it
; back; x 3, who has it: lockown.asm). Lock n is block n+1 of the lockfile (LU 10, user 0), which
; intro.asm's lockinit finds or makes at boot: its first byte is the owner
; (its port + $80; 0 for nobody), its second how many times the owner has
; taken it. To take it: read it; another's: show a reverse L on the status
; line and try again; free (or this station's already): write this
; station's and the count, wait (tdelay, timer B: up to ~65 ms), read it
; again, and start over if another station's write came in between.
;
; 11/12/2026, 128: the Lt. Kernal's calls are in glue.asm (ltkblock), as
; they need its ROM in, not Image's ML; lockinit's ltkflag says there's a
; lockfile (c64: "lda $ffd2 / cmp #$20" here, the Lt. Kernal's jsr in the
; KERNAL's CHROUT entry; here $ffd2 is Image's RAM); the owner byte is
; ltkport (c64: port_load, self-modified); locks past the file's
; (lk_locks) do nothing (c64: they were other files' blocks); a lock's
; block is read and written by glue.asm's ltklkblk (c64: block, here), with
; RS-232 off (its NMIs: the Lt. Kernal's notes warn of a write
; interrupted). ++ chatmode takes lock 0 (its transcript); docs/prg-master.adoc,
; "&,13", has the calls and the locks in use.
lk_locks = 16		; the lockfile's locks (intro.asm makes it so)

arbit:
	sty ltklock
	lda ltkflag
	beq arbit1
	cpy #lk_locks
	bcs arbit1
	dex
	beq lock
	dex
	beq unlock
arbit1:
	rts

lock:
	clc
	jsr ltklkblk
	bpl idle
	cmp ltkport
	beq lock1
	ldx #1
	jsr lock_ind	; Lck on
	jsr tdelay
	bne lock
idle:
	ldx #0
	lda ltkport
lock1:
	inx
	sec
	jsr ltklkblk
	jsr tdelay
	clc
	jsr ltklkblk
	cmp ltkport
	bne lock
	ldx #0		; Lck off; .a (the port) kept
lock_ind:
	pha
	lda #stat_lck
	jsr draw_status_line
	pla
	rts

unlock:
	clc
	jsr ltklkblk
	bpl unlock0
	cmp ltkport
	bne unlock0
	dex
	bne unlock1
	lda #0
unlock1:
	sec
	jmp ltklkblk
unlock0:
	rts

tdelay:
	lda d1icr
	lda #%00000010
dloop:
	bit d1icr
	beq dloop
	rts


; 128: an$ without its first .a characters. The c64 (strio.asm's newdate,
; strscan) moved an$'s pointer past them, which BASIC 7 can't have: its
; garbage collection walks the string area string by string, each followed
; by its back-link, so it read the last two skipped characters as a
; back-link and wrote a string's new address through it, wherever they
; pointed (tests/standin/orphan.bas).
; 11/08/2026: the rest copied into anrest ($0f00, outside the string area)
; and an$ pointed there (putvar marks its old string garbage); strfixes
; makes it a string of its own as the & call ends (as dskina's a$). It made
; its string here with makeroom, which can start a garbage collection in the
; middle of the & call: zero page BASIC's collection uses, held by the call
; (miscl.asm's dskina notes), came back changed: setup's copy saw a name in
; tt$() change by a byte and a ?syntax error in an &,15,6 line, once string
; space was full enough to collect (sub.su.copy, 210 names).
; Here, not in strio.asm: $c000-$cfff is full.
strrest:
	sta strr_skip
	ldx #var_an_string
	jsr usevar
	sec
	lda varbuf
	sbc strr_skip
	bcs strr1
	lda #0		; (more to skip than there is)
strr1:
	sta strr_keep
	bne strr2
	jsr zero	; nothing left: ""
	jmp strr4
strr2:
	clc		; the rest: an$'s text past the skipped characters
	lda varbuf+1
	adc strr_skip
	sta free_fb
	lda varbuf+2
	adc #0
	sta free_fc
	ldy #0
strr3:
	lda (free_fb),y
	sta anrest,y
	iny
	cpy strr_keep
	bne strr3
	sty varbuf
	lda #<anrest
	sta varbuf+1
	lda #>anrest
	sta varbuf+2
strr4:
	ldx #var_an_string
	jmp putvar

strr_len:  byte 0	; strscan: an$'s length
strr_skip: byte 0
strr_keep: byte 0

; 128: &,2 (dskin) leaves a$ pointing at the line in buf2, outside the
; string area. On the c64 x$=a$ copied such a string; BASIC 7's assignment
; copies only the descriptor, so every x$=a$ after &,2,2 changed with the
; next line read: im's d3$ (the status line's "Last"), sub.modem's mt$
; (whose val() then overflowed 300*2^a at logon) and others. &,2 now runs
; dskina: dskin, then strfix makes a$ a string of its own, as putln does
; for tt$(). This happens as the & call ends, like BASIC's own string
; making: makeroom can start a garbage collection, which uses zero page
; ($11, $14, $24/$25, $50-$5f, $61/$62...) that ML in the middle of its own
; work may be holding, so it isn't done inside putvar (tried: ?syntax and
; ?type mismatch errors in struct and MCI calls). ML callers (swap3's
; reader, the ++ overlays) get the read alone: see amp_basic below.
; 10/30/2026: only for BASIC's &,2 (amp_basic, glue.asm). An overlay or
; swap module calling &,2 through usetbl1 takes the bytes from buf2 itself,
; as on the C64, and strfix would take $fb/$fc from it (++ post keeps its
; index pointer there: its headers came out as stale a$ text) and could start
; a garbage collection in the middle of its work
dskina:
	jsr dskin
	lda amp_basic
	beq strc9	; called from ML: just the read
	ldx #var_a_string
; strfix: if string variable .x points at text in RAM every configuration
; shares (below $4000, or $c000 up: Image's buffers), copy it into a new
; string and put that in the variable (putvar links it back). A string in
; $4000-$bfff is in the string area, or a literal in the program text (bank
; 0, not mapped here), and stays as it is.
strfix:
	stx strc_var
	jsr usevar	; varbuf: its descriptor
	lda varbuf
	beq strc9	; ""
	ldx varbuf+2
	cpx #$40
	bcc strc1
	cpx #$c0
	bcc strc9
strc1:
	sta strc_len
	stx free_fc	; the text (farcall keeps $fb/$fc)
	lda varbuf+1
	sta free_fb
	lda strc_len
	jsr makeroom	; .a bytes: varbuf
	ldy strc_len
strc2:
	dey
	lda (free_fb),y
	sta (varbuf+1),y
	tya
	bne strc2
	ldx strc_var
	jmp putvar
strc9:
	rts

strc_len: byte 0
strc_var: byte 0

; 11/02/2026: run by usetbl0 (ml.asm) as each & call from BASIC ends:
; strfix for the string variables Image's ML hands back in its buffers
; (buf2, buffer: &,15,6's a$, &,1's an$, ecs's b$, swap1's w$ and others).
; BASIC 7 copies only the pointer when x$=a$ takes such a string, and when
; it moves the arrays (a new variable) it adds the distance to the two
; bytes after each string array element's text, wherever that is: an
; element still pointing into buf2 changed the next a$ read there (i.SB's
; "By:" name, 3520-3526). d1$ stays: the IRQ keeps it up to date in place
strfixes:
	ldx #var_a_string
	jsr strfix
	ldx #var_an_string
	jsr strfix
	ldx #var_b_string
	jsr strfix
	ldx #var_w_string
	jmp strfix

arrays1:
; 0: tt$()	6: c%()
; 1: bb$()	7: d%()
; 2: dt$()	8: e%()
; 3: ed$()	9: f%()
; 4: nn$()	10: ac%()
; 5: a%()	11: so%()
	ascii "tbdenACDEFAS"
arrays2:
	ascii "TBTDN"
	byte $80, $80, $80, $80, $80
	ascii "CO"

; clear an array: &,11,x (x: arrays1/arrays2's numbering above)
; 128: was in the struct module (struct.asm); resident since it grew
; past the module's 6 pages with clrstr
arrclr:
	jsr arrfind
	bcc arrclr1
	rts		; not there (clrar7 is past a branch's reach now)
arrclr1:
	cpx #5		; 128: tt$() to nn$(), the string arrays:
	bcs clrar4
	jsr clrstr	; their strings garbage first
	jmp clrar4

; arrfind: the array .x names (arrays1/arrays2's numbering: 0 tt$()...):
; varpnt its element 0, 20/21 its elements' bytes; carry set if it isn't
; there. 11/20/2026: out of arrclr, for &,15,8 (widest.asm) too
arrfind:
	cpx #12
	bcs arrf9
	lda arytab	; 47
	sta varpnt	; 71
	lda arytab+1	; 48
	sta varpnt+1	; 72
clrar0:
	ldy #3
	lda (varpnt),y	; (71),y
	sta 21
	dey
	lda (varpnt),y	; (71),y
	sta 20
	dey
	lda (varpnt),y	; (71),y
	cmp arrays2,x
	bne clrar1
	dey
	lda (varpnt),y	; (71),y
	cmp arrays1,x
	beq clrar3
clrar1:
	clc
	lda 20
	adc varpnt	; 71
	sta varpnt	; 71
	lda 21
	adc varpnt+1	; 72
	sta varpnt+1	; 72
	lda varpnt	; 71
	cmp strend	; 49
	bne clrar2
	lda varpnt+1	; 72
	cmp strend+1	; 50
	beq arrf9
clrar2:
	jmp clrar0
clrar3:
	clc
	lda varpnt	; 71
	adc #7
	sta varpnt	; 71
	lda varpnt+1	; 72
	adc #0
	sta varpnt+1	; 72
	sec
	lda 20
	sbc #7
	sta 20
	lda 21
	sbc #0
	sta 21
	clc
	rts
arrf9:
	lda #0		; 0 in .a: &,15,8's result when there's no tt$()
	sec
	rts
clrar4:
	ldy #0
	tya
	sta (varpnt),y	; (71),y
	inc varpnt	; 71
	bne clrar5
	inc varpnt+1	; 72
clrar5:
	lda 20
	bne clrar6
	dec 21
clrar6:
	dec 20
	bne clrar4
	lda 21
	bne clrar4
clrar7:
	rts

; 128: before clrarr zeros a string array's descriptors (varpnt: the first,
; 20/21: how many bytes), mark garbage each string in the string area whose
; back-link is its element: [length][$ff], as BASIC 7's assignment and
; strold (varbl.asm) do. Zeroed without that, the strings stayed "in use",
; linked to elements that no longer pointed at them: BASIC 7 then left their
; links behind when it moved the arrays (a new variable), and its garbage
; collection wrote a moved string's address through them (i/lo-last's tt$()
; lines, cleared by im's &,11 at line 82: tools/strcheck.py found one linked
; into the variable s). Uses free_fb/fc; keeps varpnt and 20/21.
clrstr:
	lda varpnt
	pha
	lda varpnt+1
	pha
	lda 20
	pha
	lda 21
	pha
clrs1:
	lda 20
	ora 21
	beq clrs8
	ldy #0
	lda (varpnt),y	; its length
	beq clrs5	; ""
	tax
	iny
	lda (varpnt),y
	sta free_fb
	iny
	lda (varpnt),y
	sta free_fc
	lda free_fb	; in the string area: fretop up to memsiz?
	cmp fretop
	lda free_fc
	sbc fretop+1
	bcc clrs5
	lda free_fb
	cmp memsiz
	lda free_fc
	sbc memsiz+1
	bcs clrs5
	txa		; just past the text: its back-link
	clc
	adc free_fb
	sta free_fb
	bcc clrs2
	inc free_fc
clrs2:
	ldy #0		; ours?
	lda (free_fb),y
	cmp varpnt
	bne clrs5
	iny
	lda (free_fb),y
	cmp varpnt+1
	bne clrs5
	lda #$ff	; the length, $ff
	sta (free_fb),y
	dey
	txa
	sta (free_fb),y
clrs5:
	clc		; the next element
	lda varpnt
	adc #3
	sta varpnt
	bcc clrs6
	inc varpnt+1
clrs6:
	sec
	lda 20
	sbc #3
	sta 20
	lda 21
	sbc #0
	sta 21
	jmp clrs1
clrs8:
	pla
	sta 21
	pla
	sta 20
	pla
	sta varpnt+1
	pla
	sta varpnt
	rts
