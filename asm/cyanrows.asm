; cyanrows.asm -- cyan for the rows a "++" overlay shows its blocks on
; (01/02/2027, the user's: a block came out in whatever colors were left
; there). ++ copier and ++ xmodem include this past their code and define
; cyn_rows, how many rows from row 2 (pscr) they show.
;
; cyanrows: the VIC's color RAM, 256 bytes from row 2; and in 80 columns
; the VDC's attributes, columns 0-39 of cyn_rows rows from row 2 (&,72 with
; row+32 puts only the characters there). Called once as a transfer starts:
; nothing changes the colors until it ends. Keeps nothing.
; (++ punter and ++ net show theirs from row 0, in 40 columns only: they
; do their own.)

cyn_attr = $87	; VDC: the lowercase set, light cyan (vdccolor's for 3)

cyanrows:
	ldy #0
	lda #3
cyn1:
	sta colorram+80,y
	iny
	bne cyn1
	bit mode
	bpl cyn9	; 40 columns
	lda #160	; row 2's attributes
	sta cyn_lo
	lda vdcattr
	sta cyn_hi
	lda #cyn_rows
	sta cyn_cnt
cyn2:
	ldx #$12	; the update address, R18/R19
	lda cyn_hi
	jsr cyn_reg
	inx
	lda cyn_lo
	jsr cyn_reg
	ldx #$1f	; R31: a byte there, and on to the next
	ldy #40
	lda #cyn_attr
cyn3:
	jsr cyn_reg
	dey
	bne cyn3
	lda cyn_lo	; the next row
	clc
	adc #80
	sta cyn_lo
	bcc cyn4
	inc cyn_hi
cyn4:
	dec cyn_cnt
	bne cyn2
cyn9:
	rts

; .a to VDC register .x; keeps .a .x .y
cyn_reg:
	stx $d600
cyn_reg1:
	bit $d600
	bpl cyn_reg1
	sta $d601
	rts

cyn_lo:
	byte 0
cyn_hi:
	byte 0
cyn_cnt:
	byte 0
