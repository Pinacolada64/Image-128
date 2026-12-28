1 rem &,2,2 (dskin) and &,2,2,n (bytin): what a$ and st are after each
2 rem read, for AMPERSAND_CALLS.adoc's &,2 example (&,2,2,25 part of a
3 rem line, then the rest) and its end-of-file note. t.test (dskinn.t.test
4 rem .seq) is data, a 30-character line, hello, world and abc with no
5 rem Return after it; t.short is xy and a Return. Each read shows its
6 rem label, len(a$), st and a$ (a Return as <13>), * where it isn't what
7 rem asm/dskio.asm says. one line each, in 80 columns.
8 rem want ? (any a$) and st -1 (any st): read past the end, just shown.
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
70 print chr$(147);"dskinn":f=0
80 open 15,8,15
100 open 2,8,2,"t.test,s,r"
102 &,2,2:s=st:l$="1 &,2,2":e$="data":e=0:gosub 500
104 &,2,2,25:s=st:l$="2 &,2,2,25":e$="----+----+----+----+----+":e=0:gosub 500
106 &,2,2:s=st:l$="3 &,2,2":e$="----+":e=0:gosub 500
108 &,2,2,8:s=st:l$="4 &,2,2,8":e$="hello<13>wo":e=0:gosub 500
110 &,2,2:s=st:l$="5 &,2,2":e$="rld":e=0:gosub 500
112 &,2,2:s=st:l$="6 &,2,2 eof":e$="^":e=64:gosub 500
114 close 2
200 open 2,8,2,"t.test,s,r"
202 &,2,2:s=st:l$="7 &,2,2":e$="data":e=0:gosub 500
204 &,2,2,31:s=st:l$="8 &,2,2,31":e$="----+----+----+----+----+----+<13>":e=0:gosub 500
206 &,2,2:s=st:l$="9 &,2,2":e$="hello":e=0:gosub 500
208 close 2
300 open 2,8,2,"t.short,s,r"
302 &,2,2,5:s=st:l$="10 &,2,2,5 short":e$="?":e=-1:gosub 500
304 close 2
310 open 2,8,2,"t.short,s,r"
312 &,2,2:s=st:l$="11 &,2,2 short":e$="xy":e=64:gosub 500
314 close 2
400 print "done";f;"differ"
410 close 15:end
500 b$="":if a$="" then 504
501 for j=1 to len(a$):c=asc(mid$(a$,j,1))
502 if c<32 or c>127 then b$=b$+"<"+mid$(str$(c),2)+">":else b$=b$+chr$(c)
503 next
504 m$=""
506 if (e$<>"?" and b$<>e$) or (e>=0 and s<>e) then m$=" *":f=f+1
510 print l$;tab(18);"len";len(a$);tab(26);"st";s;tab(34);b$;m$
516 return
