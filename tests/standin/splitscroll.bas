1 rem the 80-column scroll, checked by what it leaves in vdc ram
2 rem (tools/splitscroll.py dumps it at each stop): 30 rows of text, each in
3 rem its own color, mask on and off (&,18), the window's top (229, sctop) at
4 rem 0, 6 and 15; then the mask changed and 3 more lines (hidden rows with
5 rem text in them scroll, or come back)
8 sys 7171:poke 2794,0:poke 2787,1:poke 53252,80:r$=chr$(13)
10 c$=chr$(5)+chr$(28)+chr$(30)+chr$(159)+chr$(156)+chr$(158)+chr$(154)
20 for m=0 to 1:for w=0 to 2:tp=-6*(w=1)-15*(w=2)
30 &,18,1:&chr$(147):&,18,m:poke 229,tp
40 for i=1 to 30:&mid$(c$,i-7*int(i/7)+1,1)+"row"+str$(i)+" mask"+str$(m)+" top"+str$(tp)+" "+left$("abcdefghijklmnopqrstuvwxyz",i-26*int(i/26)+1):if i<30 then:&r$
50 next:gosub 90:&,18,1-m:for i=1 to 3:&r$+"more"+str$(i)+chr$(153+i):next:gosub 90:poke 229,0:next:next
60 k$="end":poke 250,99
70 goto 70
90 poke 250,1:rem tools/splitscroll.py waits for 1, dumps, and sets 0
92 if peek(250)=1 then 92
94 return
