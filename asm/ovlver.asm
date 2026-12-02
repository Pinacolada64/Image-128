; ovlver.asm -- &,16,254: a "++" overlay's build date and time, in a$
; (12/01/2026, for i.VER). Each overlay includes this past its code (before
; any data it keeps past its end), defines ovl_entry as its own entry, and
; starts with "jmp ovlchk": &,16,254 (X 254) gets the date, anything else
; goes on to ovl_entry as before.
;
; ++ 2 is run with sys, whose X is peek(7) (sxreg), whatever the last &
; call left there: it starts with "jmp ovlchk2", which wants Y 254 as well.
; i.VER calls every overlay as &,16,254,254 (the others ignore Y).
;
; a$ is left pointing at the text here, outside BASIC's string area (putvar
; makes no back-link for it): copy it at once (v$=a$+""), before another
; overlay loads over it.

ovlchk2:
	cpy #254
	bne ovlchk1
ovlchk:
	cpx #254
	beq ovlver
ovlchk1:
	jmp ovl_entry

ovlver:
	lda #ovltext_end-ovltext
	sta var
	lda #<ovltext
	sta var+1
	lda #>ovltext
	sta var+2
	ldx #var_a_string
	lda #30			; &,30: putvar
	jmp usetbl1

; the date and time the overlay was built, as the ML's own (buffer-page.asm)
ovltext:
	ascii {usedef:__BuildDate}
	ascii " "
	ascii {usedef:__BuildTime}
ovltext_end:
