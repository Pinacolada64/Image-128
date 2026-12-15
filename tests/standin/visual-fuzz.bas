1 rem ++ visual under random keys, for tools/visual_fuzz.py (not -autostart
2 rem alone: it waits for the script). the script pokes $0b00 the mode (0
3 rem plain, 1 string space nearly full: frequent garbage collections), $0b01
4 rem the line limit (6338), then $0b02 1. the editor runs with &,16,0; after
5 rem each exit (ctrl-x 1, dot command 4, ctrl-h 5) the text is checked and &,16,2
6 rem goes back. results: $0b03 exits, $0b04 problems, $0b05 x, $0b06 mline,
7 rem $0b07 the first problem (1 long line, 2 mline, 3 x), $0b08-9 its line
8 rem and length, $0b10 its bytes; $0b0b 1 waiting, 2 set up. &,18,0: a print
9 rem turns the screen mask on, and 23 lines scroll out of its 16-row window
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
100 sys 7171:poke 2794,0:poke 2787,1:poke 53248,1:poke 53252,60:dim tt$(254)
110 for i=2816 to 2827:poke i,0:next:poke 2827,1:print "fuzz: waiting"
120 do until peek(2818)=1:loop
130 md=peek(2816):lm=peek(2817):if lm<2 then lm=99
140 if md=1 then gosub 500
150 print "fuzz: mode";md;"lines";lm;"free";fre(1):poke 2827,2
160 a$="0:++ visual":&,7,8,2:poke 6338,lm:&,18,0:&,16,0:n=0:b=0
170 x=peek(7):n=n+1:m=peek(6332):fp=0
200 for i=1 to 254:if len(tt$(i))>117 then b=b+1:if fp=0 then fp=1:gosub 600
210 next:if m<1 or m>lm+1 then b=b+1:if fp=0 then fp=2
220 if x<>1 and x<>4 and x<>5 then b=b+1:if fp=0 then fp=3
230 poke 2819,n and 255:poke 2820,b:poke 2821,x:poke 2822,m:if fp then poke 2823,fp
240 &,16,2:goto 170
500 rem mode 1: fill string space to about 4000 bytes free
510 s$="":for i=1 to 200:s$=s$+chr$(65+i-26*int(i/26)):next
520 k=int((fre(1)-4000)/203):if k<1 then return
530 dim z$(k):for i=1 to k:z$(i)=left$(s$,200):next:return
600 rem the first long line: its number, length and bytes for the script
610 poke 2824,i:a$=tt$(i):poke 2825,len(a$)
620 for j=1 to len(a$):if j<=240 then poke 2831+j,asc(mid$(a$,j,1)+chr$(0))
630 next:return
