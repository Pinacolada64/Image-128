1 rem &,69 on a status row's left half in 80 columns (rows 16-24, columns
2 rem 0-39, kept on the VIC screen): 11/30/2026 it copies the row to the vdc
3 rem at once (vdcsrow), not up to 8 jiffies later (vdcstat). draws three
4 rem characters on rows 20 and 17 with the mask on, then reads the vdc's
5 rem cells straight after (registers 18/19, 31) and compares them with the
6 rem vic's: "same" now, "not yet" before. prints "done"
8 sys 7171:poke 2794,0:poke 2787,1:poke 53252,80
10 &chr$(147):&,18,1:vb=peek(2606)*256
20 r=20:&,69,5,r,"zqx",1:gosub 100
22 r=17:&,69,5,r,"jkw",1:gosub 100
30 &,70,0,2:&"done"+chr$(13)
40 goto 40
100 f=0:for c=5 to 7:a=vb+r*80+c
110 poke 54784,18:poke 54785,int(a/256):poke 54784,19:poke 54785,a and 255
120 poke 54784,31:v=peek(54785):w=peek(1024+r*40+c):if v<>w then f=f+1
130 next:o$="same":if f then o$="not yet"
140 &,70,0,r-16:&"row"+str$(r)+": "+o$+chr$(13):return
