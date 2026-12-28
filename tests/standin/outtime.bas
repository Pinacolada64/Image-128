1 rem how long & output takes (12/15/2026), in jiffies (ti), each way over
2 rem the same 800 characters, at 1 mhz and again at 2 (fast), 80 or 40
3 rem columns. a: basic's print. b: & of 40. c: & of 40, no scrolling.
4 rem d: & of 2. e: & of 40, word wrap. f: & of 40, mci off. g: & of 40,
5 rem mask on. h: 200 & of nothing. i: columns.lbl's list, 40 items. j, k:
6 rem 100 scrolls, mask off and on (each with its &: compare h). then
7 rem "done"; after a key, & of 40 for ever, to profile (tools/outtime.py)
8 sys 7171:poke 2794,0:poke 2787,1:co=80:if peek(215)<128 then co=40
9 poke 53252,co:ll%=co:dim tt$(40),t(1,11):q$=chr$(92):r$=chr$(13)
10 a$="the quick brown fox jumps over lazy dogs":b$="th":p9$=chr$(5)+q$+"#4"+q$+"# "+q$+"%a) "
12 for i=1 to 40:tt$(i)=chr$(154)+"option"+str$(i):next
20 for f=0 to 1:if f then fast:else slow
22 &,18,0
24 print chr$(147):t=ti:for i=1 to 20:print a$:next:t(f,1)=ti-t
26 &chr$(147):t=ti:for i=1 to 20:&a$+r$:next:t(f,2)=ti-t
28 &chr$(147):t=ti:for i=1 to 20:&a$:&chr$(19):next:t(f,3)=ti-t
30 &chr$(147):t=ti:for i=1 to 400:&b$:next:t(f,4)=ti-t
32 &chr$(147):t=ti:for i=1 to 20:lp=1:&a$+r$:next:t(f,5)=ti-t:lp=0
34 &chr$(147):poke 6350,1:t=ti:for i=1 to 20:&a$+r$:next:t(f,6)=ti-t:poke 6350,0
36 &,18,1:&chr$(147):t=ti:for i=1 to 20:&a$+r$:next:t(f,7)=ti-t:&,18,0
38 t=ti:for i=1 to 200:&"":next:t(f,8)=ti-t
40 &chr$(147):n=40:x=1:s=1:t=ti:gosub 800:t(f,9)=ti-t
41 for m=0 to 1:&,18,m:&chr$(147):for i=1 to 24:&r$:next:t=ti:for i=1 to 100:&r$:next:t(f,10+m)=ti-t:next:&,18,0
42 next:slow:&chr$(147)
50 for i=1 to 11:&mid$("abcdefghijk",i,1)+str$(t(0,i))+str$(t(1,i))+r$:next
60 &"done"+r$
65 get k$:if k$="" then 65
70 for i=1 to 20:&a$+r$:next:goto 70
800 &,15,8,s,n:w9=peek(6):d9=len(str$(n))+1:c9=int((ll%+1)/(d9+w9+2)):if c9>4 then c9=4
802 c8=int(ll%/c9):r9=int((n+c9-1)/c9):t9$=""
804 for i=1 to c9-1:a=i*c8:t9$=t9$+q$+"_"+right$("0"+mid$(str$(a),2),2):next
806 for i=1 to r9:for c7=0 to int((n-i)/r9):j=i+c7*r9
808 if c7 then:&mid$(t9$,c7*4-3,4)
810 a%=j:&p9$
812 &mid$(tt$(j),s)
814 next:&r$:next:return
