{def:revision = {buildrev:.\revision}}
{'info:Code revision {usedef:revision}.}

{alpha:alt}	; c64: KickAss's petscii_mixed: capitals $c1-$da, lowercase $41-$5a
{include:"equates.asm"}

;;;
;;; Everything is assembled where it runs (or, for the modules, where it
;;; waits swapped out), in address order: orig only moves forward, so a
;;; part that outgrows its space stops the build. tools/split-ml.py cuts
;;; the result into the files the boot loads. Addresses: equates.asm.
;;;

;;;
;;; buffer page: $0e00
;;;

	orig bufpage
{include:buffer-page.asm}

;;;
;;; wedge jump table ($1900), RS-232 jump table ($1912) and interface jump
;;; table ($1927). The RS-232 entries are rts until a driver is loaded
;;; (&,16); the wedge's entries go through glue.asm into cfg_rom.
;;;

	orig wedgemem
	jmp wedge_far+0		; trapoff
	jmp wedge_far+7		; trapon
	jmp wedge_far+14	; loadprg
	jmp wedge_far+21	; arraysav
	jmp wedge_far+28	; arrayres
	jmp wedge_far+35	; forcegc

	orig rs232
	area 21, $60		; rts

	orig outastr
hcd00:
	jmp outastr_ml
hcd03:
	jmp usetbl_far	; the wedge calls this in cfg_rom
hcd06:
	jmp swapper0
hcd09:
	jmp swapagn0
hcd0c:
	jmp trace_far	; the wedge calls this in cfg_rom
hcd0f:
	jmp chkspcl0
hcd12:
	jmp convchr0
hcd15:
	jmp fnvar0
hcd18:
	jmp fnvar2
hcd1b:
	jmp evalstr0
hcd1e:
	jmp evalbyt0
hcd21:
	jmp evalint0
hcd24:
	jmp evalfil0

; 11/16/2026: the status line's indicators (status.asm)
	orig draw_status_line
	jmp draw_status_line0
	jmp rs_txwin0	; rs_txwin, $19a2
	jmp rs_rxwin0	; rs_rxwin, $19a5


;;;
;;; & jump table: $1a00
;;;

	orig jmptbl
{include:"jmptb.asm"}
; 11/07/2026: after it, the 80-column lightbar's second page
{include:"lbar2.asm"}
; 12/10/2026: the color theme (thmtbl, pagecol: equates.asm), at a fixed
; address for im and i/IM.lightbar's {sym:}s. As ml.low loads it, Image's
; own grays
	addrcheck thmtbl
	orig thmtbl
	byte 12		; +0: the mask's values (&,69's color 12, rows 16-24)
	byte 15		; +1: the mask's labels (&,69's color 15, rows 16-24)
	byte 15		; +2: the lightbar's background (irq7h)
	byte 1		; +3: the lightbar's highlight (irq7h)
; +4 (pagecol): the chat page window's flash, a color each 1/10 second
; (irq1c). A theme sets it to its highlight, labels, values, background,
; values, labels
	byte 1,15,12,11,12,15
	addrcheck protostart

;;;
;;; intro "protocol": runs at protostart, once, at boot (and setup again
;;; from im's "sys 7171")
;;;

	orig protostart
{include:"intro.asm"}

;;;
;;; wedge: $2f00
;;;

	orig wedge_exec_address
	embed "wedge.bin"
	addrcheck tempscn	; 128: the screen save buffers start at $3300
	align $100,$00
wedge_pages = (* - wedge_exec_address) / 256

;;;
;;; $3581-$35ff: center_lo.asm (the MCI tab; &,15,7 and &,15,8's stubs)
;;;

	orig $3581
{include:"center_lo.asm"}

; 12/10/2026: thmcol: .a, a VIC color (0-15), through the color theme
; (thmtbl): 12 (the mask's values), 15 (its labels) and 1 (the white bars:
; rows 22-24) become the theme's values, labels and highlight; other colors
; as they are. .x changed; .y kept. For thmmap (&,69), irq1 (row 24) and
; status.asm's r80_row (80 columns' right half). Here: $e000-$fbff and the
; glue are full
thmcol:
	ldx #0
	cmp #12
	beq thmcol1
	inx
	cmp #15
	beq thmcol1
	ldx #3
	cmp #1
	bne thmcol9
thmcol1:
	lda thmtbl,x
thmcol9:
	rts
	addrcheck glue

;;;
;;; glue: $3600-$3fff
;;;

	orig glue
{include:"glue.asm"}
; the mask's numbers, from trace0 (shdlr.asm; $e000-$fbff has no room)
{include:"trace.asm"}
; the status line's indicators: shared, for the IRQ and the NMI
{include:"status.asm"}
; 11/24/2026: &,15,9, BASIC's PRINT (USING) into a string; its buffer is
; $3f00-$3ffe
{include:"using.asm"}
; 11/29/2026: swaps with bank 1's hidden top, where the modules wait
{include:"hiswap.asm"}

	addrcheck usebuf

;;;
;;; modules: each starts at its *_load_address from equates.asm, the one
;;; place module addresses are set (intro.asm and the swapper use them
;;; too). orig only moves forward, so a module that outgrows its slot
;;; stops the build instead of running into the next one. Where each one
;;; runs (*_exec_address) and waits swapped out (*_swap_address) is in
;;; equates.asm as well.
;;;

;;;
;;; text editor: $7000
;;;

	orig editor_load_address
	embed "editor.bin"
	align $100,$00
editor_pages = (* - editor_load_address) / 256

;;;
;;; garbage collection: $8000
;;;

	orig gc_load_address
	embed "gc.bin"
	align $100,$00
gc_pages = (* - gc_load_address) / 256

;;;
;;; extended command set: $8400
;;;

	orig ecs_load_address
	embed "ecs.bin"
	align $100,$00
; 128: the whole module, not just ecs.bin: ecs.bin ends at ecsdefs, and the
; definitions after it run to ecs+ecsdefs_size ($a00, ecs.asm), up to the
; struct module. Counted from ecs.bin (4 pages), the swapper exchanged only
; the first 4; the rest stayed in the run area at protostart, where ++
; overlays load over them: ECS commands defined there went "Unknown"
ecs_pages = (struct_load_address - ecs_load_address) / 256

;;;
;;; structures: $8e00
;;;

	orig struct_load_address
	embed "struct.bin"
	align $100,$00
struct_pages = (* - struct_load_address) / 256

;;;
;;; swap1: $9400
;;;

	orig swap1_load_address
	embed "swap1.bin"
	align $100,$00
swap1_pages = (* - swap1_load_address) / 256

;;;
;;; swap2: $9800
;;;

	orig swap2_load_address
	embed "swap2.bin"
	align $100,$00
swap2_pages = (* - swap2_load_address) / 256

;;;
;;; swap3: $9c00
;;;

	orig swap3_load_address
	embed "swap3.bin"
	align $100,$00
swap3_pages = (* - swap3_load_address) / 256

;;;
;;; resident ML: $c000-$cfff, then $e000-$feff
;;;

	orig romtab
{include:"romtab.asm"}

{include:"strio.asm"}

{include:"mcicm.asm"}

{include:"chrio.asm"}

{include:"dskio.asm"}

{include:"setup.asm"}

{include:"varbl.asm"}


	addrcheck resident_lo_end

;;;
;;; $d000-$dfff: bank 0's RAM under I/O (11/20/2026), run through farcall
;;; in cfg_io: &,15,7, &,15,8 and their counting. Nothing there may touch
;;; I/O (output, local). ml.io loads it (boot.asm; split-ml.py)
;;;

	orig $d000
{include:"center.asm"}
{include:"widest.asm"}
{include:"widest2.asm"}
	addrcheck locals_exec
	orig locals_exec
{include:"locals.asm"}	; 12/18/2026: local variables (the wedge calls it)
{include:"widest3.asm"}	; 12/21/2026: &,15,8,s,w,a$
	addrcheck $e000

	orig resident_hi

{include:"irqhn.asm"}

{include:"miscl.asm"}

{include:"shdlr.asm"}

{include:"vdc.asm"}

{include:"modem.asm"}

{include:"calls.asm"}

; 11/29/2026: swapper0 and swapagn0 are in hiswap.asm (glue's area),
; sharing its loop

getversn:
	lda #version_length
	sta var
	lda #<version
	sta var+1
	lda #>version
	sta var+2
	ldx #var_a_string ;a$
	jsr putvar

	ldy #4
@:
	lda versnum,y
	sta var,y
	dey
	bpl <@
	ldx #15
	jmp putvar ;lp

scrnset:
	sta blnkflag
	sta $d030
	stx $d011
	rts

; find a BASIC variable

findvar1:
	jmp ptrget1

; relink BASIC program lines

relink:
	jmp linkprg

; FAC1 to text at $0100 (c64: jsr $bddd, FOUT): mcicm.asm's cvar prints it
fpout:
	jmp fout

; make a dynamic string

makeroom:
	jmp makerm1

; a GOSUB frame on BASIC 7's run-time stack (bstkptr), where its RETURN
; looks: the c64 pushed it onto the CPU's, which on the 128 left 5 bytes
; there and made the RETURN a ?return without gosub. Below $0800 the
; stack is full: ?out of memory, as BASIC's GOSUB says. Keeps .x .y (the
; line, for mlgoto).
mlgosub:
	txa
	pha
	tya
	pha
	sec
	lda bstkptr
	sbc #5
	tax
	lda bstkptr+1
	sbc #0
	cmp #$08
	bcs mlgosub1
	ldx #16		; out of memory
	jmp farjmp_error
mlgosub1:
	stx bstkptr
	sta bstkptr+1
	ldy #0
	lda #$8d	; 'gosub' token
	sta (bstkptr),y
	iny
	lda curlin	; c64: $39
	sta (bstkptr),y
	iny
	lda curlin+1	; c64: $3a
	sta (bstkptr),y
	iny
	lda txtptr	; c64: $7a
	sta (bstkptr),y
	iny
	lda txtptr+1	; c64: $7b
	sta (bstkptr),y
	pla
	tay
	pla
	tax
mlresume:
mljump:
	jsr mlgoto
	jmp farjmp_newstt	; c64: $a7ae

; set txtptr to line .x (lo) .y (hi): GOTO past its linget
mlgoto:
	stx linnum	; c64: $14
	sty linnum+1	; c64: $15
	jmp gotol	; c64: jsr $a8a3 (goto+3)

;* output a$
outspace:
	txa
	beq outspac2
outspac1:
; .x: number of spaces to output
	lda #$20	; " "
	jsr xchrout
	dex
	bne outspac1
outspac2:
	rts

outcomma:
	lda #0
outcomm1:
	clc
	adc #10
	bcs outastr0
	cmp modclm
	bcc outcomm1
	sec
	sbc modclm
	tax
	jsr outspace
outastr0:
	jsr chrget
	beq outastr2
outastr1:
	cmp #$3b	; semicolon
	beq outastr0
	cmp #comma	; ","
	beq outcomma
	jsr getstr
	stx var+1
	sty var+2
	sta var
	jsr outstr
	jsr chrgot
	bne outastr1
outastr2:
	rts
outastr_ml:
	jsr chrgot
	bne outastr1
	ldx #1
	jmp prtvar

getstr:
	jsr frmevl	; c64: $ad9e
	bit valtyp	; c64: $0d, $80=numeric
	bpl getval
	jsr frestr	; c64: $b6a3: frestr
	tax
	jmp getstr1
getval:
	jsr fout	; c64: $bddd
	lda #<$100
	sta index_24	; c64: $22
	lda #>$100
	sta index_24+1	; c64: $23
	ldx #0
getval1:
	lda $100,x
	beq getstr1
	inx
	bne getval1
getstr1:
	txa
	ldx index_24	; c64: $22
	ldy index_24+1	; c64: $23
	rts

fnvar0:
	jsr chkcom
	jsr ptrget	; c64: $b08b
	ldx varpnt	; c64: $47
	ldy varpnt+1	; c64: $48
	rts
; fnvar1 (&,60's array element): its address in linnum, where the
; struct code reads it (c64: $14/$15, its linnum). This stored it in
; curlin ($3b, BASIC's line number) and the readers went through $14/$15,
; whatever that held: struct puts wrote their bytes to a random address
; (strings, the screen) and the line number became the element's address
fnvar2:
	jsr fnvar
	stx linnum	; c64: $14
	sty linnum+1	; c64: $15
	rts

evalstr0:
	jsr chkcom	; c64: $aefd
	jsr frmevl	; c64: $ad9e
	jsr frestr	; c64: $b6a3
	ldx index_24	; c64: $22
	ldy index_24+1	; c64: $23
	rts

evalbyt0:
	jsr chkcom
	jsr chrgot	; c64: $0079
	jsr getbytc	; c64: $b79e (getbytc+3): the 128's has no chrget
	rts

evalint0:
	jsr chkcom
	jsr frmnum
	jsr getadr
	ldx linnum	; c64: $14
	ldy linnum+1	; c64: $15
	rts

evalfil0:
	jsr chkcom
	jsr getfile
	rts

convchr0:
	jsr chkspcl
	cmp #0
	bmi convchr1
	cmp #64
	bcc convchr1
	eor #64
convchr1:
	and #127
	rts

chkspcl0:
	cmp #$85
	bcc chkspcl1
	cmp #$8d
	bcs chkspcl1
	stx cxsav
	sec
	sbc #$85
	tax
	lda spchars,x
	ldx cxsav
chkspcl1:
	cmp #0
	rts

usetbl0:
	sta sareg	; c64: 780
	stx sxreg	; c64: 781
	sty syreg	; c64: 782

; get index into jump table in X
	asl
	tax

; get the address from the jump table with interrupts disabled
; to avoid race conditions where interrupt code changes addresses in the
; jump table
; puts the address in Y(lo)/X(hi)

	php
	sei
	lda jmptbl,x
	tay
	lda jmptbl+1,x
	tax
	plp

; 11/02/2026: whether BASIC made this call (amp_basic, glue.asm), kept on
; the stack: an ML call inside it, through usetbl1, sets amp_basic to 0

	lda amp_basic
	pha

; if the target is in a swapped-out module (bank 1, gc_swap_address up to
; the ML at romtab), call it through caller (calls.asm), which swaps it in;
; anything else is visible as it is

	lda #<caller
	sta jump+1
	lda #>caller
	sta jump+2
	cpx #>editor_swap_address	; 11/29/2026: the editor too (&,74-77)
	bcc usetbl2
	cpx #>romtab
	bcc jump
usetbl2:
	sty jump+1
	stx jump+2
	ldx sxreg	; c64: 781
	ldy syreg	; c64: 782

; jump to the target (self modifying code sets the address)

jump:
	jsr $ffff
; the result in sareg, for BASIC's peek (sub.modem: &,4 then
; peek({sym:sareg})), and the flags from it, as the c64 left them
	sta sareg	; c64: 780
; 11/02/2026: a call from BASIC ends with strfixes (miscl.asm): the
; strings it left in Image's buffers become strings of their own
	pla		; amp_basic
	beq usetbl9
	jsr strfixes
usetbl9:
	lda sareg	; c64: 780
nothing:
	rts

; new system chrout routine

; (reached through newout_far in glue.asm, in cfg_ml)
newout:
	jmp out

; the KERNAL's own CHROUT handler, which iosetup saves in oldout_vec
oldout:
	jsr farcall
	byte cfg_rom
oldout_vec:
	word $ffff
	rts

; Image's IRQ work, once a frame: reached through irq_far (glue.asm) in
; cfg_ml on the VIC raster interrupt, before the KERNAL's own handler.
;
; c64: "raster" took over the VIC's raster interrupt and split the screen
; at lines 106 and 234, switching $d018 between the user's case (mupcase)
; and the lowercase set; its second half ran this. The 128's split is in
; glue.asm's irq_far, at the mask's top row.

newirq:
	inc jiffy	; c64: rast1, once a frame
irqt:
	lda #$00
	beq newirq0
	dec irqt+1
	bne newirq1
newirq0:
	jsr irq
	lda irqcount
	sta irqt+1
newirq1:
	rts

; 12/10/2026: &,69's color (evalbyt, into .x) through the color theme
; (thmcol), for the status area's rows (16-24): 15, the mask's labels, 12,
; its values, and 1, rows 22-23's white bars, become the theme's; reverse
; (bit 7) and the other bits kept. Rows 0-15 as they are. Here, not in
; dispstr: $e000-$fbff had 36 bytes left
thmmap:
	jsr evalbyt
	lda dispstr6+1	; the row
	cmp #16
	bcc thmmap9
	txa
	tay
	and #$0f
	jsr thmcol
	sta thmmap1+1
	tya
	and #$f0
thmmap1:
	ora #0		; (the theme's color)
	tax
thmmap9:
	rts

; far call to the error handler

farerr:
	jmp farjmp_error

; &,28's array pointer restore, at a fixed address the wedge (assembled
; before this) jumps to
	addrcheck arrayres_hi
	orig arrayres_hi
{include:"arrays.asm"}
{include:"ansicup.asm"}	; 11/15/2026: &,70's ANSI cursor position
{include:"usevarn.asm"}	; 11/27/2026: &,73, for &,9's numbers
{include:"lockown.asm"}	; 12/28/2026: &,13,3,n

	addrcheck resident_hi_end
