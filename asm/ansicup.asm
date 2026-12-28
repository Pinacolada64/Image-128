;  ansicup.asm -- &,70 (cursposn, miscl.asm) for an ANSI caller: one CUP
;  (11/15/2026, user's request)
;
;  cursposn puts the cursor at column X, row Y (from 0) with Home, Y Downs
;  and X Rights, each through xchrout: to the console and the modem. For
;  an ANSI caller (flags 16 and 18) outmod sends each of those as its own
;  sequence (Esc[B, Esc[C: 3 bytes), so row 20, column 30 cost 154 bytes.
;  Now: the console's cursor is moved by itself, and the modem gets one CUP,
;  Esc[row;colH (rows and columns from 1), sent raw (outm) when outmdm0
;  would send anything (inchat, or carchk4: not local, carrier up). The
;  modem's column and line counts (modclm, usrlin) are set as the Home,
;  Downs and Rights would have left them (outadj).
;
;  cursposn calls this in place of "lda #cursor_home: jsr xchrout" (miscl.asm
;  is before arrays.asm's fixed address, with 6 bytes to spare), with A
;  cursmode's result: 1 Commodore (Home, then cursposn's own loops), 2 ANSI
;  (all of it here, then straight back to cursposn's caller). The counts
;  are in cursposn's own operands (cursp0+1 rows, cursp2+1 columns).

;  12/16/2026: the console's cursor is put in place directly, for a Commodore caller too, and no further down than the console's
;  last line (botline: row 15 with the screen mask on). It was Home, Downs
;  and Rights printed one at a time, and each Down past the last line
;  scrolled the console. What's printed below that line now goes over it.
;  12/17/2026: by sline and scnpos, the screen's own row and column, as Home
;  (schome) does; not poscrsr: the KERNAL's plot counts from the window's top,
;  and setup's is row 6 (i/su.config), so &,70,0,6 went to row 12, what was
;  above it wasn't cleared, and the Drives part scrolled.

cursans:
	pha
; the console: at its last line or column if the place is past it
	jsr crsroff
	ldx cursp2+1
	cpx rmargin
	bcc cursan1
	ldx rmargin
cursan1:
	ldy cursp0+1
	cpy botline
	bcc cursan2
	ldy botline
cursan2:
	sty sline
	stx scnpos
	jsr sccrsr
	pla
	cmp #2
	beq cursan8
; a Commodore caller: Home here, then cursposn's Downs and Rights
	lda #cursor_home
; one character to the modem only (outmdm: if there's a caller); keeps .x
cursmdm:
	sta $fe
	txa
	pha
	jsr outmdm
	pla
	tax
	rts
cursan8:
	pla		; not back to cursposn: to its caller
	pla
; the modem: where Home, Downs and Rights leave outadj's counts
cursan5:
	lda cursp2+1
	sta modclm
	lda cursp0+1
	sta usrlin
	lda inchat
	bne cursan6
	jsr carchk4
	bne cursan9
cursan6:
	lda #27
	jsr outm
	lda #'['
	jsr outm
	ldx cursp0+1
	inx
	txa
	jsr cursdec
	lda #';'
	jsr outm
	ldx cursp2+1
	inx
	txa
	jsr cursdec
	lda #$48	; ASCII "H" (a capital here would be $c8)
	jmp outm
cursan9:
	rts

; A (1-255) in decimal to the modem, without leading zeros
cursdec:
	ldy #0		; no digit sent yet
	ldx #100
	jsr cursdig
	ldx #10
	jsr cursdig
	ora #'0'
	jmp outm
; A's digit for X (100 or 10), unless it's a leading zero; A the rest
cursdig:
	stx cursan_d
	ldx #0
cursdg1:
	cmp cursan_d
	bcc cursdg2
	sbc cursan_d
	inx
	bne cursdg1
cursdg2:
	pha
	txa
	bne cursdg3
	cpy #0
	beq cursdg4
cursdg3:
	ora #'0'
	jsr outm
	ldy #1
cursdg4:
	pla
	rts

cursan_d:
	byte 0
