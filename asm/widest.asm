; widest.asm -- &,15,8,s,n: the widest visible width among tt$(1) to
; tt$(n), from each one's character s (0 or 1: all of it), returned in .a,
; which usetbl0 puts in sareg: BASIC reads it as peek(6) (11/20/2026, for sub.columns: the user's choice of an
; & call over BASIC's loop through every character). The width is counted
; as &,15,7 counts it (center.asm's cmeas): control characters nothing,
; MCI commands what they print. n 0, or no tt$(): 0.
;
; &,15,8,s,w,a$ (12/21/2026): with a string variable after the second
; number, how many of its characters fit in w columns: widest3.asm.
;
; Under I/O at $d000 with center.asm (cmeas, cdesc) and widest2.asm, run in
; cfg_io: center_lo.asm's widest stub calls widesti. arrfind is miscl.asm's;
; wst and wn are bytes after anfix ($0af5, $0af6).

widesti:
	sty wst		; s
	jsr chkcom
	jsr getbytc	; .x: n (or w)
	lda #0
	sta sareg	; the widest so far
	stx wn
	jsr chrgot
	cmp #comma
	bne widest0
	jsr wdex	; s's index in wst
	jmp wstring	; &,15,8,s,w,a$
widest0:
	lda wn
	beq wret	; no items
	ldx #0		; tt$() (arrays1/arrays2's numbering)
	jsr arrfind	; varpnt: tt$(0)
	bcs wret	; no tt$()
	lda varpnt
	sta cvp		; wloop steps to tt$(1) first
	lda varpnt+1
	sta cvp+1
	jsr wdex
	jmp wloop
; wst: s 0 or 1 as index 0, else s - 1
wdex:
	ldy wst
	beq widest1
	dey
widest1:
	sty wst
	rts
wret:
	rts
