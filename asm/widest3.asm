; widest3.asm -- &,15,8,s,w,a$ (12/21/2026, the user's): how many characters
; of a$ (any string variable), from its character s (0 or 1: all of it),
; fit in w columns, as &,69 draws them: control characters and colors
; ($00-$1f, $80-$9f, and Image's return, $8b) nothing, the rest one each,
; Image's encoded punctuation ($85-$8a, $8c) and the pound too (&,69 doesn't
; do MCI). Returned in .a, which usetbl0 puts in sareg: peek(6). So
; left$(a$,peek(6)) (s 0 or 1), or mid$(a$,s,peek(6)), fits in w columns.
; Control characters after the last one that fits come with it. A number
; for a$: 0.
;
; After locals.asm in ml.io (bank 0's RAM under I/O, run in cfg_io):
; widest.asm's widesti jumps here when a comma follows w. wst is s's index
; (widesti made it 0-based), wn is w; cdesc and cch are center.asm's.

wstring:
	jsr chkcom
	jsr ptrget	; varpnt: the variable named
	bit valtyp
	bmi wstr1	; a string
	lda #0
	rts
wstr1:
	lda varpnt
	sta cvp
	lda varpnt+1
	sta cvp+1
	jsr cdesc	; slen, and the text's address
	lda #0
	sta vis		; the columns so far
	ldy wst
wstr2:
	cpy slen
	bcs wstr9	; the end
	jsr cch
	cmp #$85	; Image's encoded punctuation: one each, but $8b (a
	bcc wstr3	; return) nothing
	cmp #$8d
	bcs wstr3
	cmp #$8b
	beq wstr5
	bne wstr4	; always
wstr3:
	and #$7f
	cmp #$20
	bcc wstr5	; a control character: no room
wstr4:
	lda vis
	cmp wn
	bcs wstr9	; w full: this one doesn't fit
	inc vis
wstr5:
	iny
	bne wstr2	; always (.y < slen <= 255)
wstr9:
	tya		; the characters from s
	sec
	sbc wst
	rts
