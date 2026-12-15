1 rem &,42 (ecschk) on long ecs records: what it gives in a$ (the
2 rem password), b$ (the file or line field), b% (credits) and a%. writes
3 rem its own table (t.ecs, loaded with &,42,4). before 12/14/2026 a
4 rem 7-character password came back with the credits byte after it
5 rem (ecslong8 copied 8 bytes). one line each, in 80 columns; * where it
6 rem isn't what's wanted. tools/ecspw.py runs it. 12/14/2026 too: a line
7 rem number with low byte 0 (512) came back as b$=""; pwfile is a module.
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
60 sys 7171:poke 2794,0:poke 2787,1:poke 53252,60
70 print chr$(147);"ecspw":f=0:z$="":for i=1 to 14:z$=z$+chr$(0):next
80 open 2,8,2,"@0:t.ecs,p,w":print#2,chr$(0);chr$(195);
81 fl=240
82 c$="PWSEVEN":p$="SECRETS":c=5:l=511:gosub 400
84 c$="PWZERO":p$="SECRETS":c=0:l=511:gosub 400
86 c$="PWSHORT":p$="ABC":c=5:l=511:gosub 400
88 c$="NOPW":p$="":c=9:l=511:gosub 400
90 c$="LN512":p$="":c=0:l=512:gosub 400
91 c$="PWFILE":p$="":c=0:fl=224:b$="MENUEDIT":gosub 402
92 print#2,z$;z$;z$;:close 2
94 a$="t.ecs":dv%=8:&,42,4
99 wk=4
100 an$="PWSEVEN":w$="SECRETS":w=5:x$=chr$(255)+chr$(1):gosub 200
102 an$="PWZERO":w$="SECRETS":w=0:gosub 200
104 an$="PWSHORT":w$="ABC":w=5:gosub 200
106 an$="NOPW":w$="":w=9:gosub 200
108 an$="LN512":w$="":w=0:x$=chr$(0)+chr$(2):gosub 200
109 an$="PWFILE":w$="":w=0:x$="MENUEDIT":wk=3:gosub 200
110 print "done";f;"differ":end
200 l$=an$:ac%=1:a%=0:&,42:k=a%:p$=a$:q$=b$:c=b%
202 m$="":if k<>wk or p$<>w$ or q$<>x$ or c<>w then m$=" *":f=f+1
204 a$=p$:gosub 500:p$=b$:a$=q$:gosub 500
206 print l$;tab(9);"a%";k;tab(15);"a$ ";p$;tab(37);"b$ ";b$;tab(55);"b%";c;m$:return
400 b$=chr$(l and 255)+chr$(l/256)
402 print#2,chr$(fl);chr$(255);chr$(255);left$(c$+z$,7);left$(b$+z$,14);left$(p$+z$,7);chr$(c);:return
500 b$="":if a$="" then 504
501 for j=1 to len(a$):y=asc(mid$(a$,j,1))
502 if y<32 or y>127 and y<193 or y>218 then b$=b$+"<"+mid$(str$(y),2)+">":else b$=b$+chr$(y)
503 next
504 return
