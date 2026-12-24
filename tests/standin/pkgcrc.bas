1 rem ++ copier's &,16,2 (copy a counted file), &,16,4 (the crc of one) and
2 rem &,16,5 (the crc of a whole file), on packages tools/mkpkg.py made
3 rem (docs/packages.md), as i.pk will read them. tools/pkgcrc.py makes the
4 rem packages' disk (device 9) and runs this. a line a test; * where it isn't what's wanted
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
62 rem the copier shows its blocks on rows 2-8 and counts on row 15, whose
64 rem text is the caller's to write: the results go in a window between them
66 print chr$(147);"pkgcrc";:for i=1 to 15:print:next
68 print " Good: 00000  Bad: 00000  Bytes: 000000";:window 0,9,rwindow(2)-1,14,1
70 f=0:n=0:a$="0:++ copier":&,7,8,2
72 rem a length of 0, then "ok": nothing copied, and "ok" still to be read
74 open 3,9,3,"0:zero,s,r":open 2,8,2,"0:t.zero,s,w":&,16,2:close 2
75 get#3,x$,y$:close 3:n$="zero, copied":m$="":if x$+y$<>"ok" then m$=" *":f=f+1
76 print n$;m$:n=n+1:open 3,9,3,"0:zero,s,r":a%=9:b%=9:&,16,4:gosub 500
77 get#3,x$,y$:close 3:n$="zero":c$="0000":w=0:if x$+y$<>"ok" then w=9
78 gosub 600:if f then print "done: the copier fails on a length of 0;";f;"differ":end
80 dim nn$(20),tt$(20),cc$(20):rem each file's crc, skipping through it: &,16,4
82 p$="test.pkg":gosub 300:k=0:do:gosub 400:if l$="^" or k=20 then exit
84 a%=9:b%=0:&,16,4:gosub 500:w=0:gosub 600
86 k=k+1:nn$(k)=n$:tt$(k)=t$:cc$(k)=c$:loop:close 3
90 rem again: each file copied to device 8 with &,16,2
92 gosub 300:do:gosub 400:if l$="^" then exit
94 open 2,8,2,"0:"+n$+","+t$+",w":&,16,2:close 2:loop:close 3
96 rem then the copies' crcs: &,16,5
98 for i=1 to k:open 3,8,3,"0:"+nn$(i)+","+tt$(i)+",r":a%=9:b%=0:&,16,5
100 gosub 500:close 3:n$=nn$(i)+" copy":c$=cc$(i):w=0:gosub 600:next
102 rem and by its number: the last copy on #2, with #3 open at another
104 open 3,8,3,"0:"+nn$(1)+","+tt$(1)+",r":open 2,8,2,"0:"+nn$(k)+","+tt$(k)+",r"
106 a%=9:b%=0:&,16,5,2:gosub 500:close 2:close 3:n$="by number":c$=cc$(k):w=0:gosub 600
110 rem a package cut off in its last file: a% 1 there
112 p$="cut.pkg":gosub 300:do:gosub 400:a%=9:b%=0:&,16,4:k%=a%:loop until k%
114 close 3:n$="cut off":w=1:gosub 610
140 rem a file that isn't there: a% 1
142 open 3,9,3,"0:nofile,s,r":a%=9:b%=0:&,16,5:gosub 500:close 3:n$="no file":w=1:gosub 610
190 if f then print "failed:";f$
192 print "done";n;"tests";f;"differ":end
300 open 3,9,3,"0:"+p$+",s,r"
302 do:&,2,3:l$=a$+"":loop until l$="^":return
400 &,2,3:l$=a$+"":if l$="^" then return
402 t$=mid$(l$,3,1):c$=mid$(l$,16,4):n$=mid$(l$,21):return
500 k%=a%:c=b%:if c<0 then c=c+65536
502 return
600 m$="":h$=hex$(c):if h$<>c$ then m$=" *"
602 if k%<>w then m$=" *"
604 if m$<>"" then f=f+1:f$=f$+" "+n$+":"+str$(k%)+" "+h$+" "+c$+";"
606 print n$;tab(13);"a%";k%;" crc ";h$;" ";c$;m$:n=n+1:return
610 m$="":if k%<>w then m$=" *":f=f+1:f$=f$+" "+n$+":"+str$(k%)+";"
612 print n$;tab(13);"a%";k%;m$:n=n+1:return
