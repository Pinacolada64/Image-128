1 rem what outmod sends an atascii caller (t.atascii), and an ascii one once
2 rem t.ascii is back: tools/atascii_test.py listens. 2817: 1 ready (it pokes
3 rem 2816 1), 2 done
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
100 sys 7171:poke 2794,0:poke 2787,1:poke 53252,60
110 a$="0:ml.rs232":&,7,8,2:&,16,1
120 open 131,2,134,chr$(6)
130 poke 2816,0:poke 2817,1
140 if peek(2816)=0 then 140
150 &,52,16,1:&,52,17,1:&,52,18,0:&,52,19,0
160 a$="0:t.atascii":&,7,8,10:gosub 400
170 a$="0:t.ascii":&,7,8,10:gosub 400
180 poke 2817,2
190 goto 190
400 for i=1 to 255:poke 254,60:&,51:poke 254,i:&,51:poke 254,62:&,51:next
410 rem reverse: on, a, space, a graphic, up, return, a; on, a, off, a
420 for i=1 to 11:read c:poke 254,c:&,51:next:restore:return
430 data 18,65,32,192,145,13,65,18,65,146,65
