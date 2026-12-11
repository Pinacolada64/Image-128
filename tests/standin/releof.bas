1 goto 40
3 gosub 10:for d=1 to 50:next:gosub 10:input#15,e%,e$,t%,s%:return
10 record#2,x,1:return
40 dima$,a%,ac%,am,ag$,ak$,am$,an$,ao%
41 dimb$,b%,bd,bd$,bn$,bu
42 dimc$,c%,c1$,c2$,c3$,ca,cc,cc$,cd%,ch$,cm$,cn,co$,co%,cr,ct,ct%
43 dimd$,d%,d1$,d1%,d2$,d2%,d3%,d3$,d4$,d5$,d6$,da%,db%,dc,dc%,dd$,df%,dr,dr$,dv%
44 dime$,e%,e1,em,ef$,ep$,ec,ec%
45 dimf$,f%,f1,f2,f3,f4,ff$,fl,fl$,f1$,f2$,f3$,f4$,f5$,f6$,f7$,f8$
46 dimg$,g%
47 dimh$,h%,hx$
48 dimi$,i%,id,im$,im,in$,is
49 dimj$,j%
50 dimk$,k%,kk,kp%
51 diml$,l%,l1,l1$,l2,l2$,l3,l3$,lc,ld$,le,lf,lk%,ll$,ll%,lm$,lp,lt$,lt%,lw,lz$
52 dimm$,m%,mc,mf,ml$,mp$,mt$,mw,mp%,mn%
53 dimn$,n%,na$,nc,nf,nl,nl$,nm,nm$
54 dimo$,o%
55 dimp$,p%,p1%,p2%,p3%,pf,ph$,pl,pm,po$,pp$,pr,pr$,ps,pu$,pw$,p1$,p2$
56 dimq$,q%,qb,qe,qt$
57 dimr$,r%,rc,rn$,rp,rq
58 dims$,s%,sa%,sh,sg,sw
59 dimt$,t%,t1,tc%,tf,tk$,tr%,tt,tt$,tz$
60 dimu$,u%,uc,uh,ul,ur,uf$,uu$
61 dimv$,v%
62 dimw$,w%
63 dimx$,x%
64 dimy$,y%
65 dimz$,z%,zz
70 sys 7171:poke 2794,0:poke 2787,1:poke 53252,60:print chr$(147);"releof1"
72 open 15,8,15:print#15,"s0:t.rel":open 2,8,2,"t.rel,l,"+chr$(20)
74 for x=1 to 5:gosub 3:print#2,"rec"+str$(x):next
76 a1$="":for x=1 to 14:gosub 3:a1$=a1$+str$(e%):next:print "g1";a1$
78 x=13:gosub 3:print e$
80 x=3:gosub 3:&,2,2:print a$;e%
82 close 2:close 15:print "done":end
