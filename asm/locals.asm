; locals.asm -- local variables and parameters for BASIC 7.0 (12/18/2026)
;
; After Steve Davison's (AgentFriday's) modBASIC v0.9 for the C64's BASIC
; 2.0 (5/5/2013). The idea and the syntax are Steve's: BASIC searches its
; variables from vartab up, so a variable put just below vartab, and vartab
; moved down to it, is found before a global of the same name.
;
;	gosub 1000(5,"x"+a$,b+c)	pass parameters
;	fn n,a$,t%	at the subroutine's start: name them
;	def a,i%,b$,c=5	variables of the subroutine's own, until it returns
;
; DEF FN and FN in an expression are BASIC's, as before. A colon is needed
; after THEN and ELSE ("then:gosub 1000(5)"), as for &: IF runs what follows
; itself, not through IGONE.
;
; What's different from modBASIC:
; - RETURN isn't hooked. BASIC 7 keeps GOSUB, FOR and DO on a stack of its
;   own ($7d/$7e, down from $09ff), so a frame notes where its GOSUB is
;   there (loctos), and the wedge, before each statement, drops the frames
;   whose GOSUB is gone: after RETURN, or an error (wtrap empties the stack)
; - a GOSUB without parameters makes no frame (DEF makes one if needed)
; - integers; DEF can give a value; a name DEFfed again in the same
;   subroutine is the same variable, set to nothing
; - DEF outside a subroutine is ?return without gosub
; - the dropped strings are marked garbage, for BASIC 7's collection (its
;   strings link back to their variables: arrays.asm's arrm1)
;
; The room: bank 1, locbuf up to varstart (2K, 7 bytes a variable). A frame:
; a 7-byte header, named $80 $00 so nothing matches it (+2/3 the loctos
; before it, +4/5 the lcfrm before it), and its variables below it.
;
; Runs under I/O, in cfg_io, through farcall: no I/O here. The entries are
; at a fixed address (locals_exec), as the wedge is assembled on its own.

	jmp locstmt	; +0: .a a statement's token. Carry set: it's done (.a 1
			; for GOSUB, 0 for the others); clear: BASIC's, txtptr
			; as it was
	jmp locpop	; +3: drop the frames whose GOSUB is gone
	jmp locclr	; +6: drop them all; keeps .x

lcfrm:	word 0		; the newest frame's header, 0: none
lctos:	word 0		; a new frame's GOSUB
lctxt:	word 0
lcnam:	byte 0,0	; lcname: the name, as BASIC keeps it
lctyp:	byte 0		;   and its type: 0, $80 integer, $ff string
lcval:	byte 0		; DEF: a value was given

locstmt:
	cmp #$8d	; GOSUB
	beq locgosub
	cmp #$96	; DEF
	bne locst1
	jmp locdef
locst1:
	cmp #$a5	; FN
	bne locst2
	jmp locfn
locst2:
	jsr locclr	; CLR, RUN: they set arytab from vartab
	clc
	rts

; ----- GOSUB line(...)

locgosub:
	lda txtptr
	sta lctxt
	lda txtptr+1
	sta lctxt+1
locgo1:
	jsr chrget	; past the line number
	bcc locgo1
	cmp #'('
	beq locgo2
locback:
	lda lctxt	; BASIC's own, then
	sta txtptr
	lda lctxt+1
	sta txtptr+1
	clc
	rts
locgo2:
	sec		; where GOSUB's 5 bytes will be
	lda $7d
	sbc #5
	sta lctos
	lda $7e
	sbc #0
	sta lctos+1
	jsr lcframe
locgo3:
	jsr chrget
	jsr frmevl
	jsr lcalloc	; no name yet: 0, and $00 or $80 (a string)
	lda valtyp
	sta lctyp
	and #$80
	ldy #1
	sta (eal),y
	jsr lcstore
	jsr chrgot
	cmp #comma
	beq locgo3
	cmp #')'
	bne lcsyn
	jsr chrget	; RETURN comes back to here
	jsr farcall
	byte cfg_rom
	word $5a1d	; GOSUB's frame on BASIC's stack
	lda lctxt
	sta txtptr
	lda lctxt+1
	sta txtptr+1
	jsr chrget
	jsr farcall
	byte cfg_rom
	word $59db	; GOTO
	lda #1		; the wedge leaves RETURN its address
	sec
	rts

lcsyn:
	ldx #11		; ?syntax
	byte $2c
lcmism:
	ldx #22		; ?type mismatch
	byte $2c
lcqty:
	ldx #14		; ?illegal quantity
	byte $2c
lcoom:
	ldx #16		; ?out of memory
	byte $2c
lcnogo:
	ldx #12		; ?return without gosub
	jmp farjmp_error

; ----- FN name,...: the parameters' names

locfn:
	lda lcfrm+1	; this GOSUB's frame
	beq lcqty
	lda loctos
	cmp $7d
	bne lcqty
	lda loctos+1
	cmp $7e
	bne lcqty
	lda lcfrm
	sta eal
	lda lcfrm+1
	sta eal+1
locfn1:
	sec		; the next parameter
	lda eal
	sbc #7
	sta eal
	bcs locfn2
	dec eal+1
locfn2:
	lda eal		; more names than parameters?
	cmp vartab
	lda eal+1
	sbc vartab+1
	bcc lcqty
	jsr chrget
	jsr lcname
	ldy #0
	lda (eal),y	; it has a name already
	bne lcqty
	iny
	lda (eal),y	; $80: a string
	asl
	lda lctyp
	adc #0		; a string in a string: $ff + 1
	beq locfn3	; (or a number in a number)
	cmp #$80	; a number in an integer
	bne lcmism
	jsr lcint
locfn3:
	jsr lcput
	jsr chrgot
	cmp #comma
	beq locfn1
	lda eal		; fewer?
	cmp vartab
	bne lcqty
	lda eal+1
	cmp vartab+1
	bne lcqty
	lda #0
	sec
	rts

; ----- DEF name[=value],...

locdef:
	lda txtptr
	sta lctxt
	lda txtptr+1
	sta lctxt+1
	jsr chrget
	cmp #$a5	; DEF FN
	bne locde1
	jmp locback
locde1:
	jsr lcfind	; the GOSUB this is in
	lda lctos
	cmp loctos
	bne locde2
	lda lctos+1
	cmp loctos+1
	beq locde3
locde2:
	jsr lcframe
locde3:
	jsr chrgot
	jsr lcname
	ldx #0
	stx lcval
	cmp #$b2	; =
	bne locde5
	lda lctyp	; kept on the stack: the value may be anything
	pha
	lda lcnam
	pha
	lda lcnam+1
	pha
	jsr chrget
	jsr frmevl
	pla
	sta lcnam+1
	pla
	sta lcnam
	pla
	sta lctyp
	tax		; a string for a string, a number for a number
	inx
	beq locde4
	ldx #1
locde4:
	lda valtyp	; $ff or 0
	beq locde4a
	txa
	bne lcmism
	beq locde4b
locde4a:
	txa
	beq lcmism2
locde4b:
	inc lcval
locde5:
	jsr lcseek	; in this frame already?
	bcc locde6
	jsr lcalloc
	jsr lcput
	jmp locde7
locde6:
	lda lcval	; a value: LET takes care of the string it had
	bne locde7
	jsr lcblank
locde7:
	lda lcval
	beq locde8
	jsr lcstore
locde8:
	jsr chrgot
	cmp #comma
	bne locde9
	jsr chrget
	jmp locde3
locde9:
	lda #0
	sec
	rts
lcmism2:
	jmp lcmism

; ----- dropping frames

locpop:
	lda loctos	; none: $ffff
	cmp $7d
	lda loctos+1
	sbc $7e
	bcs locpop9	; still in it
	jsr lcdrop
	jmp locpop
locpop9:
	rts

locclr:
	txa
	pha
locclr1:
	lda lcfrm+1
	beq locclr9
	jsr lcdrop
	jmp locclr1
locclr9:
	pla
	tax
	rts

lcdrop:
	lda arytab+1	; a line typed in after a STOP in here: BASIC cleared
	cmp #>varstart	; its variables (arytab = vartab) without the wedge
	bcs lcdrop1
	ldx #<varstart
	ldy #>varstart
	stx vartab
	sty vartab+1
	stx arytab
	sty arytab+1
	stx strend
	sty strend+1
	lda #0
	sta lcfrm+1
	lda #$ff
	sta loctos
	sta loctos+1
	rts
lcdrop1:
	lda vartab	; its strings, from vartab up to the header
	sta eal
	lda vartab+1
	sta eal+1
	lda lcfrm
	sta sal
	lda lcfrm+1
	sta sal+1
	jsr arrm1
	ldy #2		; the frame before it
	lda (sal),y
	sta loctos
	iny
	lda (sal),y
	sta loctos+1
	iny
	lda (sal),y
	sta lcfrm
	iny
	lda (sal),y
	sta lcfrm+1
	clc
	lda sal
	adc #7
	sta vartab
	lda sal+1
	adc #0
	sta vartab+1
	rts

; ----- a new frame, for the GOSUB at lctos

lcframe:
	jsr lcalloc
	ldy #0
	lda #$80
	sta (eal),y
	ldy #2
	lda loctos
	sta (eal),y
	iny
	lda loctos+1
	sta (eal),y
	iny
	lda lcfrm
	sta (eal),y
	iny
	lda lcfrm+1
	sta (eal),y
	lda eal
	sta lcfrm
	lda eal+1
	sta lcfrm+1
	lda lctos
	sta loctos
	lda lctos+1
	sta loctos+1
	rts

; a new variable, all 0, at eal and vartab
lcalloc:
	sec
	lda vartab
	sbc #7
	tax
	lda vartab+1
	sbc #0
	cmp #>locbuf
	bcs lcalloc1
	jmp lcoom
lcalloc1:
	stx eal
	sta eal+1
	ldy #6
	lda #0
lcalloc2:
	sta (eal),y
	dey
	bpl lcalloc2
	stx vartab	; (it's blank before BASIC can find it)
	lda eal+1
	sta vartab+1
	rts

; lcnam at eal
lcput:
	ldy #0
	lda lcnam
	sta (eal),y
	iny
	lda lcnam+1
	sta (eal),y
	rts

; lcnam in the newest frame: carry clear, at eal; or carry set
lcseek:
	lda vartab
	sta eal
	lda vartab+1
	sta eal+1
lcseek1:
	lda eal
	cmp lcfrm
	lda eal+1
	sbc lcfrm+1
	bcs lcseek9
	ldy #0
	lda (eal),y
	cmp lcnam
	bne lcseek2
	iny
	lda (eal),y
	cmp lcnam+1
	bne lcseek2
	clc
	rts
lcseek2:
	clc
	lda eal
	adc #7
	sta eal
	bcc lcseek1
	inc eal+1
	bne lcseek1	; always
lcseek9:
	rts

; the variable at eal set to nothing
lcblank:
	lda eal		; its string is garbage: arrm1, from eal up to the
	pha		; next variable
	clc
	adc #7
	sta sal
	lda eal+1
	pha
	adc #0
	sta sal+1
	jsr arrm1
	pla
	sta eal+1
	pla
	sta eal
	ldy #6
	lda #0
lcblank1:
	sta (eal),y
	dey
	cpy #1
	bne lcblank1
	rts

; the VDC's registers: in 80 columns something (not found yet) writes there
; while I/O is off, so a 15 and a 0 land here in RAM (12/18/2026, at the idle
; screen: over lcstore, which jammed). No code or data in these two bytes
	addrcheck $d600
	orig $d600
	byte 0,0

; frmevl's value into the variable at eal, of type lctyp: LET's own ends
lcstore:
	clc
	lda eal
	adc #2
	sta $4b
	lda eal+1
	adc #0
	sta $4c
	lda lctyp
	bpl lcstflt
	cmp #$80
	beq lcstint
	jsr farcall
	byte cfg_rom
	word $5405
	rts
lcstint:
	jsr farcall
	byte cfg_rom
	word $53e5
	rts
lcstflt:
	jsr farcall
	byte cfg_rom
	word $53fa
	rts

; the parameter at eal, a number, to an integer (lctyp $80)
lcint:
	ldy #2
	lda (eal),y
	sta $63		; FAC1
	iny
	lda (eal),y
	sta $68		; its sign
	ora #$80
	sta $64
	iny
	lda (eal),y
	sta $65
	iny
	lda (eal),y
	sta $66
	iny
	lda (eal),y
	sta $67
	lda #0
	sta $71		; rounding
	jmp lcstore

; the GOSUB we're in: the nearest on BASIC's stack, to lctos
lcfind:
	lda $7d
	sta eal
	lda $7e
	sta eal+1
lcfind1:
	lda eal
	cmp #$ff
	lda eal+1
	sbc #$09
	bcc lcfind2
	jmp lcnogo
lcfind2:
	ldy #0
	lda (eal),y
	cmp #$8d
	beq lcfind9
	ldx #5		; DO
	cmp #$81
	bne lcfind3
	ldx #18		; FOR
lcfind3:
	txa
	clc
	adc eal
	sta eal
	bcc lcfind1
	inc eal+1
	bne lcfind1	; always
lcfind9:
	lda eal
	sta lctos
	lda eal+1
	sta lctos+1
	rts

; a variable's name, from .a on: lcnam and lctyp. .a: what follows it
lcname:
	cmp #$41
	bcc lcname9
	cmp #$5b
	bcs lcname9
	sta lcnam
	lda #0
	sta lcnam+1
	sta lctyp
lcname1:
	jsr chrget
	bcc lcname2	; a digit
	cmp #$41
	bcc lcname3
	cmp #$5b
	bcs lcname3
lcname2:
	ldx lcnam+1	; the second character; more don't count
	bne lcname1
	sta lcnam+1
	beq lcname1	; always (the ldx's 0)
lcname3:
	ldx #$ff
	cmp #'$'
	beq lcname5
	cmp #'%'
	bne lcname8
	ldx #$80
	lda lcnam
	ora #$80
	sta lcnam
lcname5:
	stx lctyp
	lda lcnam+1
	ora #$80
	sta lcnam+1
	jmp chrget
lcname8:
	rts
lcname9:
	jmp lcsyn
