; path.asm -- "++ path": the network's node list (nm.nodelist) in memory,
; for i.NM_*, i/NM.*, i/IM.netmail, i.EM, i/MM.sb-mail and i/SM.netfile:
; &,16 (a$ the file) loads it just past itself; &,16,1 finds the path
; from node a$ (or a%) to node b$ (or b%) into an$; &,16,2 gives node a$'s
; number in a%; &,16,3 cuts the path in an$ short at node a$.
;
; Ported on 2026-11-05 from source/path.s ("07/05/90 11:34p"), which
; builds the 3.0 release's "++ path" byte for byte (C64 values in the
; comments):
; - runs at protostart ($1c00; c64 $c000), where &,7,dv%,2 loads it; the
;   node list starts at last, its last byte
; - Image's variable buffer is varbuf ($63-$65; c64 $61-$63), its buffer
;   $0e77 (c64 $ce77), its & dispatcher usetbl1 ($192a; c64 $cd03)
; - the node pointer is linnum ($16/$17; c64 20/21, its linnum), and
;   shortcut keeps the node name in scbuf, not in zero page (c64 105-107,
;   FAC2, which is $6a-$6e on the 128 and may be used by usevar)
; - the KERNAL through the ML's ROM stubs; setbnk before LOAD: the list in
;   bank 0, the filename (a$) in bank 1 (the TODO's warning: without it
;   the KERNAL reads the name from whatever bank the last setbnk left)
; - each node record is 8 bytes: its 3-letter name, then the nodes it
;   links to in bytes 4-7 (0 = none)

{alpha:alt}	; c64: KickAss's petscii_mixed: capitals $c1-$da, lowercase $41-$5a
{include:"equates.asm"}

ptr	= linnum	; c64: 20/21

	orig protostart	; c64: $c000

	jmp ovlchk	; &,16,254 first (ovlver.asm)

	byte 255
	ascii "07/05/90 11:34p"
src:
	byte 0
dst:
	byte 0

dir:
	area 32, 0
nod:
	area 32, 0

pathfind:
	txa
	beq loadfile ;0
	dex
	beq srchpath ;1
	dex
	beq findnode ;2
	dex
	beq jshortct ;3
	rts

jshortct:
	jmp shortcut

;load index file to end of proto
loadfile:
	ldx #var_a_string
	jsr usevar
	lda varbuf
	ldx varbuf+1
	ldy varbuf+2
	jsr setnam
	ldx #var_dv_integer
	jsr usevar
	lda #8
	ldx varbuf+1
	ldy #0
	jsr setlfs
	lda #0		; 128: the list in bank 0 (just past this),
	ldx #1		; the filename a BASIC string, in bank 1
	jsr setbnk
	lda #0
	ldx #<last
	ldy #>last
	jsr loadf
	lda last
	sta varbuf+1
	lda #0
	sta varbuf
	ldx #var_a_integer
	jmp putvar

findnode:
	ldx #var_a_string
	jsr usevar
	jsr find
	sta varbuf+1
	lda #0
	sta varbuf
	ldx #var_a_integer
	jmp putvar

srchpath:
	ldx #var_b_integer
	jsr usevar
	lda varbuf+1
	sta dst
	bne srchpth1
	ldx #var_b_string
	jsr usevar
	jsr find
	sta dst
	tax
	beq srchpth3
srchpth1:
	ldx #var_a_integer
	jsr usevar
	lda varbuf+1
	sta src
	bne srchpth2
	ldx #var_a_string
	jsr usevar
	jsr find
	sta src
	tax
	beq srchpth3
srchpth2:
	jsr srch
srchpth3:
	stx varbuf
	lda #<buffer
	sta varbuf+1
	lda #>buffer
	sta varbuf+2
	ldx #var_an_string
	jmp putvar

srch:
	ldx #0
	lda #3
	sta dir,x
srch01:
	lda src
	sta nod,x
	cmp dst
	beq srch07
srch02:
	inc dir,x
	lda dir,x
	cmp #8
	bcc srch03
	lda #4
	sta dir,x
	cpx #0
	beq srch11
srch03:
	jsr calc
	lda dir,x
	tay
	lda (ptr),y
	beq srch02
	cpx #0
	beq srch04
	cmp nod-1,x
	bne srch04
	dex
	lda nod,x
	sta src
	jmp srch02
srch04:
	sta src
	inx
	jsr calc
	ldy #4
srch05:
	lda (ptr),y
	cmp nod-1,x
	bne srch06
	tya
	sta dir,x
srch06:
	iny
	cpy #8
	bcc srch05
	jmp srch01
srch07:
	inx
	lda #0
	sta nod,x
	ldy #0
	ldx #0
srch08:
	lda #'/'
	jsr srch12
	lda nod,y
	beq srch10
	sta src
	tya
	pha
	jsr calc
	ldy #0
srch09:
	lda (ptr),y
	jsr srch12
	iny
	cpy #3
	bcc srch09
	pla
	tay
	iny
	jmp srch08
srch10:
	rts
srch11:
	ldx #0
	rts
srch12:
	sta buffer,x
	inx
	rts

find:
	lda #1
	sta src
find01:
	jsr calc
	ldy #0
find02:
	lda (ptr),y
	cmp (varbuf+1),y
	bne find03
	iny
	cpy #3
	bcc find02
	lda src
	rts
find03:
	lda src
	inc src
	cmp last
	bcc find01
	lda #0
	rts

calc:
	lda #0
	sta ptr+1
	lda src
	sec
	sbc #1
	asl
	rol ptr+1
	asl
	rol ptr+1
	asl
	rol ptr+1
	sec
	adc #<last
	sta ptr
	lda ptr+1
	adc #>last
	sta ptr+1
	rts

shortcut:
	ldx #var_a_string
	jsr usevar
	ldy #2
shortcut_loop:
	lda (varbuf+1),y
	sta scbuf,y
	dey
	bpl shortcut_loop
	ldx #var_an_string
	jsr usevar
	ldy #0
	ldx #0
shortc0:
	cpy varbuf
	bcs shortc3
shortc0_loop:
	lda (varbuf+1),y
	cmp scbuf,x
	bne shortc1
	iny
	inx
	cpx #3
	bcc shortc0_loop
	dey
	dey
	dey
	tya
	clc
	adc varbuf+1
	sta varbuf+1
	lda #0
	adc varbuf+2
	sta varbuf+2
	sty varbuf+3
	lda varbuf
	sec
	sbc varbuf+3
	sta varbuf
	ldx #var_an_string
	jsr putvar
shortc1:
	cpx #0
	beq shortc2
	dey
	dex
	bne shortc1
shortc2:
	iny
	bne shortc0
shortc3:
	rts

scbuf:			; c64: 105-107 (zero page)
	area 3, 0

usevar:
	lda #29
	jmp usetbl1
putvar:
	lda #30
	jmp usetbl1
; &,16,254: the build date and time in a$ (12/01/2026, i.VER)
ovl_entry = pathfind
{include:"ovlver.asm"}


; the node list is kept here, from the last byte on: its count of nodes,
; then 8 bytes a node (calc: last+1+8*(node-1))
last:
