1 rem setup's directory reading (sub.su.copy) over and over, with string
2 rem space nearly full, so that every few lines basic collects garbage.
3 rem each pass: the names in tt$() against the first pass's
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
100 sys 7171:poke 2794,0:poke 2787,1:poke 53248,1:print chr$(147)"copydir"
110 dim tt$(254),pd$(254),h(254):b=0:q$=chr$(34):nl$=chr$(0):for j=1 to 12
120 gosub 500:if j=1 then n1=nf:for k=1 to nf:gosub 400:h(k)=h:next:gosub 300:goto 150
130 if nf<>n1 then b=b+1:print "count"j;nf;n1
140 for k=1 to nf:gosub 400:if h<>h(k) then b=b+1:if b<6 then print "name"j;k;tt$(k)
145 next
150 print j;nf;fre(1);b:next:print "bad";b:if b=0 then print "all passed":end
160 print "failed":end
300 k=0:a$="":for i=1 to 8:a$=a$+"................":next
310 if fre(1)>320 and k<254 then k=k+1:pd$(k)=left$(str$(k)+a$,10-30*(fre(1)>600)-80*(fre(1)>2400)):goto 310
320 return
400 h=len(tt$(k)):for i=1 to len(tt$(k)):h=h+i*asc(mid$(tt$(k),i,1)):next:return
500 nf=0:close 2:open 2,8,0,"$0":get#2,a$,a$:&,8,2,1:s=st
510 if s then 590
520 &,8,2,1:s=st:if mid$(a$,7,1)="b" then 590
530 if mid$(a$,7,1)=q$ then gosub 550
540 goto 510
550 an$=mid$(a$,8):&,15,6,34:n$=a$
560 do:&,15,6,32:loop while a$="" and an$<>""
570 if a$="" or left$(a$,1)="*" or nf>253 then return
580 nf=nf+1:tt$(nf)=left$(a$,1)+n$:return
590 close 2:return
