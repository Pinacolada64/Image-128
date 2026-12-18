; hiswap.asm -- swap pages between bank 1's hidden top and bank 0; and the
; swapper (iface+6) and swapagn (iface+9), which share its loop
;
; 11/29/2026: the swapped-out modules (ml.mod: the editor, gc, ecs, struct,
; swap1-3) wait in bank 1 at $c000-$efff, park_offset ($3000) above the
; addresses that name them (*_swap_address, $9000-$bfff, which the & table
; and caller use as before). With rcr_shared, $c000-$ffff is bank 0's
; common RAM whatever bank is selected, so that part of bank 1 can't be
; seen: around the copy hiswap turns the shared top off ($d506 bit 3) and
; selects bank 1 with RAM, not I/O, at $d000 (cfg_io), then puts both
; back. That frees bank 1's $9000-$bfff for BASIC's variables (vartop
; $c000: 32K, was 20K).
;
; While the shared top is off, Image's resident ML ($c000-$feff) and the
; KERNAL's interrupt code in RAM are out of sight: so this runs here, in
; glue's area (bottom common RAM), with interrupts off and RS-232 off, as
; the swapper always did; and bank 1's own NMI and IRQ vectors point at
; hirti, an rti, in case one comes anyway (a RESTORE key NMI).
;
; hiswap: .a = the bank 1 page (hidden: name page + >park_offset), .y = the
; bank 0 page, .x = how many pages (calls.asm's callswap, in cfg_ml).
; swapper0: the same registers, swapped as they're seen in cfg_ml, no
; banking (was ml.asm's own copy, moved here to share the loop).
; swapagn0: swap the same pages again, the same way.

swapper0:
	pha
	lda #0		; no banking
	beq hiswap0	; (always)
hiswap:
	pha
	lda #1		; bank 1's hidden top
hiswap0:
	sta hibank+1
	pla
	sta hisrc+1
	sty hidst+1
	stx hisiz+1
swapagn0:
	lda #stat_swp
	ldx #1
	jsr draw_status_line
; 11/30/2026: and draw it now in 80 columns (the user's request): there
; draw_status_line only marks it, for vdcstat to draw on the main line,
; and that never ran between Swp on and off. stat_vdc draws each changed
; indicator (in 40 columns, on the VDC no one sees); the next vdcstat
; draws Swp off
	jsr stat_vdc
	jsr rsdisab
	sei
hisrc:
	lda #0
	sta fac2+1	; source page (bank 1)
hidst:
	lda #0
	sta fac2+3	; destination page (bank 0)
hisiz:
	lda #0
	sta fac2+4	; pages
	ldy #0
	sty fac2
	sty fac2+2
hibank:
	lda #0
	beq hiswp1
	lda mmurcr
	pha
	and #%11110111	; the shared top off: bank 1's own $c000-$ffff
	sta mmurcr
	lda $ff00
	pha
	lda #cfg_io	; bank 1, all RAM (no I/O at $d000)
	sta $ff00
	lda #<hirti
	sta $fffa	; bank 1's NMI and IRQ vectors: an rti
	sta $fffe
	lda #>hirti
	sta $fffb
	sta $ffff
	ldy #0
; two pointers: fac2/fac2+1 and fac2+2/fac2+3 (c64: $69/$6a, $6b/$6c)
hiswp1:
	lda (fac2),y
	tax
	lda (fac2+2),y
	sta (fac2),y
	txa
	sta (fac2+2),y
	iny
	bne hiswp1
	inc fac2+1
	inc fac2+3
	dec fac2+4
	bne hiswp1
	lda hibank+1
	beq hiswp2
	pla
	sta $ff00	; cfg_ml again (I/O back)
	pla
	sta mmurcr	; the shared top back
hiswp2:
	cli
	jsr rsinabl
	lda #stat_swp
	ldx #0
	jmp draw_status_line
hirti:
	rti
