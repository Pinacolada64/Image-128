; atascii.asm: what an Atari 8-bit caller gets, in ATASCII (12/18/2026)
;
; Part of t.atascii (tools/transtables.py), which &,7,dv%,10 loads over the
; translation tables: this goes at tblcta1, in place of the three tables only
; ANSI graphics use. outmod (modem.asm) calls it for each character when
; tblcta's first byte isn't 0 and Asc is on.
;
; In:  $fe  the PETSCII character
; Out: carry clear: .a is the byte to send, all 8 bits; set: send nothing
;
; Reverse is bit 7 of each character in ATASCII, not a code, so Rvs On and Off
; are kept in atrvs and set it for characters: not for the control codes 27-31
; and 125-127, nor codes over 127 (Return 155, the bell 253). Return ends
; reverse, as in PETSCII. At most 96 bytes ($1600-$165f)

{include:equates.asm}

orig tblcta1
	ldx $fe
	beq none
	lda #0
	cpx #13
	beq setrvs
	cpx #reverse_off
	beq setrvs
	cpx #reverse_on
	bne look
	lda #$80
setrvs:
	sta atrvs
look:
	lda tblcta,x
	beq none
	bmi send
	cmp #27
	bcc char
	cmp #32
	bcc send
	cmp #125
	bcs send
char:
	ora atrvs
send:
	clc
	rts
none:
	sec
	rts
atrvs:
	byte 0
