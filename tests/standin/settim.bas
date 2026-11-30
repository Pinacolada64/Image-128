1 rem &,62,h,m (irqhn's settim) sets the tod clock: h 1-12 am, 81-92 pm
2 rem (92 = 12 pm). writing hour 12 flips the cia's pm bit, which settim
3 rem means to undo (12 and 92 swapped). each case sets the clock, then
4 rem reads the hours register ($dc0b, 56331): got | want, each hour 12
5 rem twice in a row too (the flip only came when the byte changed). "done"
8 sys 7171:poke 2794,0:poke 2787,1:poke 53252,80
10 &chr$(147)
20 for i=1 to 8:read h,w:&,62,h,30:g=peek(56331):x=peek(56328)
22 &"&,62,"+str$(h)+",30: hours $"+hex$(g)+" | want $"+hex$(w)+mid$("  *",1-(g<>w),2)+chr$(13):next
24 data 92,146,92,146,12,18,12,18,81,129,92,146,11,17,12,18
30 &"done"+chr$(13)
40 goto 40
