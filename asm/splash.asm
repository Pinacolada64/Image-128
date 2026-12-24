; splash.asm -- the splash tests: shows the splash screen, waits for a key,
; and puts the text screen back. RUN it on the 40- or the 80-column screen:
; it draws the one the editor is on ($d7). A test program for now: boot.asm
; doesn't use it.
;
; splash1.asm, splash2.asm and splash3.asm each include this with a design
; chosen: "splash test", "splash test 2" and "splash test 3".
;
; The pictures are splash40.dat and splash80.dat, drawn and packed by
; tools/splash.py, which describes the packing (unpack, below).
;
; 40 columns: a hires bitmap in bank 1's RAM, bitmap $2000 and colors
; $1c00, with the VIC pointed at bank 1 ($d506 bit 6). The text screen in
; bank 0 isn't touched, and a boot could load the ML into bank 0 with the
; picture still up: the MMU's shared RAM is only for the 8502, so the VIC
; sees bank 1 even after intro shares the bottom 16K.
;
; 80 columns: the text screen with a character set of our own (up to 510
; characters), so it works with 16K of VDC RAM and has 16 colors. The
; KERNAL's DLCHR puts the normal characters back.

{alpha:alt}
{include:"equates.asm"}

src	= $fb		; the packed data
dst	= $fd		; where it goes (40 columns: in bank 1)
kyndx	= $d1		; [128 OS] characters left of a function key's text
vm2	= $0a2d		; [128 OS] the editor's $d018 for its bitmap screen
stavec	= $02b9		; [128 OS] indsta's zero page pointer
indsta	= $ff77		; .a to (pointer),y in bank .x
dlchr	= $ff62		; the character ROM to the VDC's RAM
getkey	= $ffe4		; getin
print	= $ffd2		; chrout

pic_bitmap = $2000	; both in bank 1
pic_color  = $1c00

vdcadr	= $d600
vdcdat	= $d601

	orig $1c01

; BASIC stub: 10 SYS7181
	byte $0b,$1c,$0a,$00,$9e,$37,$31,$38,$31,$00,$00,$00

	lda $d020
	sta old_border
	lda #0
	sta $d020
	bit mode
	bmi do80
	jsr show40
	jsr waitkey
	jsr hide40
	jmp finish
do80:
{ifdef:design2b}
	jsr detect64
	bcs have64
	ldy #0
no64:
	lda no64msg,y
	beq finish
	jsr print
	iny
	bne no64	; always
have64:
	jsr show80b
	jsr waitkey
	jsr hide80b
	jmp finish
{endif}
	jsr show80
	jsr waitkey
	jsr hide80
finish:
	lda old_border
	sta $d020
	rts

; ----- wait for a key, and throw away the rest of a function key's text
waitkey:
	lda #0
	sta ndx
	sta kyndx
waitkey1:
	jsr getkey
	beq waitkey1
	lda #0
	sta ndx
	sta kyndx
	rts

; ----- 40 columns
show40:
; the colors black first, so nothing shows until the bitmap's there
	lda #<put40
	ldx #>put40
	jsr setput
	jsr color40
	ldx #4		; 4 pages: 1024
	ldy #0
show40a:
	txa
	pha
	tya
	pha
	lda #0
	jsr put40
	pla
	tay
	pla
	tax
	iny
	bne show40a
	dex
	bne show40a

; the bitmap mode on, below the picture. graphm and vm2 are what the
; editor's IRQ sets the VIC from 60 times a second
	lda mmurcr
	sta old_rcr
	lda graphm
	sta old_graphm
	lda vm2
	sta old_vm2
	jsr border
	lda #$78	; colors $1c00, bitmap $2000
	sta vm2
	sta $d018
	lda #$20	; bitmap, not split, not multicolor
	sta graphm
	lda $d011
	and #$7f
	ora #$20
	sta $d011
	lda mmurcr
	and #$3f
	ora #$40	; the VIC sees bank 1
	sta mmurcr
	cli

	lda #<pic40
	ldx #>pic40
	jsr setsrc
	lda #<pic_bitmap
	sta dst
	lda #>pic_bitmap
	sta dst+1
	jsr unpack
	jsr color40
	jmp unpack

color40:
	lda #<pic_color
	sta dst
	lda #>pic_color
	sta dst+1
	rts

hide40:
	lda #clear_screen	; the text screen, not showing yet
	jsr print
	jsr border
	lda old_vm2
	sta vm2
	lda old_graphm
	sta graphm
	lda vm1
	sta $d018
	lda $d011
	and #$5f
	sta $d011
	lda old_rcr
	sta mmurcr
	cli
	rts

; wait for the raster to be below the picture, and return with the
; interrupts off (they go back on with cli)
border:
	sei
border1:
	bit $d011
	bmi border1	; from the start of it, not its last line
border2:
	bit $d011
	bpl border2
	rts

; .a to the next byte in bank 1
put40:
	pha
	lda #dst
	sta stavec
	pla
	ldx #1
	ldy #0
	jsr indsta
	inc dst
	bne put40a
	inc dst+1
put40a:
	rts

; ----- 80 columns
show80:
	ldx #10		; the cursor off
	jsr vdcrd
	sta old_r10
	lda #$20
	jsr vdcwr
	jsr black80	; hide the text while the characters change
	ldx #26		; a black background
	jsr vdcrd
	sta old_r26
	and #$f0
	jsr vdcwr

; the character set: 8 bytes a character, in the VDC's 16
	lda #<pic80
	ldx #>pic80
	jsr setsrc
	lda #<putfont
	ldx #>putfont
	jsr setput
	lda #0
	sta fontrow
	ldy #$20	; $2000
	jsr vdcat
	jsr unpack
; the characters, then their colors
	lda #<put80
	ldx #>put80
	jsr setput
	lda #0
	ldy vdcscrn
	jsr vdcat
	jsr unpack
	lda #0
	ldy vdcattr
	jsr vdcat
	jmp unpack

hide80:
	jsr black80
	jsr dlchr
	ldx #26
	lda old_r26
	jsr vdcwr
	lda #clear_screen
	jsr print
	ldx #10
	lda old_r10
	jmp vdcwr

{ifdef:design2b}
; ----- 80 columns as a bitmap, 640x200: "splash test 2b". The VDC needs
; 64K: the bitmap is at $0000 (16000 bytes) and its colors at $4000
show80b:
	ldx #10		; the cursor off
	jsr vdcrd
	sta old_r10
	lda #$20
	jsr vdcwr
	ldx #26		; a black border
	jsr vdcrd
	sta old_r26
	and #$f0
	jsr vdcwr
	ldx #$40	; all the RAM 0, so nothing shows while it changes
	jsr zero80
	ldx #28		; the VDC's RAM as 64K
	jsr vdcrd
	sta old_r28
	ora #$10
	jsr vdcwr
	ldx #$48
	jsr zero80
	ldx #20		; the colors' address
	jsr vdcrd
	sta old_r20
	lda #$40
	jsr vdcwr
	inx
	jsr vdcrd
	sta old_r21
	lda #0
	jsr vdcwr
	ldx #25		; bitmap mode, with colors
	jsr vdcrd
	sta old_r25
	ora #$c0
	jsr vdcwr

	lda #<pic80
	ldx #>pic80
	jsr setsrc
	lda #<put80
	ldx #>put80
	jsr setput
	lda #0
	tay
	jsr vdcat
	jsr unpack
	lda #0
	ldy #$40
	jsr vdcat
	jmp unpack

hide80b:
	ldx #$48
	jsr zero80
	lda old_r28
	ldx #28
	jsr vdcwr
	ldx #$40
	jsr zero80
	lda old_r20
	ldx #20
	jsr vdcwr
	lda old_r21
	inx
	jsr vdcwr
	lda old_r25
	ldx #25
	jsr vdcwr
	jmp hide80

; .x pages of the VDC's RAM from $0000 to 0, by the chip itself
zero80:
	stx count
	lda #0
	tay
	jsr vdcat
	ldx #24		; fill, not copy
	jsr vdcrd
	and #$7f
	jsr vdcwr
zero80a:
	lda #0
	jsr put80	; a byte, and 255 more of it
	lda #255
	ldx #30
	jsr vdcwr
	dec count
	bne zero80a
	rts

; carry set: 64K of VDC RAM (as vdc.asm's vdc_detect_ram). With 16K, $4300
; is the same byte as $4200
detect64:
	ldx #28
	jsr vdcrd
	sta old_r28
	ora #$10
	jsr vdcwr
	lda #$55
	jsr probe
	bne detect1
	lda #$aa
	jsr probe
	bne detect1
	clc
	byte $24	; (bit: skips the sec)
detect1:
	sec
	php
	lda old_r28
	ldx #28
	jsr vdcwr
	jsr dlchr	; what the probe wrote over
	plp
	rts

probe:
	sta byteval
	ldy #$42
	jsr probeat
	lda byteval
	jsr put80
	ldy #$42
	jsr probeat
	jsr vdcrd31
	sta byteval
	ldy #$43
	jsr probeat
	jsr vdcrd31
	cmp byteval
	rts
probeat:
	lda #0
	jmp vdcat
vdcrd31:
	ldx #31
	jmp vdcrd

old_r20:	byte 0
old_r21:	byte 0
old_r25:	byte 0
old_r28:	byte 0
no64msg:
	ascii "this one needs 64k of video ram."
	byte 13,0
{endif}

; every attribute black
black80:
	lda #0
	ldy vdcattr
	jsr vdcat
	ldy #8		; 8 times 250: 2000
black80a:
	ldx #250
black80b:
	txa
	pha
	lda #0
	jsr put80
	pla
	tax
	dex
	bne black80b
	dey
	bne black80a
	rts

putfont:
	jsr put80
	inc fontrow
	lda fontrow
	and #7
	bne putfont2
	ldy #8		; the 8 bytes the VDC doesn't show
	lda #0
putfont1:
	jsr put80
	dey
	bne putfont1
putfont2:
	rts

; .a to the VDC's RAM, at the next address
put80:
	ldx #31
; .a to VDC register .x
vdcwr:
	stx vdcadr
vdcwr1:
	bit vdcadr
	bpl vdcwr1
	sta vdcdat
	rts

; VDC register .x to .a
vdcrd:
	stx vdcadr
vdcrd1:
	bit vdcadr
	bpl vdcrd1
	lda vdcdat
	rts

; the VDC's next address: .a low, .y high
vdcat:
	pha
	tya
	ldx #18
	jsr vdcwr
	pla
	inx
	jmp vdcwr

; ----- unpacking
; a stream: 1-127, that many bytes as they are; 128-255, the next byte
; n-125 times; 0, the end. src is left at the next stream
unpack:
	jsr getsrc
	tax
	beq unpack9
	bmi unpack3
	stx count
unpack1:
	jsr getsrc
	jsr put
	dec count
	bne unpack1
	beq unpack	; always
unpack3:
	sec
	sbc #125
	sta count
	jsr getsrc
	sta byteval
unpack4:
	lda byteval
	jsr put
	dec count
	bne unpack4
	beq unpack	; always
unpack9:
	rts

put:
	jmp $ffff	; put40, putfont or put80 (setput)

setput:
	sta put+1
	stx put+2
	rts

setsrc:
	sta src
	stx src+1
	rts

; design 2's data runs past $4000, under BASIC's ROM: RAM there for the read
getsrc:
	ldy #0
	ldx mmucr
	lda #$0e	; bank 0's RAM, the KERNAL and I/O
	sta mmucr
	lda (src),y
	stx mmucr
	inc src
	bne getsrc1
	inc src+1
getsrc1:
	rts

old_border:	byte 0
old_rcr:	byte 0
old_graphm:	byte 0
old_vm2:	byte 0
old_r10:	byte 0
old_r26:	byte 0
fontrow:	byte 0
count:		byte 0
byteval:	byte 0

{ifdef:design2}
pic40:
	embed "splash2-40.dat"
pic80:
	embed "splash2-80.dat"
{endif}
{ifdef:design2b}
pic40:
	embed "splash2-40.dat"
pic80:
	embed "splash2-80b.dat"
{endif}
{ifdef:design3}
pic40:
	embed "splash3-40.dat"
pic80:
	embed "splash3-80.dat"
{endif}
{ifdef:design1}
pic40:
	embed "splash40.dat"
pic80:
	embed "splash80.dat"
{endif}
