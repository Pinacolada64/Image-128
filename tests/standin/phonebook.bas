1 rem i.t's phone book lightbar (modules/i.t.lbl 3350-3364, 3684-3695, copied
2 rem as they are): 20 entries; the script moves the bar and presses keys.
3 rem dial, edit, d, l, s and quit are stubs that print what they got
4 rem (tools/phonebook.py). im's variables first, as menu2.bas
10 dima$,a%,ac%,am,ag$,ak$,am$,an$,ao%
11 dimb$,b%,bd,bd$,bn$,bu
12 dimc$,c%,c1$,c2$,c3$,ca,cc,cc$,cd%,ch$,cm$,cn,co$,co%,cr,ct,ct%
13 dimd$,d%,d1$,d1%,d2$,d2%,d3%,d3$,d4$,d5$,d6$,da%,db%,dc,dc%,dd$,df%,dr,dr$,dv%
14 dime$,e%,e1,em,ef$,ep$,ec,ec%
15 dimf$,f%,f1,f2,f3,f4,ff$,fl,fl$,f1$,f2$,f3$,f4$,f5$,f6$,f7$,f8$
16 dimg$,g%
17 dimh$,h%,hx$
18 dimi$,i%,id,im$,im,in$,is
19 dimj$,j%
20 dimk$,k%,kk,kp%
21 diml$,l%,l1,l1$,l2,l2$,l3,l3$,lc,ld$,le,lf,lk%,ll$,ll%,lm$,lp,lt$,lt%,lw,lz$
22 dimm$,m%,mc,mf,ml$,mp$,mt$,mw,mp%,mn%
23 dimn$,n%,na$,nc,nf,nl,nl$,nm,nm$
24 dimo$,o%
25 dimp$,p%,p1%,p2%,p3%,pf,ph$,pl,pm,po$,pp$,pr,pr$,ps,pu$,pw$,p1$,p2$
26 dimq$,q%,qb,qe,qt$
27 dimr$,r%,rc,rn$,rp,rq
28 dims$,s%,sa%,sh,sg,sw
29 dimt$,t%,t1,tc%,tf,tk$,tr%,tt,tt$,tz$
30 dimu$,u%,uc,uh,ul,ur,uf$,uu$
31 dimv$,v%
32 dimw$,w%
33 dimx$,x%
34 dimy$,y%
35 dimz$,z%,zz
40 dim s%(24,100)
60 sys 7171:poke 2794,0:poke 2787,1:poke 53252,40
101 &,60,0,16,s%(1,1),"lunatic fringe":&,60,0,14,s%(17,1),"555-0111":s%(24,1)=17
102 &,60,0,16,s%(1,2),"coffee shop":&,60,0,14,s%(17,2),"555-0222":s%(24,2)=34
103 &,60,0,16,s%(1,3),"dark tower":&,60,0,14,s%(17,3),"555-0333":s%(24,3)=51
104 &,60,0,16,s%(1,4),"image support":&,60,0,14,s%(17,4),"555-0444":s%(24,4)=64
105 &,60,0,16,s%(1,5),"jack followay hq":&,60,0,14,s%(17,5),"555-0555":s%(24,5)=81
106 &,60,0,16,s%(1,6),"pinacolada":&,60,0,14,s%(17,6),"555-0666":s%(24,6)=98
107 &,60,0,16,s%(1,7),"rabbit hole":&,60,0,14,s%(17,7),"555-0777":s%(24,7)=115
108 &,60,0,16,s%(1,8),"silicon swamp":&,60,0,14,s%(17,8),"555-0888":s%(24,8)=0
109 &,60,0,16,s%(1,9),"fred's place":&,60,0,14,s%(17,9),"555-0999":s%(24,9)=17
110 &,60,0,16,s%(1,10),"the commodore":&,60,0,14,s%(17,10),"555-1110":s%(24,10)=34
111 &,60,0,16,s%(1,11),"station 11":&,60,0,14,s%(17,11),"555-1221":s%(24,11)=51
112 &,60,0,16,s%(1,12),"twelve bars":&,60,0,14,s%(17,12),"555-1332":s%(24,12)=64
113 &,60,0,16,s%(1,13),"":&,60,0,14,s%(17,13),"":s%(24,13)=81
114 &,60,0,16,s%(1,14),"lucky 13":&,60,0,14,s%(17,14),"555-1554":s%(24,14)=98
115 &,60,0,16,s%(1,15),"fourteen":&,60,0,14,s%(17,15),"555-1665":s%(24,15)=115
116 &,60,0,16,s%(1,16),"riverside":&,60,0,14,s%(17,16),"555-1776":s%(24,16)=0
117 &,60,0,16,s%(1,17),"sea breeze":&,60,0,14,s%(17,17),"555-1887":s%(24,17)=17
118 &,60,0,16,s%(1,18),"":&,60,0,14,s%(17,18),"":s%(24,18)=34
119 &,60,0,16,s%(1,19),"nineteen":&,60,0,14,s%(17,19),"555-2109":s%(24,19)=51
120 &,60,0,16,s%(1,20),"twenty last":&,60,0,14,s%(17,20),"555-2220":s%(24,20)=64
200 goto 3350
3120 print chr$(147);"quit";pk:end
3336 print chr$(147);"edit";pk:end
3350 &"{clr}":&,18,0:a=.:b$="":c$="":pb$="                                        ":pw=40:if peek(215)>127 then pw=80:pb$=pb$+pb$
3351 if pk<1 or pk>20 then pk=1
3352 &,69,.,1,left$(" Phone Book       L Load  S Save  Q Quit"+pb$,pw),$8e
3353 &,69,.,15,left$(" RETURN Dial  D Dial Address  E Edit"+pb$,pw),$8e:for pn=1 to 10:gosub 3684:next
3354 pc=pk:gosub 3690
3355 &,61,.,12:&chr$(92)+"g1":a$=an$
3356 on-(a$=chr$(13))-2*(a$="D")-3*(a$="L")-4*(a$="S")-5*(a$="E")-6*(a$="Q" or a$=chr$(95)) goto 3364,3386,3390,3392,3336,3120
3357 if a$="{down}" then pk=pk+1+20*(pk=20)
3358 if a$="{up}" then pk=pk-1-20*(pk=1)
3359 if a$="{left}" or a$="{rght}" then pk=pk+10+20*(pk>10)
3360 if a$="{clr}" then pk=1
3361 if pk=pc then 3355
3362 pn=pc+10*(pc>10):gosub 3684:pn=pk+10*(pk>10):gosub 3684:goto 3354
3364 a=pk
3366 print chr$(147);"dial";pk:end
3386 print chr$(147);"telnet";pk:end
3390 print chr$(147);"load";pk:end
3392 print chr$(147);"save";pk:end
3684 &,60,1,16,s%(1,pn),b$:&,69,.,pn+1,left$(" "+b$+pb$,18),3-126*(pk=pn)
3685 &,60,1,16,s%(1,pn+10),b$:&,69,22,pn+1,left$(" "+b$+pb$,18),3-126*(pk=pn+10)
3686 &,69,18,pn+1,mid$("     <-  -> ",1-4*(pk=pn)-8*(pk=pn+10),4),7:return
3690 &,60,1,14,s%(17,pk),c$:&,69,.,13,left$(" Number: "+c$+pb$,pw),3
3691 n%=s%(24,pk):a=n% and 15:b=int(n%/16):if a>3 then a=.
3692 if b>7 then b=.
3693 b$=mid$("Not Set PETASCIIASCII   ANSI    ",a*8+1,8)
3694 c$=mid$("Not Set300    1200   2400   4800   9600   19200  38400  ",b*7+1,7)
3695 &,69,.,14,left$(" Graphics: "+b$+"  BPS: "+c$+pb$,pw),3:return
