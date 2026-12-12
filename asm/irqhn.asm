;*irq routine

;* counter to execute a different
;* part of the routine each jiffy

irq:
	jsr irq9	; cursor stuff
	jsr irq10
	inc idlejif
; caseflag: $7f strips the date's capitals for the uppercase/graphics set
; (mupcase 1). With the mask on, the status line is in the mask's rows,
; which irq_far (glue.asm) keeps in the lowercase set: keep them then.
	lda scnmode	; c64: lda mupcase only (its split put the status
	beq irqcase	; line in the lowercase set too, with the mask on)
	lda mupcase
irqcase:
	lsr
	ror
	eor #$ff
	cmp caseflag
	beq irq0
	sta caseflag
	jsr dispdate
irq0:
	ldy #0
	lda irqtbl,y
	sta irqjmp+1
	iny
	lda irqtbl,y
	sta irqjmp+2
	iny
	cpy #16
	bcc irq0a
	ldy #0
irq0a:
	sty irq0+1
irqjmp:
; target of self-modifying code
	jmp $ffff
irqtbl:
	word irq1 ;page
	word irq2 ;time
	word irq3 ;blanker
	word irq4 ;handle lightbar f-keys?
	word irq5_128 ;carrier (128: and the speed first: setup.asm)
	word irq6 ;flag
	word irq7 ;display lightbar checkmarks
	word irq4 ;handle lightbar f-keys?

caseflag:
	byte 255

;* chat page

irq1:
	ldy #4
	dey
	bpl irq1a
	ldy #4
irq1a:
	sty irq1+1
irq1z:
	ldx #5
	dex
	bpl irq1b
	lda timeset
	bne irq1g
	lda irq1e+1
	eor #10
irq1g:
	sta irq1e+1
	ldx #5
irq1b:
	stx irq1z+1
	lda scnmode
	bne irq1e
	lda chatpage
	bne irq1c
	ldx #0
irq1c:
	lda pagecol,x
; 11/25/2026: in 80 columns the window is row 22's columns 64-79 on the VDC,
; drawn by status.asm's r80_row in r80_pagec (the main line draws it: the
; VDC can't be written from an interrupt). The VIC's cells 24-39 here were
; copied to the VDC's columns 24-39, under P= and V=, so the flash showed
; there (the user's)
	bit mode
	bmi irq1p
	ldx #15
irq1d:
	sta acolr+24,x
	dex
	bpl irq1d
	bmi irq1e	; (x is $ff)
irq1p:
	jsr r80_pageset	; (status.asm, in the glue: the resident area is full)
irq1e:
	lda #1		; 1, or 11 while flashing (timeset 0)
; 12/10/2026: row 24's white is the color theme's highlight (thmtbl+3)
	cmp #11
	beq irq1h
	lda thmtbl+3
irq1h:
	ldy #39
irq1f:
	sta tcolr,y
	dey
	bpl irq1f
	rts

; pagecol, the flash's colors, is in lbar2.asm (12/10/2026: the color
; theme sets them)

;* update time on screen

timeflag:
	byte 0

irq2:
	lda min
	ldx timeflag
	bne irq2a
	cmp bootdate+5
	beq ha872
irq2a:
	sta bootdate+5
	ldx #0
	stx timeflag
	jsr gettsr
	beq irq2b
	cmp #101
	bcs irq2b
	sec
	sbc #1
	jsr settsr
irq2b:
	lda hrs
	sta bootdate+4
	ldx ten
	cmp #$12
	bne ha86f
	lda bootdate+5
	bne ha86f
	inc bootdate
	lda bootdate
	cmp #8
	bcc ha832
	lda #1
	sta bootdate
ha832:
	ldy bootdate+1
	lda bootdate+2
	cmp ha560-1,y
	bne ha84d
	lda #0
	sta bootdate+2
	lda bootdate+1
	sed
	clc
	adc #1
	sta bootdate+1
ha84d:
	lda bootdate+2
	sed
	clc
	adc #1
	sta bootdate+2
	cld
	lda bootdate+1
	cmp #$13
	bne ha86e
	lda #1
	sta bootdate+1
	lda bootdate+3
	sed
	clc
	adc #1
	sta bootdate+3
ha86e:
	cld
ha86f:
	jsr makdate
	jsr alarm
ha872:
	lda scs
	jsr bcdtoa
	pha
	txa
	tay
	pla
	ldx #$17
	jsr dispdt
	tya
	jsr dispdt
	jsr gettsr
	beq ha083
	lda #$59
	sed
	sec
	sbc scs
	cld
; display tsr
ha083:
	jsr bcdtoa
	pha
	txa
	tay
	pla
	ldx #$24
	jsr dispdt
	tya
	jsr dispdt
	lda tsr2
	bne tchk1
	jsr gettsr
	beq tchk1
	lda #<copyrite
	sta jmptbl
	lda #>copyrite
	sta jmptbl+1
tchk1:
	jsr gettsr
	cmp tsr2
	sta tsr2
	bne tchk2
	jsr disptime
tchk2:
	rts

; Read the "time still remaining"
; returns
;   A = the value of tr%
;   X = preserved
;   Y = trashed
;   flags set with load of A

gettsr:
	txa
	pha
	ldx #var_tr_integer
	jsr gvarptr
	stx getts1+1
	sty getts1+2
	stx setts1+1
	sty setts1+2
	ldy #1
	pla
	tax
getts1:
; target of self-modifying code
	lda $ffff,y
	rts
settsr:
	pha
	jsr gettsr
	pla
setts1:
; target of self-modifying code
	sta $ffff,y
	rts

;* make string out of current date
;* for d1$ (convert from 6 byte to
;* 11 byte format)

mkdate:
	pha
	lsr
	lsr
	lsr
	lsr
	jsr mkdate1
	pla
mkdate1:
	and #$0f
	ora #$30
	sta d1str,y
	iny
	rts

mult3:
	tya
	sta mult3a+1
	asl
	clc
mult3a:
	adc #$00
	tay
	rts

makdate:
	ldy #0
	lda bootdate
	jsr mkdate1
	lda bootdate+3
	jsr mkdate
	lda bootdate+1
	jsr mkdate
	lda bootdate+2
	jsr mkdate
	lda bootdate+4
	jsr mkdate
	lda bootdate+5
	jsr mkdate
dispdate:
	ldy bootdate
	jsr mult3
	ldx #0
dispd1:
	lda daytbl,y
	jsr dispdt
	iny
	cpx #3
	bne dispd1
	lda #' '
	jsr dispdt
	lda bootdate+1
	cmp #$10
	bcc dispd1a
	sbc #6
dispd1a:
	tay
	dey
	jsr mult3
dispd2:
	lda montbl,y
	jsr dispdt
	iny
	cpx #7
	bne dispd2
	lda #' '
	jsr dispdt
	lda d1str+5
	cmp #'0'
	bne dispd3
	lda #' '
dispd3:
	jsr dispdt
	lda d1str+6
	jsr dispdt
	lda #comma
	jsr dispdt
	lda #' '
	jsr dispdt
	lda #'2'
	jsr dispdt
	lda #'0'
	jsr dispdt
	lda d1str+1
	jsr dispdt
	lda d1str+2
	jsr dispdt
	lda #' '
	jsr dispdt
	lda d1str+7
	and #$31
	cmp #'0'
	bne dispd4
	lda #' '
dispd4:
	jsr dispdt
	lda d1str+8
	jsr dispdt
	lda #':'
	jsr dispdt
	lda d1str+9
	jsr dispdt
	lda d1str+10
	jsr dispdt
	lda #':'
	jsr dispdt
	lda scs
	pha
	lsr
	lsr
	lsr
	lsr
	ora #$30
	jsr dispdt
	pla
	and #$0f
	ora #$30
	jsr dispdt
	lda #' '
	jsr dispdt
	lda d1str+7
	cmp #'8'
	bcs dispd5
	lda #'A'
	bne dispd6
dispd5:
	lda #'P'
dispd6:
	jsr dispdt
	lda #'M'
	jsr dispdt
	lda #' '
;* convert to screen, store it
dispdt:
	pha
	and caseflag
	cmp #128
	bcs dispdt1
dispdt2:
	cmp #64
	bcc dispdt1
	and #63
dispdt1:
	ora #$80
	sta tdisp+1,x
dispdt3:
	inx
	pla
	rts

;* convert bcd to ascii
bcdtoa:
	tax
	lsr
	lsr
	lsr
	lsr
	ora #$30
	tay
	txa
	and #$0f
	ora #$30
	tax
	tya
	rts

;* display time remaining

disptime:
	ldx #32		; a space at column 33 (dispdt: tdisp+1+x), before
	lda #' '	; time left (no indicator there since I went to 32)
	jsr dispdt
	jsr gettsr
	beq dt0
	cmp #101
	bcc dt01
	lda #101
	jsr settsr
	lda #'-'
	tay
	bne dt3
dt01:
	sec
	sbc #1
dt0:
	ldy #$30
dt1:
	cmp #10
	bcc dt2
	sbc #10
	iny
	bne dt1
dt2:
	ora #$30
dt3:
	pha
	tya
	jsr dispdt
	pla
	jsr dispdt
	lda #':'
	jmp dispdt

irq3:
	jsr chkblnk
	beq irq3a
	lda blnkflag
	bne irq3a
	inc blnkcntr
	bne irq3b
scrnoff:
	ldx #$0b
	lda #1
	bne scrnon1
scrnon:
	ldx #$1b
	lda #0
scrnon1:
	jsr scrnset
irq3a:
	lda #0
	sta blnkcntr
irq3b:
	rts
chkblnk:
	ldx #11
	jmp chkflag

bits:
	byte 1,2,4,8,16,32,64,128

; backward compatibility with mxor location

mxor_compat:
	lda mxor

mxor_shadow:
	cmp #0 ; target of self-modifying code
; 10/28/2026: beq, not bne (as in the C64 source): bne went on to "changed"
; when mxor hadn't changed, and so set the DCD-invert flag (58, $3a) from
; mxor on every pass, clearing it while mxor was 0 (as it nearly always
; is), whatever the lightbar or &,52 had set; and when mxor had changed it
; did nothing. Now a new mxor value is applied once, and the flag is
; otherwise left alone
	beq mxor_unchanged

mxor_changed:
	sta mxor_shadow+1
	cmp #0
	beq mxor_cleared

mxor_set:
	lda flag_dcd_addr
	ora #flag_dcd_l_mask
	sta flag_dcd_addr
	rts

mxor_cleared:
	lda flag_dcd_addr
	and #~flag_dcd_l_mask
	sta flag_dcd_addr

mxor_unchanged:
	rts

; update dcd-r flag based on carrier check
; invert if dcd-l flag is set

carrier_update:
	lda flag_dcd_addr
	and #flag_dcd_l_mask
	bne carrier_update_inverted

carrier_update_normal:
	lda carrier
	and #$10
	bne carrier_update_present

carrier_update_not_present:

	lda #1
	sta carrst

	lda #stat_car
	ldx #0
	jsr draw_status_line

	lda flag_dcd_addr
	and #~flag_dcd_r_mask
	sta flag_dcd_addr
	rts

carrier_update_inverted:
	lda carrier
	and #$10
	bne carrier_update_not_present

carrier_update_present:

	lda carrst
	ora #128
	sta carrst

	lda #stat_car
	ldx #1
	jsr draw_status_line

	lda flag_dcd_addr
	ora #flag_dcd_r_mask
	sta flag_dcd_addr
	rts

; update carrier flags/display interrupt timeslot

irq5:
	jsr mxor_compat
	jsr carrier_update
; intentional fall-through

; update the bottom-left corner of the screen

bottom_left_check_update:
	lda flag_asc_addr
	and #flag_asc_l_mask
	bne bottom_left_check_cleared

bottom_left_check_set:
	lda #$fa ; reverse checkmark
	sta tdisp
	rts

bottom_left_check_cleared:
	lda #$a0 ; reverse space
	sta tdisp
	rts

irq6:
	lda carrst
	and #127
irq6a:
; target of self-modifying code
	cmp #1
	beq irq6b

; carrst low bits changed

	sta irq6a+1

	cmp #0
	bne irq6b
	lda #1
	sta someflag
irq6b:
	lda flag_loc_addr
	and #flag_loc_l_mask
irq6c:
; target of self-modifying code
	cmp #0
	beq irq6d
	sta irq6c+1
	cmp #0
	beq irq6d
	lda carrst
	and #127
	beq irq6d
	lda #1
	sta someflag
irq6d:
	lda flag_frd_addr
	and #flag_frd_l_mask
	ldy #0
; TODO probably can eliminate the tax here by reordering
	tax
	beq irq6e
	ldy comqc
	sty mcolor
irq6e:
	sty fredmode
	rts

;* display lightbar checkmarks
irq7:

; self modifying code changes this

	ldy #1
	lda bar
	and #63
	sta bar
	cpy #0
	beq irq7z
	lda scnmode
	bne irq7z
	lda #0
	sta irq7+1
	lda tmpbar
	pha
	lda bar
	and #7
	sta tmpbar
	asl
	asl
	adc tmpbar
	sta tmpbar
	lda bar
	and #$38
	sta irq7a+1
	asl
	clc

irq7a:

; self modifying code changes this

	adc #0
	tay
	lda bar
	lsr
	lsr
	lsr
	asl
	tax
	lda chktbl+1,x
	pha
	lda chktbl+0,x
	ldx #0
irq7b:
	jsr irq7h
	cpx #20
	bcc irq7b
	pla
irq7c:
	jsr irq7h
	cpx #40
	bcc irq7c
; 11/07/2026: on the 80-column screen, the other page of the pair too (irq7n,
; lbar2.asm, which looks at the mode itself: $e000-$fbff has no room)
	jsr irq7n
	pla
	sta tmpbar
irq7z:
	rts

; display either a space or a checkmark for a lightbar flag

irq7d:
	lsr
	pha
	lda #' '
	bcc irq7e
	lda #$7a ; "checkmark"
irq7e:
	jsr irq7f
	pla
	rts

irq7j:
	lda bartbl,y
	iny

; write a single character to the on-screen lightbar

irq7f:
	ora #$80
irq7f1:
; self-modifying code changes this (irq7n: lbar2)
	sta ldisp,x
irq7g:

; self-modifying code changes this

	lda #15
irq7g1:
; self-modifying code changes this (irq7n: lbar2c)
	sta lcolr,x
	inx
	rts

irq7h:
	pha

; set the highlight color for this lightbar position: the color theme's
; (thmtbl, lbar2.asm; 12/10/2026)

	lda thmtbl+2	; background
	cpx tmpbar
	bne irq7i
	lda thmtbl+3	; highlight
irq7i:
	sta irq7g+1

	pla
	jsr irq7d
	pha
	jsr irq7j
	jsr irq7j
	jsr irq7j
	pla
	jmp irq7d

chkflag:
	ldy #5
chkflags:
	lda $ff
	pha
	stx $ff
	txa
	and #7
	tax
	lda bits,x
	pha
	lda $ff
	lsr
	lsr
	lsr
	and #$0f
	tax
	pla

; at this point:
; A = bit mask
; X = index into the flag bytes
; Y = function number

	iny
	dey
	beq chkflag0
	dey
	beq chkflag1
	dey
	beq chkflag2
	dey
	beq chkflag3
	dey
	beq chkflag4
	dey
	beq chkflag5
chkflag6:
	sta chktbl,x
chkflag7:
	inc irq7+1
chkflag8:
	tax
	pla
	sta $ff
	txa
	rts

; clear a flag

chkflag0:
	eor #$ff
	and chktbl,x
	jmp chkflag6

; set a flag

chkflag1:
	ora chktbl,x
	jmp chkflag6

; toggle a flag

chkflag2:
	eor chktbl,x
	jmp chkflag6

; read a flag (basic, result in a%)

chkflag3:
	ldy #0
	sty varbuf
	and chktbl,x
	beq chkflg3a
	iny
chkflg3a:
	sty varbuf+1
	ldx #var_a_integer
	jsr putvar
	jmp chkflag8

; set selected position

chkflag4:
	lda $ff
	sta bar
	jmp chkflag7

; read a flag (ml), result in accumulator

chkflag5:
	and chktbl,x
	jmp chkflag8

tmpbar:
	byte 0

fkey:
	ldx tmpkey
	lda shflag	; c64: 653
	and #CONTROL_KEY; 4
	bne fkey1
	inx
fkey1:
; 10/20/2026: Image BBS 3.1's fix (ImageBBS3 7b580bc): Ctrl/C= + f1-f8
; could lock up the BBS. vars holds each ML variable's offset from the
; start of BASIC's variables, and this used it as an address, so it read
; a "length" and pointer from near $0000 and copied up to 255 bytes into
; fkeybuf. Now gvarptr finds the variable, as everywhere else, and the
; length is cut to 75, the most i/IM.macros' Function Key Editor takes
; (fkeybuf: index, 75 characters, 0; there's room for 245 at $100a).
; The variables and strings are in bank 1, which cfg_ml maps in.
	lda 3
	pha
	lda 4
	pha
	txa
	clc
	adc #40		; f1$-f8$ are ML variables 40-47
	tax
	jsr gvarptr	; x/y: the string's descriptor (length, pointer)
	stx 3
	sty 4
	ldy #0
	lda (3),y
	cmp #76
	bcc fkey1a
	lda #75
fkey1a:
	pha
	iny
	lda (3),y
	tax
	iny
	lda (3),y
	sta 4
	stx 3
	pla
	tax
	beq fkey3
	ldy #0
fkey2:
	lda (3),y
	sta fkeybuf+1,y
	iny
	dex
	bne fkey2
	lda #0
	sta fkeybuf+1,y
	lda #1
	sta fkeybuf
fkey3:
	pla
	sta 4
	pla
	sta 3
fkey4:
	rts

; c64: Image replaced the KERNAL's IRQ, so irq9 did its jobs: update the
; jiffy clock ($ffea), blink the cursor (the screen editor's $ea24/$ea1c)
; and scan the keyboard ($ea87). On the 128 the KERNAL's handler still
; runs after newirq (glue.asm's irq_far) and does all three.
irq9:
	rts

irq10:
	lda sndtim1
	beq irq10a
	dec sndtim1
	bne irq10d
	lda sndwav1
	ldx sndwav2
	ldy sndwav3
	jsr irq10c
irq10a:
	lda sndtim2
	beq irq10d
	dec sndtim2
	bne irq10d
	lda #0
	tax
	tay
	jsr irq10c
	lda sndrept
	beq irq10d
	cmp #255
	beq irq10b
	dec sndrept
irq10b:
	lda sndtim1a
	sta sndtim1
	lda sndtim2a
	sta sndtim2
	lda sndwav3
	ora #1
	tay
	lda sndwav2
	ora #1
	tax
	lda sndwav1
	ora #1
irq10c:
	sta $d404
	stx $d40b
	sty $d412
irq10d:
	rts

settim:
	lda #$01
	byte $2c
setalm:
	lda #$81
	sta ciacrb
	cmp #$81
	beq settim2
	lda #1
	sta timeflag
	cpx #12
	bne settim1
	ldx #92
	bne settim2
settim1:
	cpx #92
	bne settim2
	ldx #12
settim2:
	txa
	jsr settim3
; 11/30/2026: the CIA flips the PM bit when hour 12 is written, which the
; 12/92 swap above counts on; but (VICE, as the 6526's comparator) only
; when the byte written differs from the register's: writing $12 over a
; $12 already there (the Lt. Kernal's boot sets the clock first) left
; 12 PM as 12 AM, and $92 over $92 12 AM as 12 PM. Write another hour
; first, so the hour always changes (a real 6526 flips on any write of 12)
	pha
	lda #1
	sta hrs
	pla
	sta hrs
	tya
	jsr settim3
	sta min
	lda #0
	sta scs
	sta ten
	lda #$01
	sta ciacrb
	rts
settim3:
	ldx #0
settim4:
	cmp #10
	bcc settim5
	sbc #10
	inx
	bne settim4
settim5:
	sta $ff
	txa
	asl
	asl
	asl
	asl
	ora $ff
	rts

irq4:
	lda lstx	; c64: 197. last key pressed
	cmp oldkey
	beq irq4c
	sta oldkey
	cmp #3
	bcc irq4c
	cmp #7
	bcs irq4c
	and #3
	asl
	sta tmpkey
	lda shflag		; c64: 653 C=, Ctrl, Shift hit?
	cmp #COMMODORE_KEY	; 2
	bcs irq4d
	and #1
	sta shfkey
	ora tmpkey
	asl
	tay
	jsr irq4b
	sta irq4a+1
	iny
	jsr irq4b
	sta irq4a+2
irq4a:
	jmp $ffff
irq4b:
; target of self-modifying code
	lda ktbl1,y
irq4c:
	rts
irq4d:
	jmp fkey

tmpkey:
	byte 0
oldkey:
	byte 64
shfkey:
	byte 0

ktbl1:
	word t1fk1,t1fk2
	word t1fk3,t1fk4
	word t1fk5,t1fk6
	word t1fk7,t1fk7

t1init:
	ldy #0
	jsr chkflags
	ldx #<ktbl1
	ldy #>ktbl1
usekey:
	stx irq4b+1
	sty irq4b+2
	rts
t1fk1:
	ldx scnlock
	bne t1fk3b
	ldx scnmode
	jmp setmode1
t1fk2:
	lda blnkflag
	bne t1fk2a
	jmp scrnoff
t1fk2a:
	jmp scrnon
t1fk3:
	dec bar
t1fk3a:
	inc irq7+1
t1fk3b:
	rts
t1fk4:
	sec
	lda bar
	sbc #8
t1fk4a:
	sta bar
	jmp t1fk3a
t1fk5:
	inc bar
	jmp t1fk3a
t1fk6:
	clc
	lda bar
	adc #8
	jmp t1fk4a
t1fk7:
	lda bar
	asl
	ora shfkey
	pha
	tax
	ldy #2
	jsr chkflags
	pla
	cmp #2
	beq t1fk7a
	cmp #6
	beq t1fk7b
	cmp #12
	beq t1fk7c
	rts
t1fk7a:
	jmp t3init ;acs
t1fk7b:
	jmp t2init ;tsr
t1fk7c:
	lda outptr6+1
	eor #1
	sta outptr6+1
	rts

;edit users time
ktbl2:
	word t2fk1,t2fk2
	word t2fk3,t2fk4
	word t2fk5,t2fk6
	word t2fk7,t2fk7

t2init:
	ldx #<ktbl2
	ldy #>ktbl2
	jmp usekey
t2fk1:
	lda #0
	byte $2c
t2fk2:
	lda #101
t2fk2a:
	jmp settsr
t2fk3:
	ldx #1
	byte $2c
t2fk4:
	ldx #10
t2fk4a:
	jsr gettsr
	tay
l1:
	cpy #101
	beq t2fk4b
	iny
	dex
	bne l1
t2fk4b:
	tya
	jsr settsr
	jmp disptime
t2fk5:
	ldx #1
	byte $2c
t2fk6:
	ldx #10
t2fk6a:
	jsr gettsr
	tay
t2fk6_loop:
	cpy #0
	beq t2fk6b
	dey
	dex
	bne t2fk6_loop
t2fk6b:
	jmp t2fk4b
t2fk7:
	ldx #6
	jmp t1init

;edit users access
ktbl3:
	word t3fk1,t3fk2
	word t3fk5,t3fk5
	word t3fk3,t3fk3
	word t3fk7,t3fk7

t3init:
	ldx #<ktbl3
	ldy #>ktbl3
	jsr usekey
	ldx #var_ac_integer
	jsr gvarptr
	stx t3ini1+1
	sty t3ini1+2
	stx t3fk7a+1
	sty t3fk7a+2
	ldy #1
t3ini1:
; target of self-modifying code
	lda $ffff,y
	and #$0f
	ora #$b0
	sta adisp+22
	rts
t3fk3:
	dec adisp+22
	lda adisp+22
	cmp #$b0
	bcs t3fk3a
t3fk2:
	lda #$b9
	sta adisp+22
t3fk3a:
	rts
t3fk5:
	inc adisp+22
	lda adisp+22
	cmp #$ba
	bcc t3fk5a
t3fk1:
	lda #$b0
	sta adisp+22
t3fk5a:
	rts
t3fk7:
	lda adisp+22
	and #$0f
	ldy #1
t3fk7a:
; target of self-modifying code
	sta $ffff,y
	ldx #2
	jmp t1init

; code relies on the order of these two

minhi:
	byte 0
minlo:
	byte 0

; convert time of day into minute of the day
; input:
; Y - hour of the day in BCD format
; X - minute of the hour in BCD format
; output:
; minhi/minlo - minute of the day? (0 to 1439)

cminute:
	lda #0
	sta minhi
	lda bootdate+4
	and #$7f
	cmp #$12
	bne cmin1
	lda #0
cmin1:
; A = hours in BCD ($00 to $11)
	cmp #$10
	bcc cmin2
	sec
	sbc #($10-10)
cmin2:
; A = hours in binary (0 to 11)
	sta minlo
	asl
	adc minlo
	asl
	adc minlo
	asl
	adc minlo
	sta minlo
; (minlo/minhi) = hours * 15 (0 to 165)
	lda bootdate+4
	bpl cmin_not_pm
cmin_is_pm:
	lda #180
	jsr cmin_sum
cmin_not_pm:
; (minlo/minhi) = hours_am_pm * 15 (0 to 345)
	asl minlo
	rol minhi
	asl minlo
	rol minhi
; (minlo/minhi) = hours * 60 (0 to 1380)
	lda bootdate+5
	and #$70
	sta cmin_not_pm1+1
	lsr
	lsr
	clc
cmin_not_pm1:
; target of self modifying code
	adc #0
	lsr
	jsr cmin_sum
	lda bootdate+5
	and #$0f
; intentional fall-through

cmin_sum:
	clc
	adc minlo
	sta minlo
	bcc cmin_sum_no_carry
	inc minhi
cmin_sum_no_carry:
	rts

alarm:

; calculate minute of the day

	jsr cminute

; assign to mn% variable

	ldx #var_mn_integer
	jsr gvarptr
	stx alarmy+1
	sty alarmy+2
	ldy #1
alarmx:
	lda minhi,y
alarmy:
	sta minhi,y
	dey
	bpl alarmx

;

	lda #0
alarm0:
	sta alarm1+1
alarm1:

; target of self-modifying code

	ldx #0
	lda alarmtb,x
	bne alarm2
	lda alarmtb+1,x
	tax
	ldy #5
	jsr chkflags
	bne alarm3
	beq alarm6
alarm2:
	lda alarmtb+1,x
	beq alarm6
alarm3:
	ldx alarm1+1
	lda alarmtb+2,x
	cmp minhi
	bne alarm4
	lda alarmtb+3,x
	cmp minlo
	bne alarm4
; 11/02/2026: the on time acts only on the alarm's days: alarmtb+6 (the
; checkmark's high byte, unused before) is a mask, bit 0 Sunday ... bit 6
; Saturday; 0 is every day, as every e.alarms had it. The off time acts on
; any day, so an alarm on late one day and off early the next still clears
; its checkmark
	lda alarmtb+6,x
	beq alarm3a
	ldy bootdate	; today, 1 (Sunday) to 7
	and daybits-1,y
	beq alarm6	; not one of its days
alarm3a:
	ldy #1
	bne alarm5
alarm4:
	lda alarmtb+4,x
	cmp minhi
	bne alarm6
	lda alarmtb+5,x
	cmp minlo
	bne alarm6
	ldy #0
alarm5:
	lda alarmtb+7,x
	tax
	jsr chkflags
alarm6:
	lda alarm1+1
	clc
	adc #8
	bpl alarm0

	lda flag_net_addr
	and #flag_net_l_mask
	beq alarm8
	ldy #0
alarm7:
	lda netalrm,y
	cmp minhi
	bne alarm10
	lda netalrm+1,y
	cmp minlo
	beq alarm9
alarm10:
	iny
	iny
	cpy #48
	bcc alarm7
alarm8:
	rts
alarm9:
	lda flag_net_addr
	ora #flag_net_r_mask
	sta flag_net_addr
	rts

; an alarm's day bits, by weekday (alarm3)
daybits:
	byte 1,2,4,8,16,32,64

	ldx bootdate+5 ; minute
	ldy bootdate+4 ; hours
