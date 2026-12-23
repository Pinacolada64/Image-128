1 rem &,15,8,s,w,a$ (widest3.asm, 12/21/2026): how many characters of a
2 rem string fit in w columns as &,69 draws them (peek(6), sareg); then
3 rem &,15,8's tt$() form still works. failed checks are listed at the
4 rem end, then "done". \ is the pound (petcat). 800 is im's line 9:
5 rem a name with colors gets 21 letters in the area line (row 21)
10 sys 7171:poke 2794,0:poke 2787,1:poke 53252,60:poke 56328,0
15 print chr$(147);:f=0:f$="":dim tt$(5)
20 c$="hello":s=0:w=21:x$="plain":xn=5:gosub 900
21 w=3:x$="plain w3":xn=3:gosub 900
22 c$=chr$(5)+"hello"+chr$(146):w=21:x$="colors":xn=7:gosub 900
23 w=3:x$="colors w3":xn=4:gosub 900
24 c$="abcdefghijklmnopqrstuvwxy":w=21:x$="25 chars":xn=21:gosub 900
25 c$=chr$(5)+"ab"+chr$(28)+"cd":w=3:x$="color inside":xn=5:gosub 900
26 c$="hi \$b!":w=21:x$="pound":xn=7:gosub 900
27 w=3:x$="pound w3":xn=3:gosub 900
28 c$="abcdefgh":s=3:w=4:x$="from 3":xn=4:gosub 900
29 s=1:x$="from 1":xn=4:gosub 900
30 c$="a"+chr$(139)+"b"+chr$(133)+"c":s=0:w=3:x$="encoded":xn=4:gosub 900
31 c$="abc":w=0:x$="w 0":xn=0:gosub 900
32 c$="":w=21:x$="empty":xn=0:gosub 900
35 z=0:&,15,8,0,21,c$:z=1:if z<>1 then f=f+1:f$=f$+" statement-after"
40 n=5:&,15,8,0,21,n:v=peek(6):print "number:";v:if v<>0 then f=f+1:f$=f$+" number"
45 tt$(1)="abc":tt$(2)=chr$(5)+"hello":&,15,8,0,2:v=peek(6):print "tt$ widest:";v
46 if v<>5 then f=f+1:f$=f$+" tt$-widest"+str$(v)
47 cm$=chr$(5)+"abcdefghij"+chr$(28)+"klmnopqrstuvwxyz":nt=0:gosub 800
48 r$="":for i=4 to 26:c=peek(1864+i) and 127:r$=r$+chr$(c-64*(c<32)):next:print "line 9: [";r$;"]"
49 if r$<>" abcdefghijklmnopqrstu " then f=f+1:f$=f$+" line-9"
50 print:if f then print "failed:";f$
55 print "done";f
60 goto 60
800 if nt then return:else:&,69,4,21,"                      ",140:&,15,8,0,21,cm$:cv=peek(6):&,69,4,21," "+left$(cm$,cv),140:return
900 &,15,8,s,w,c$:v=peek(6)
910 print x$;":";v;"fit, ";mid$(c$,s-(s=0),v)
920 if v<>xn then f=f+1:f$=f$+" "+x$+str$(v)
930 return
