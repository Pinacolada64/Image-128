1 rem drvskip: i/MM.ud-view's drive code (4700-4740) on each drive at 8-11
2 rem that answers: writes t.skip if it isn't there (100000 bytes, byte i = 7*i+int(i/251),
3 rem mod 256), skips to offsets in it with the drive code and reads 3 bytes
4 rem at each; then skips past the end (st 66). results at the end.
5 rem make t.skip on a .d64 or .d71 beforehand (tools/drvskip.py):
6 rem writing it from BASIC stalled a 1541 in x128 (12/08/2026)
10 b1=16:b2=b1*b1:b3=b2*b2:dim z$(11):poke 56331,0:poke 56330,0:poke 56329,0:poke 56328,0
12 k$(1)="a58348a58248a90048a90048a90048a902858320ebd0b02cbabd01011d02011d0301f020a682b5":k$(1)=k$(1)+"f2101a20aad3babd0101d00bbd0201d003de0301de0201de0101b850d468686868858268858360"
14 k$(2)="a55248a55048a90048a90048a90048a9028552202790b02dbabd01011d02011d0301f021a650bd34":k$(2)=k$(2)+"02101a200393babd0101d00bbd0201d003de0301de0201de0101b850d368686868855068855260"
16 print chr$(147);"drvskip":fl=100000
20 for d=8 to 11:z$(d)="":open 15,d,15:close 15:if st and 128 then 28
22 open 15,d,15:gosub 100:if v=0 then z$(d)="no drive code":close 15:goto 28
24 open 2,d,2,"0:t.skip,s,r":input#15,e:close 2:if e then print d;"writing":gosub 200
26 print d;"skipping":gosub 300:close 15
28 next:print chr$(147);:for d=8 to 11:if z$(d)<>"" then print d;z$(d)
30 next:print "done":end
100 v=0:a=53483:gosub 900:if w$="a583c9" then a=54186:gosub 900:if w$="a68220" then v=1
110 if v=0 then a=36903:gosub 900:if w$="a552c9" then a=37635:gosub 900:if w$="a65020" then v=2
120 return
200 print#15,"s0:t.skip":open 2,d,2,"0:t.skip,s,w":x=0:y=0:for i=0 to fl-1:print#2,chr$(x);:x=x+7:y=y+1
210 if y=251 then y=0:x=x+1
220 if x>255 then x=x-256
230 next:close 2:return
300 open 3,d,3,"#":get#3,a$:pg=3+asc(a$+chr$(0)):c$=k$(v):for i=1 to len(c$) step 64:w$=""
310 for j=i to i+62 step 2:if j<len(c$) then w$=w$+chr$(dec(mid$(c$,j,2)))
320 next:print#15,"m-w"chr$((i-1)/2)chr$(pg)chr$(len(w$))w$:next
330 open 2,d,2,"0:t.skip,s,r":p=0:r=0:z$(d)="v"+str$(v)
340 for o=1 to 6:read q:n=q-p:gosub 800:t=tt:if n>0 then gosub 700
350 gosub 800:t=tt-t:w$="":for j=1 to 3:get#2,a$:w$=w$+right$(hex$(asc(a$+chr$(0))),2):next:s=st
360 if q>=fl then e$="eof"+str$(s):w$=e$:if s<>66 then r=r+1
370 if q<fl then e$="":for j=q to q+2:x=j*7+int(j/251):x=x-int(x/b2)*b2:e$=e$+right$(hex$(x),2):next:if e$<>w$ then r=r+1:w$=w$+"<>"+e$
380 if n>2000 and t>0 then z$(d)=z$(d)+" "+mid$(str$(int(n*10/t)),2)+"b/s"
390 print q;w$;t:p=q+3:next:restore
400 close 2:close 3:z$(d)=z$(d)+" "+mid$(str$(r),2)+" bad":return
700 vf=n:if vf>4096 then vf=4096
710 print#15,"m-w"chr$(7)chr$(pg)chr$(7)chr$(0)chr$(72)chr$(169)chr$(vf/b2)chr$(72)chr$(169)chr$(vf-int(vf/b2)*b2)
720 print#15,"m-e"chr$(0)chr$(pg):input#15,e:n=n-vf:if n>0 then 700
730 n=q-p:return
800 x=peek(56331):m=peek(56330):x=peek(56329):y=peek(56328):tt=((int(m/b1)*10+(m and 15))*60+int(x/b1)*10+(x and 15))*10+y:return
900 print#15,"m-r"chr$(a-int(a/b2)*b2)chr$(a/b2)chr$(3):w$=""
910 for j=1 to 3:get#15,a$:w$=w$+right$(hex$(asc(a$+chr$(0))),2):next:return
1000 data 0,1000,50000,91392,99997,105000
