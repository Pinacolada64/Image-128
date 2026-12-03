; menu2.asm -- "++ menu2": the cursor menus of i.IM, i.SM, i.UU, i.lo.im
; and i/lo.login+. &,16,x,size,element,...: x 0 adds an item, 1 adds items
; from arrays, 2 draws the menu and runs it, 3 runs it again (the item
; table: size bytes an item, from the array element given).
;
; Ported to the 128 on 2026-10-22 (the C64's addresses in the comments):
; - runs at protostart ($1c00), called through &,16 in cfg_ml, so the
;   item table (an array element) and the strings are in bank 1, and
;   BASIC through the ROM stubs (chkcom, ptrget, frmevl, frestr, chrgot,
;   getbytc, frmnum, getadr)
; - the item pointer is $fb/$fc (c64: $14/$15, which BASIC 7 uses for its
;   operators and garbage collection); farcall keeps it across the ROM
;   calls, and only putvar (at the end) changes it
; - BASIC 7: varpnt $49/$4a, linnum $16/$17 (getadr's result), and
;   frestr leaves the string's address in $24/$25 (c64: $47/$48, $14/$15,
;   .x/.y and $22/$23)
; - no 6510 port to set (c64: lda #r6510_normal / sta $01)

{alpha:alt}	; c64: KickAss's petscii_mixed: capitals $c1-$da, lowercase $41-$5a
{include:"equates.asm"}

	orig protostart	; c64: $c000

	jmp ovlchk	; &,16,254 first (ovlver.asm)
ml:
	stx ml1+1
	sty stsize
	jsr fnvarx1
	stx menubase
	sty menubase+1
ml1:
	ldx #0
	bne ml2
	jmp addstr
ml2:
	dex
	bne ml3
	jmp addarr
ml3:
	dex
	bne ml4
	jmp usemenu
ml4:
	dex
	bne ml5
	jmp cursmenu
ml5:
	rts

fnvarx:
	jsr chkcom
	jsr ptrget	; c64: $b08b
	ldx varpnt	; c64: $47
	ldy varpnt+1	; c64: $48
	rts
fnvarx1:
	jsr fnvarx
	stx free_fb	; c64: $14
	sty free_fc	; c64: $15
	rts

evalbytx:
	jsr chkcom
	jsr chrgot	; c64: $0079
	jmp getbytc	; c64: $b79e

evalstrx:
	jsr chkcom
	jsr frmevl	; c64: $ad9e
	jsr frestr	; c64: $b6a3
	ldx index_24	; 128: frestr leaves the address here
	ldy index_24+1	; (c64: in .x/.y)
	cmp #0
	rts

getword:
	jsr chkcom	; c64: $aefd
	jsr frmnum	; c64: $ad8a
	jsr getadr	; c64: $b7f7
	ldx linnum	; c64: $14
	ldy linnum+1	; c64: $15
	rts

putvar:
	lda #30
	jmp usetbl1
xchrout0:
	cmp # 32
	bcc xchrout2
	cmp #128
	bcc xchrout3
	cmp #133
	bcc xchrout2
	cmp #140
	bcc xchrout3
	cmp #160
	bcc xchrout2
xchrout3:
	inx
xchrout:
	sta $fe
xchrout1:
	lda #24
	jmp usetbl1
xchrout2:
	rts
xgetin:
	lda #23
	jmp usetbl1

stsize:
	byte 0
stcount:
	byte 0

addstr:
	jsr evalstrx ;key$
	ldx #0
	ldy #0
	cmp #1
	beq addstr1
	lda (index_24),y	; c64: ($22),y
	tax
	iny
addstr1:
	lda (index_24),y	; c64: ($22),y
	ldy #7
	sta (free_fb),y
	dey
	txa
	sta (free_fb),y
	ldy #8
	lda #0
	sta (free_fb),y
	iny
	sta (free_fb),y
	jsr evalstrx ;type$
	sta stcount
	stx addstr2+1
	sty addstr2+2
	ldy #10
	ldx #0
	cmp #0
	beq addstr3
addstr2:
	lda $ffff,x
	inx
	sta (free_fb),y
	iny
	cpx #4
	bcs addstr4
	cpx stcount
	bcc addstr2
addstr3:
	lda #0
	sta (free_fb),y
	iny
	inx
	cpx #4
	bcc addstr3
addstr4:
	jsr evalstrx ;title$
	sta stcount
	stx addstr5+1
	sty addstr5+2
	ldy #14
	ldx #0
	cmp #0
	beq addstr6
addstr5:
	lda $ffff,x
	inx
	sta (free_fb),y
	iny
	cpy stsize
	bcs addstr7
	cpx stcount
	bcc addstr5
addstr6:
	lda #0
	sta (free_fb),y
	iny
	cpy stsize
	bcc addstr6
addstr7:
	rts

keyvalue:
	byte 0
itemsiz:
	byte 0
bitvalue:
	word 0
titlsize:
	byte 0
maxcount:
	byte 0
chkcount:
	byte 0
addcount:
	byte 0
maxadd:
	byte 0
arrvalue:
	word 0

addarr:
	lda free_fb
	pha
	lda free_fc
	pha
	jsr evalstrx ;key$
	ldy #0
	lda (index_24),y	; c64: ($22),y
	sta keyvalue
	jsr evalstrx ;type$
	stx addarr6+1
	sty addarr6+2
	jsr evalbytx
	stx itemsiz
	jsr fnvarx ;flags
	stx addarr2+1
	sty addarr2+2
	jsr getword
	stx bitvalue+1
	sty bitvalue
	jsr fnvarx ;type
	stx addarr5+1
	sty addarr5+2
	jsr fnvarx ;title
	stx addarr7+1
	sty addarr7+2
	jsr evalbytx
	stx titlsize
	jsr evalbytx
	stx maxcount
	jsr evalbytx
	stx maxadd
	jsr getword
	stx arrvalue
	sty arrvalue+1
	pla
	sta free_fc
	pla
	sta free_fb
	lda #0
	sta addcount
	sta chkcount
	lda maxcount
	bne addarr1
	jmp addarrd
addarr1:
	ldx #1
addarr2:
	lda $ffff,x
	and bitvalue,x
	bne addarr4
	dex
	bpl addarr2
	jmp addarr9
addarr4:
	lda #0
	ldy #6
	sta (free_fb),y
	lda keyvalue
	iny
	sta (free_fb),y
	lda arrvalue+1
	iny
	sta (free_fb),y
	lda arrvalue
	iny
	sta (free_fb),y
	ldx #1
addarr5:
	lda $ffff,x
	asl
	asl
	tax
	ldy #10
addarr6:
	lda $ffff,x
	sta (free_fb),y
	iny
	inx
	cpy #14
	bcc addarr6
	ldx #0
addarr7:
	lda $ffff,x
	sta (free_fb),y
	iny
	inx
	cpx titlsize
	bcs addarr8
	cpx stsize
	bcc addarr7
addarr8:
	inc keyvalue
	inc addcount
	clc
	lda free_fb
	adc stsize
	sta free_fb
	bcc addarr9
	inc free_fc
addarr9:
	clc
	lda addarr2+1
	adc itemsiz
	sta addarr2+1
	bcc addarra
	inc addarr2+2
addarra:
	clc
	lda addarr5+1
	adc itemsiz
	sta addarr5+1
	bcc addarrb
	inc addarr5+2
addarrb:
	clc
	lda addarr7+1
	adc itemsiz
	sta addarr7+1
	bcc addarrc
	inc addarr7+2
addarrc:
	inc arrvalue+1
	bne addarre
	inc arrvalue
addarre:
	inc chkcount
	lda chkcount
	cmp maxcount
	bcs addarrd
	lda addcount
	cmp maxadd
	bcs addarrd
	jmp addarr1
addarrd:
	lda #0
	sta varbuf
	lda chkcount
	sta varbuf+1
	ldx #var_a_integer
	jsr putvar
	lda #0
	sta varbuf
	lda addcount
	sta varbuf+1
	ldx #var_b_integer
	jmp putvar

calcbase:
	lda menubase
	ldy menubase+1
	cpx #0
	beq calcb3
calcb1:
	clc
	adc stsize
	bcc calcb2
	iny
calcb2:
	dex
	bne calcb1
calcb3:
	sta free_fb
	sty free_fc
	rts

linkleft:
	lda a
	sec
	sbc r
	ldx x
	bne putlink
	ldx c
linkl1:
	clc
	adc r
	dex
	bne linkl1
	ldx y
	bne linku1
	lda n
	sec
	sbc #1
	jmp putlink
linkrigh:
	lda a
	clc
	adc r
	ldx x
	inx
	cpx c
	bne putlink
	ldx c
linkr1:
	sec
	sbc r
	dex
	bne linkr1
	ldx y
	inx
	cpx r
	bne linkd1
	lda #0
	beq putlink
linkdown:
	lda a
linkd1:
	clc
	adc #1
	cmp n
	bne putlink
	lda #0
	beq putlink
linkup:
	lda a
linku1:
	sec
	sbc #1
	cmp #255
	bne putlink
	lda n
	sec
	sbc #1
putlink:
	cmp n
	bcc putl1
	lda #0
putl1:
	sta (free_fb),y
	iny
	rts

menubase:
	word 0
n:
	byte 0
w:
	byte 0
r:
	byte 0
c:
	byte 0
a:
	byte 0
x:
	byte 0
y:
	byte 0
px:
	byte 0
py:
	byte 0
sx:
	byte 0
sy:
	byte 0
cp:
	byte 0

usemenu:
	jsr evalbytx
	stx n
	jsr evalbytx
	stx w
	jsr evalbytx
	stx c
	jsr evalbytx
	stx r
	jsr evalbytx
	stx sx
	jsr evalbytx
	stx sy
	jsr evalbytx
	stx cp
	lda #0
	sta x
usemh:
	jsr putback
	inc x
	lda x
	cmp c
	bcc usemh
	jsr putend
	lda #0
	sta x
usem0:
	jsr puttop
	inc x
	lda x
	cmp c
	bcc usem0
	jsr putend
	lda #0
	sta y
usem1:
	lda y
	sta a
	clc
	adc sy
	sta py
	lda sx
	sta px
	lda #0
	sta x
usem2:
	lda a
	cmp n
	bcc usem3
	jsr putblank
	jmp usemb
usem3:
	ldx a
	jsr calcbase
	ldy #0
	lda px
	sta (free_fb),y
	iny
	lda py
	sta (free_fb),y
	iny
	jsr linkup
	jsr linkdown
	jsr linkrigh
	jsr linkleft
	jsr putitem
usemb:
	lda a
	clc
	adc r
	sta a
	lda px
	clc
	adc w
	clc
	adc #2
	sta px
	inc x
	lda x
	cmp c
	beq usemc
	jmp usem2
usemc:
	jsr putend
	inc py
	inc y
	lda y
	cmp r
	beq usemd
	jmp usem1
usemd:
	lda #0
	sta x
useme:
	jsr putblank
	inc x
	lda x
	cmp c
	bcc useme
	jsr putend
	lda #0
	sta x
usemf:
	jsr putlast
	inc x
	lda x
	cmp c
	bcc usemf
	jsr putend
	lda #0
	sta x
usemg:
	jsr putback
	inc x
	lda x
	cmp c
	bcc usemg
	jsr putend
	jmp cursm0

putend:
	lda #reverse_on
	jsr xchrout
	lda #' '
	jsr xchrout
	lda #13
	jmp xchrout

put0:
	lda #cursor_blue
	jsr xchrout
	lda #reverse_on
	jsr xchrout
	lda #' '
	jsr xchrout
	lda #cursor_cyan
	jsr xchrout
	lda #' '
	jmp xchrout

puttop:
	jsr put0
	ldx #1
putt1:
	lda #' '
	jsr xchrout
	inx
	cpx w
	bne putt1
put2:
	lda #cursor_blue
	jsr xchrout
	lda #' '
	jmp xchrout

putback:
	lda #cursor_blue
	jsr xchrout
	lda #reverse_on
	jsr xchrout
	lda #' '
	jsr xchrout
	lda #' '
	jsr xchrout
	ldx #0
	beq putx1

putlast:
	lda #cursor_blue
	jsr xchrout
	lda #reverse_on
	jsr xchrout
	lda #' '
	jsr xchrout
	lda #' '
	jsr xchrout
	lda #reverse_off
	jsr xchrout
	ldx #0
putx1:
	lda #' '
	jsr xchrout
	inx
	cpx w
	bne putx1
	rts

putblank:
	jsr put0
	ldx #1
putb1:
	lda #' '
	jsr xchrout
	inx
	cpx w
	bne putb1
put1:
	lda #cursor_blue
	jsr xchrout
	lda #reverse_off
	jsr xchrout
	lda #' '
	jmp xchrout

putitem:
	jsr put0
	ldx #1
	ldy #10
puti3:
	lda (free_fb),y
	beq puti4
	jsr xchrout0
	iny
	cpy #14
	bcc puti3
puti4:
	lda #cursor_white
	jsr xchrout
	ldy #6
	lda (free_fb),y
	beq puti5
	jsr xchrout
	inx
puti5:
	ldy #7
	lda (free_fb),y
	jsr xchrout0
	lda #cursor_cyan
	jsr xchrout
	lda #' '
	jsr xchrout0
	ldy #14
puti7:
	lda (free_fb),y
	beq puti8
	jsr xchrout0
	iny
	cpy stsize
	bcs puti8
	cpx w
	bcc puti7
puti8:
	cpx w
	bcs puti9
	lda #' '
	jsr xchrout
	inx
	bne puti8
puti9:
	jmp put1

findflag:
	byte 0
key1:
	byte 0
key2:
	byte 0

cursmenu:
	jsr evalbytx
	stx n
	jsr evalbytx
	stx cp
cursm0:
	lda #1
	sta case
	lda #0
	sta key1
	sta key2
cursm1:
	ldx cp
	jsr curscalc
cursm2:
	ldx cp
	jsr calcbase
	jsr xgetin
	ldx key1
	stx key2
	sta key1
	cmp #13
	beq cursm3
	cpx #'['
	bne cursm5
	ldy #2
	cmp #'A'
	beq cursm4
	iny
	cmp #'B'
	beq cursm4
	iny
	cmp #'C'
	beq cursm4
	iny
	cmp #'D'
	beq cursm4
cursm5:
	ldy #2
	cmp #cursor_up
	beq cursm4
	iny
	cmp #cursor_down
	beq cursm4
	iny
	cmp #cursor_right
	beq cursm4
	iny
	cmp #cursor_left
	beq cursm4
	ldx #0
	jsr calcbase
	ldx #0
	stx findflag
cursm7:
	ldy #7
	lda (free_fb),y
	cmp key1
	bne cursm7c
cursm7a:
	dey
	lda (free_fb),y
	beq cursm7b
	cmp key2
	bne cursm7c
	stx cp
	jmp cursm8
cursm7b:
	stx cp
	inc findflag
cursm7c:
	clc
	lda free_fb
	adc stsize
	sta free_fb
	lda free_fc
	adc #0
	sta free_fc
	inx
	cpx n
	bcc cursm7
	lda findflag
	bne cursm8
	jmp cursm2
cursm8:
	ldx cp
	jsr curscalc
cursm3:
	lda cp
	sta varbuf+1
	lda #0
	sta varbuf
	ldx #var_a_integer
	jmp putvar
cursm4:
	lda (free_fb),y
	cmp #255
	beq cursm9
	sta cp
cursm9:
	jmp cursm1

curscalc:
	jsr calcbase
	ldy #0
	lda (free_fb),y
	tax
	iny
	lda (free_fb),y
	tay

cursposn:
	lda #70
	jmp usetbl1

; &,16,254: the build date and time in a$ (12/01/2026, i.VER)
ovl_entry = ml
{include:"ovlver.asm"}

