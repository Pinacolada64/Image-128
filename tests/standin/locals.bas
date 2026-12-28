1 rem local variables and parameters (asm/locals.asm, after steve davison's
2 rem modbasic). each test prints what went wrong; at the end, "all passed"
3 rem or the count. vartab has to be back at 18432 ($4800) after each.
4 rem tools/strcheck.py at the end checks the strings' links.
5 sys 7171:poke 2794,0:poke 2787,1:poke 53252,60:trap 9000
10 dim a$,a%,a,b$,b,c,c$,i,n,t$,w$,r,f,k,z$,i%,x,e1,g$,e,ng:ng=0
15 dim l,e2,r1:dim tt$(20):tt$(1)="kept"+"":&,27,1:trap 9000
20 print chr$(147);"locals"
100 t$="parameters":a$="globl"+"":n=99:c=3
110 gosub 1000(5,"x"+a$,c+4):if r$<>"5 xglobl 7" then w$=r$:gosub 8000
120 if n<>99 or a$<>"globl" then w$="globals":gosub 8000
130 gosub 8100
140 t$="def":i=7:b$="keep"+"":gosub 1100:if i<>7 or b$<>"keep" or r<>55 then w$=str$(i)+b$+str$(r):gosub 8000
150 gosub 8100
160 t$="recursion":gosub 1200(7):if r<>5040 then w$=str$(r):gosub 8000
170 gosub 8100
180 t$="strings":gosub 1300(6,""):if r$<>"123456" then w$=r$:gosub 8000
190 gosub 8100
200 t$="integers":a%=321:gosub 1400(-12.5,300):if r$<>"-13 300" or a%<>321 then w$=r$:gosub 8000
210 gosub 8100
220 t$="def values":a=2:a$="out"+"":gosub 1500:if r$<>"4 out! 9 0" or a<>2 or a$<>"out" then w$=r$:gosub 8000
230 gosub 8100
240 t$="def again":gosub 1600:if r<>14 then w$="vartab"+str$(r):gosub 8000
250 gosub 8100
260 t$="loops":r=0:i=7:gosub 1700:if r<>6 or i<>7 then w$=str$(r)+str$(i):gosub 8000
270 gosub 8100
280 t$="plain gosub":gosub 1800:if r<>18432 then w$=str$(r):gosub 8000
290 t$="callee sees them":gosub 1900:if r<>42 then w$=str$(r):gosub 8000
300 gosub 8100
310 t$="def fn":def fn z(x)=x*2+1:x=5:r=fn z(4):if r<>9 or x<>5 then w$=str$(r):gosub 8000
320 t$="then:":r=0:if c=3 then:gosub 1000(1,"q",2)
330 if r$<>"1 q 2" then w$=r$:gosub 8000
340 t$="&,27 &,28":gosub 2000:if r<>1 or tt$(1)<>"kept" then w$=str$(r)+tt$(1):gosub 8000
350 gosub 8100
360 t$="goto out":gosub 2100("left"+"")
370 &,28,1:gosub 8100:if tt$(1)<>"kept" then w$="tt$":gosub 8000
380 t$="the ml's globals":a%=5:an$="x"+"":gosub 2200:if a%=5 then w$="a%":gosub 8000
390 gosub 8100
392 t$="two-letter names":p2%=18:gosub 2400(p2%):if c$<>"6P" then w$=c$:gosub 8000
393 gosub 8100:gosub 2420(7):if r<>24 then w$=str$(r):gosub 8000
394 gosub 8100
400 t$="errors"
410 e1=14:gosub 1000(1,"two"):w$="too few":gosub 8000
420 gosub 8100:e1=14:gosub 1000(1,"two",3,4):w$="too many":gosub 8000
430 gosub 8100:e1=22:gosub 1000("one",2,3):w$="type":gosub 8000
440 gosub 8100:e1=14:gosub 1000:w$="none":gosub 8000
450 gosub 8100:e1=12:def a:w$="def outside":gosub 8000
460 gosub 8100:e1=16:gosub 1250(1,2,3,4,5,6):w$="full":gosub 8000
470 gosub 8100:e1=11:gosub 1000(1,"two",3:w$="no )":gosub 8000
480 gosub 8100:e1=17:gosub 998(1):w$="no line":gosub 8000
490 gosub 8100:e1=22:gosub 1550:w$="def type":gosub 8000
495 gosub 8100:e1=0
500 t$="collection":for k=1 to 60:gosub 2300(k,"str"+str$(k)):next:if f then w$=str$(f):gosub 8000
510 gosub 8100:if tt$(1)<>"kept" or a$<>"out" then w$=tt$(1)+a$:gosub 8000
520 x=fre(1)
600 if ng=0 then print "all passed":end
610 print ng;"failed":end
1000 fn n,a$,t:r$=mid$(str$(n),2)+" "+a$+str$(t):n=0:a$="changed":return
1100 def i,b$:if i<>0 or b$<>"" then r=-1:return
1110 r=0:for i=1 to 10:b$=b$+"x":r=r+i:next:if len(b$)<>10 then r=-2
1120 return
1200 fn n:if n<2 then r=1:return
1210 gosub 1200(n-1):r=r*n:return
1250 fn n,a,b,c,i,x:gosub 1250(n+1,2,3,4,5,6):return
1300 fn n,a$:def b$:b$=mid$(str$(n),2)+a$:if n=1 then r$=b$:return
1310 gosub 1300(n-1,b$):x=fre(1):if b$<>mid$(str$(n),2)+a$ then w$="caller's b$ "+b$:gosub 8000
1320 return
1400 fn a%,i%:r$=mid$(str$(a%),1)+str$(i%):return
1500 def a=a+2,a$=a$+"!",i%=9.4,b:r$=mid$(str$(a),2)+" "+a$+str$(i%)+str$(b):return
1550 def a$=5:return
1600 def a,b$:n=peek(47)+peek(48)*256:for i=1 to 5:b$="x"+str$(i):def a,b$:if b$<>"" then r=-1:return
1610 next:r=18432-7-n:return
1700 def i:for i=1 to 3:gosub 1750:next:return
1750 def i:for i=1 to 2:r=r+1:next:return
1800 r=peek(47)+peek(48)*256:return
1900 def c=42:gosub 1950:return
1950 r=c:return
2000 def a$,c=5:a$="lo"+"cal":r=0:&,27,2:zq$="new"+"":dim zr$(5):zr$(2)="x"+"y"
2010 &,28,2:x=fre(1):if a$="local" and c=5 and zq$="" then r=1
2020 return
2100 fn a$:def b$="b"+"":goto 370
2200 def b:&,15,0:&,52,5,3:return
2300 fn n,b$:def c$:c$=b$+"!":if c$<>"str"+str$(n)+"!" then f=f+1
2310 return
2400 fn pa:c$=mid$(str$(pa+11-12*int((pa+11)/12)+1),2)+mid$("AP",1-(pa>11),1):return
2420 fn abc:def de1,x2=3,yy$,k9%=14:r=abc+x2+k9%+de1:return
8000 print "failed: ";t$;": ";w$:ng=ng+1:return
8100 r1=peek(47)+peek(48)*256:if r1<>18432 then print "failed: ";t$;": vartab";r1:ng=ng+1
8110 return
8980 rem (the cpu's stack isn't, as image's does: so the error tests come last)
8990 rem as image's error trap: basic's stack emptied, so the locals go
9000 poke 125,255:poke 126,9:if e1=er then resume 9100
9010 print "error ";err$(er);" in";el;"(";t$;")":ng=ng+1:if e1=0 then end
9020 resume 9100
9100 l=l+1:on l goto 420,430,440,450,460,470,480,490,495
