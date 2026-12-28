' comments begin with '
' build with C64List 4.06: 4.04 ignores {tokenizer}, so BASIC 7.0
' keywords (color, do, graphic...) would come out as plain letters:
'   c64list.exe "im 128.bas" -prg -ovr
' no {:labels} in this file: one would make C64List renumber every line
' from 0, and modules need 3000, 4000 and 60000 where they are
{include:"asm\equates.asm"}
' BASIC 7.0 tokens, from C64List 4.06:
{include:Basic70.bas}
{alpha:alt}
{crunch:on}
' for quote mode character replacements:
{include:quoters.lbl}

{loadaddr:$1c01}

' 0 on peek(829) goto 3000,4000:goto 300
0 on peek({sym:linflg}) goto 3000,4000:goto 300
1 gosub 10:&,22,1:gosub 10:input#15,e%,e$,t%,s%:return
2 dv%(.)=d1%:dr%(.)=d2%:dv%=dv%(dr):dr$=mid$(str$(dr%(dr)),2)+":":d3%=dr%(dr):return
3 close 15:gosub 2:open 15,dv%,15:return
4 close 2:gosub 3:open 2,dv%,2,dr$+a$
5 input#15,e%,e$,t%,s%:a$="{f6}Status:{pound}#2{pound}%e:{pound}$e:{pound}%t:{pound}%s{f6}":return
' 6 an$=uu$:on-(an$<>"")gosub 310:on-(an$<>"")goto 314:pl=1:&,1:goto 310
' 10/21/2026: lines 6, 71, 73, 74 as the C64's again (on -(...) gosub ...:
' more): the statements after the gosub run either way. As IF/THEN/ELSE they
' became the ELSE, so a module that had just loaded was never run (71: no
' goto 3000; 73 then loaded "i/i.lo"), and 74 skipped is=is+1 after a load
6 an$=uu$:on -(an$<>"") gosub 310:on -(an$<>"") goto 314:pl=1:&,1:goto 310
7 &"{pound}g1":a$=an$:return
' i take it peek(17138) <c64 screen mask mode> is checked within &,69
' therefore eliminating it here:
' 11/25/2026: not begin/bend: in BASIC 7.0 a false "if ... then begin" whose
' bend is on the same line doesn't go on after the bend, but at the next line
' (tried: "24 if a then begin:print"block":bend:return" with a=0 ran line 28).
' 12/18/2026: the 22-column field cleared, then the name. Padded to 22 instead, a
' name with color codes in it (the User List's, U/D's) left the end of the one
' before: left$ counts the codes, but &,69 doesn't draw them
' 12/21/2026 (the user's): one line, if/else ("else:&": BASIC runs what follows else itself, where the &
' wedge doesn't see it: ?syntax error); &,15,8,0,21,cm$ gives how many of
' cm$'s characters fit in 21 columns as &,69 draws them (peek(sareg)), so a name
' with colors in it isn't cut short. cv keeps it: every & call puts .a in sareg as
' it starts, so &,69's own peek(sareg) would read that instead. Line 8 is free
9 if nt then return:else:&,69,4,21,"{space:22}",$8c:&,15,8,0,21,cm$:cv=peek({sym:sareg}):&,69,4,21," "+left$(cm$,cv),$8c:return
' rem print#15,"p{02}"chr$(xand255)chr$(x/256)"{01}":return
' record# lfn, record_num [, byte_num]
10 record#2,x,1:return
11 a=val(mid$(fl$,a,1)):return
' no idea what 'flag' does
' poke 53253,.:poke 2024,.:poke 2031,.:poke 53260,.
12 poke {sym:flag},.:poke {sym:mjump},.:poke {sym:mci},.:poke {sym:mupcase},.:&"{pound}u0{pound}q"+chr$(df%+48):return

13 &"{clear}"
14 a$=a$+",s,r":gosub 4:if e%=. then:&,3,2
15 close 2:return
16 gosub 1:input#2,st(x):st(x)=st(x)+i
17 gosub 1:print#2,st(x):return
18 gosub 19:a$=a$+",s,w":goto 4
19 gosub 3:print#15,"s"dr$a$:return
' "scratch(dr$+a$) on u dr%(dr)" doesn't seem to work in basic 7.0
' 11/16/2026: the VIC-II border color on an event (an error, a new user,
' feedback...): a = the color (0-15, as poke 53280 takes it), and only while
' the lightbar's right Dbg is on (check 57, "Border Color on Event"; the
' user's 3.1 addition, so an error's red border needn't be undone by hand at
' $d020). Uses a%. BASIC 7's color 4 takes 1-16.
' 11/25/2026: the border's color a (color 4,a+1), when check 57 is on. Not
' "if a% then begin:...:bend:return": with a% 0, BASIC 7.0 went on at the
' next line, 28, and loaded an overlay named whatever a$ held: i/lo.new's
' first line (a=5:gosub 24) stopped every new user's login with ?load error
' in 29, "++ 0" (a$ was gosub 61's blocks free). A plain if (the user's):
' false, it skips the rest of line 24, and 25 returns
24 &,52,57,3:if a% then color 4,a+1
25 return
' 11/26/2026 (the user's): not cm$=a$:gosub 9 here as well as on 29: the
' Area window showed the overlay's name ("punter") and then, from 29,
' "++ punter"
' 12/18/2026: the caller's translation tables from file a$ on the Module disk
' (t.ascii, t.atascii: tools/transtables.py), over the ones in memory; e% the
' drive's status, as 29
27 dr=5:gosub 3:a$=dr$+a$:&,7,dv%,10:goto 5
28 dr=5:gosub 3:if "++ "+a$=ml$ then e%=.:return
29 ml$="++ "+a$:cm$=ml$:gosub 9:a$=dr$+ml$:&,7,dv%,2:goto 5
30 dr=3:a$="e.stats":goto 4
31 dr=3:a$="e.access":goto 4
32 dr=2:a$="m."+left$(tt$,14)+",s,"+a$:goto 4
33 dr=3:a$="e.data":goto 4
34 e%=a%:&,52,46,3:am=a%:a%=e%:dr=3:a$="e.log"+left$(lt$,am)+",s,"+a$:goto 4
35 dr=6:a$="u.config":goto 4
36 dr=3:a$="e."+b$+",s,"+a$:goto 4
37 a$="a":gosub 36:if e% then a$="w":gosub 36
38 print#2,na$r$id;r$d1$r$ac%r$ph$r$rn$r$co$:return
39 &,14,2,kk-1:print#2,"^":close 2:goto 62
40 a$="new user":goto 42
41 a$="config"
42 a$="s."+a$:dr=1:goto 13
43 dr=3:a$="e.say":gosub 4:on sgn(e%) goto 46:x=1:gosub 1:input#2,x
44 a=rnd(-ti):x=int(rnd(1)*x)+2:gosub 1
45 input#2,b$,c$,d$,f$:&,15,7,0,b$:&,15,7,0,c$:&,15,7,0,d$:&,15,7,0,f$:lp=1:&"{f6}{white}"+b$+"{f6}{cyan}"+c$+"{f6}{yellow}"+d$+"{f6}{orange}"+f$+"{f6}{pound}q0"
46 close 2:return
' 10/27/2026: read LFN 6 into tt$(kk) on, kk then the next free line (as 39
' writes them); stops at the end of the file, at tt$(253), or with under 100
' bytes free for strings. For i.WF and sub.editor: their loop, back here in im,
' doesn't search all of im for its line each pass as a module's GOTO does
47 do:&,2,6:tt$(kk)=a$:kk=kk+1:gosub 48:loop while z%>100 and kk<254 and st=.:return
' z%: bytes free between the arrays and the strings
48 z%=(peek({sym:fretop}+1)-peek({sym:strend}+1))*256+peek({sym:fretop})-peek({sym:strend}):return
50 if i% then return
' 12/28/2026 (#117): the day's log under the Lt. Kernal lock 2 (i.lo 3400):
' AutoMaint copies and deletes logs. The error handler (4000) gives it back
51 c$=a$:a$="a":&,13,1,2:gosub 34:if e%=. then print#2,c$
52 close 2:&,13,2,2:a$=c$:an$=c$:a=a%:&,52,13,3:b=a%:a%=a:if b=. then return
53 open 16,4,15:close 16:if st then return
54 print#4,a$:return
60 a$="{black},u,w":gosub 4:close2:print#15,"s"dr$"{black}":a=-sgn(e%):return
61 if dr<7 then if bf(dr)>-1 then gosub 2:a=bf(dr):bf=a:return
62 gosub 3:if dv%<>lk% then 64:else a$=dr$:if dr$="10:" then a$="a"
63 a=2:print#15,"lg"left$(a$,1):input#15,e%,a$,a$,a$,a$,a$:goto 65
64 a=1:close 2:open 2,dv%,0,"$"+dr$+"{black}":get#2,a$,a$:&,8,2,1:&,8,2,1:close 2
65 a=val(a$)*a:bf=a:for a=1 to 6:if dv%(a)=dv% and dr%(a)=val(dr$) then bf(a)=bf
66 next:a=bf:return
70 dr=5
' 10/21/2026: the C64's on -(...) form (see line 6)
71 on -(pr$<>"i."+a$) gosub 76:goto 3000
72 dr=5
' 10/21/2026: the C64's on -(...) form (see line 6)
73 on -(p1$<>"i/"+a$) gosub 77:goto 4000
' 10/21/2026: the C64's on -(...) form (see line 6)
74 on -(a$<>"modem") goto 100:dr=5:on -(p2$<>"sub."+a$) gosub 78:is=is+1:im$(is)=p2$
' 10/20/2026: {$36}0000 is 60000, where im loads the sub.* modules. im has no
' line 60000 of its own, so C64List 4.06 wrote "gosub 60000" as "gosub [60000]"
' (?SYNTAX ERROR when a module returned); the {$36} hides it from C64List
75 gosub {$36}0000:is=is-1:if is<1 then return:else a$=mid$(im$(is),5):goto 78
76 a$="i."+a$:pr$=a$+"":p1$="":p2$="":new 3000:goto 79
77 a$="i/"+a$:p1$=a$+"":p2$="":new 4000:goto 79
78 a$="sub."+a$:p2$=a$+"":new 60000
79 cm$=a$:gosub 9:gosub 2:load dr$+a$,dv%:return
80 a$=z$:z$=mid$(p1$,3):gosub 72:a$=z$:dr=5:if lc<>1 then 77:else return
82 for i=1 to 4:&,11,i:next
83 &,11,.:return
' Prime Time (pt%) from the hour: from p2% until p3%; an end earlier than the
' start runs past midnight (11/17/2026: 10P-2A, or 12P-12A, never came on)
84 a=int(mn%/60):pt%=-((a>=p2% and a<p3%) or ((a>=p2% or a<p3%) and p3%<p2%))*sgn(p1%):return
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
' 12/04/2026: [Yes] (96), as 3.0's im; it was 93, which asked "Are You Sure"
' too, on the next line
85 &"{f6}Would You Like To Leave Feedback{question} ":gosub 96:if a=. then return:else dr=3:gosub 61
86 x=2:if bf<35 then 390:else im=1:goto 444
' 12/07/2026: a 40-column block centered on a wider screen: 89 sets the MCI
' left margin ({pound}m<: spaces after each Return, to the screen and the
' modem) to (ll%-40)/2, 0 at 40 columns or less; 88 sets it back to 0
' ({pound}q0 does too, with the rest of the MCI settings). The block's own
' tabs ({pound}{back arrow}nn) count from the margin (center_lo.asm's mtab)
88 poke {sym:mleft},.:return
89 poke {sym:mleft},-int((ll%-40)/2)*(ll%>40):return
' 12/07/2026: q$ as a header bar: reversed from column 2 to ll%-3 (two
' short of each edge, as ak$ is ll%-2 wide), the text centered for ll%
' (&,15,7; centered in ll%-4 from column 2 is the same column). MCI tabs
' ({pound}{back arrow}nn, absolute columns) place it: print it after a
' color, e.g. &"{cyan}"+q$. It was q$ as a margin (spaces centering 40
' columns on a wider screen), printed as {pound}$q by about 25 modules; a
' tab after it did nothing once the margin had passed it, so 80-column
' headers were off. Text centered without a bar: &,15,7,0,q$ alone
90 &,15,7,0,q$:q$="{pound}{back arrow}02{rvrs on}"+q$+"{pound}{back arrow}"+right$(str$(98+ll%),2)+"{rvrs off}"
91 return
92 &"{f6}{lt. blue}>{cyan}>{white}Canceled!{f6}":return

' Yes/No: 93 "Are You Sure" then [No] (94), 95 "Are You Sure" then [Yes]
' (96); 94 and 96 alone print just the default. a = 1 for Yes. 11/07/2026:
' the unused alternative (an {ifdef:yesno_change} set of 94-97 with "a=0:
' gosub 94" for default Yes) removed
93 gosub 98
94 &"{cyan}[{white}No{cyan}]":gosub 7:&"{pound}h4":a=-(a$="Y"):goto 97
95 gosub 98
' 236 calls 96, so need to print entire '[Yes]' string
96 &"{cyan}[{white}Yes{cyan}]":gosub 7:&"{pound}h5":a=(a$="N")+1
97 &"{pound}q"+chr$(df%+48)+mid$("YesNo",4-a*3,3)+"{f6}":return
' appends " [Y/N]" if expert mode off (0):
98 a$="{f6}Are You Sure [Y/N]":&left$(a$,len(a$)-6*em)+"{question}: ":return

100 p2$="sub."+a$:gosub 110:is=is+1:im$(is)=im$
' FIXME: "new 60000": replace with delete 60000- ?
' 10/20/2026: {$36}0000: see line 75
102 gosub {$36}0000:new 60000:is=is-1:if is then a$=im$(is):p2$="sub."+a$:gosub 110
104 return
110 dr=5:gosub 2:im$=a$:cm$="sub."+a$:gosub 9:a$=dr$+"sub."+a$:load a$,dv%
112 return
' 200 on tr%+1 goto 240:&,52,17,lf:&,52,20,em:poke 951,ll%:poke 971,mp%:poke 970,.
200 on tr%+1 goto 240:&,52,17,lf:&,52,20,em:poke {sym:modclmn},ll%:poke {sym:usrlinm},mp%:poke {sym:usrlin},0
202 &,52,30,3:on a% gosub 330
204 s=.:sh=.:gosub 12
206 poke {sym:usrlin},0:&,52,30,3:an$=d1$:&,15:b$=right$(an$,7)
208 mm=2:gosub 3000:gosub 9:&"{f6} {blue}- {white}{pound}$bM{pound}q0":if tr%<100 then a%=tr%:&" {blue}- {white}{pound}%a {cyan}Min Left{pound}q0"
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
209 if zz then a%=usr(0):&"{f6} {blue}- {cyan}Stack Free{colon} {white}{pound}%a{pound}q0"
210 &"{f6:2}":poke {sym:llen},38:gosub 6
212 cm$=left$(p$,11)+":"+left$(an$,4):gosub 9:cm$=p$
214 on tr%+1 goto 240:if an$="" then gosub 250:goto 200
216 gosub 220:if f4 then gosub 304:on -(f4=1.1)-2*(f4=1.2)-3*(f4=1.3)-4*(f4=1.4) goto 270,268,234,239
218 on rs goto 200:mm=1:goto 3000
220 on -(ac%<>ao%) gosub 320:an$=an$+"":rs=1:a$=left$(an$,1):z$=left$(an$,2)
222 &,52,20,3:em=a%:&,52,5,3:zz=a%
224 x=1:rq=.:rs=1
226 f4=.:a%=zz:b%=2^ac%:&,42:if a% then ef$=b$:ep$=a$:ec=a%:ec%=b%:goto 260
228 on -(a$="O" or (lc=1 and a$="Q"))-2*(a$="{question}") goto 230,250:rs=.:return
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
230 f4=.:if right$(an$,1)<>"!"then:&"{f6:2}Logoff{question}{colon} ":gosub 93:if a=. then return
232 f4=1.3:return
234 f1=1-(right$(an$,1)="!"):cd%=.:if mid$(z$,2,1)="%" then 302
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
236 &"{f6}Update Message/File Scan Date{question}{colon} ":gosub 96:if a then ld$=lt$
238 goto 302
' 12/27/2026: SH outside Instant Mode (sub.misc 60106, f4=1.4): a logoff that
' doesn't hang up, then the logon again (i.lo 3206, f1=6)
239 cd%=.:f1=6:goto 236
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
' 12/08/2026: an idle caller hears so (the user's): the ML's idle check
' (chrio.asm getchr8) ends the call by setting the time left to 0, as the
' time limit does, and sets idleout
240 a$="Time Limit":if peek({sym:idleout}) then a$="Idle Time":poke {sym:idleout},0
241 &"{f6}Sorry{comma} "+a$+" Exceeded.{f6}":mm=3:gosub 3000:f1=1:goto 302
242 f1=.:&"{f6} Aborted!{f6}":goto 200
250 im=1:goto 436
260 if ec%>. and cr-ec%<. then:&"{red}Not Enough Credits!{f6}":return
262 cr=cr-ec%:if ep$="" or id=1 then 264
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
263 &"{f6}{white}Password{blue}{colon}{white}":&,6:if an$<>ep$ then:&"{f6}{red}Incorrect Password.{f6}":return
264 f4=.:on ec goto 265,266,267,268:return
265 z$=ef$:f4=1.1:&,28,1:return
266 f4=1.2:&,28,1:return
267 z$=ef$:goto 80
268 a%=asc(ef$+nl$)+256*asc(mid$(ef$,2,1)+nl$):&,42,1
270 mm=.:a$=z$:goto 70
280 a%=zz:b%=2^ac%:&,42:if a% then ef$=b$:ep$=a$:ec=a%:ec%=b%:goto 264
282 return
' no reference to 288 in im
' 288 return
289 &"{pound}i0":if an$="" then return
290 &,15,2:return
' leave these two lines untouched: continue after
300 &,28,1:&,52,$30,3:on a% gosub 309:mm=.:a$="main":goto 70
302 &,28,1:&,52,$30,3:on a% gosub 309:mm=.:a$="lo":goto 70
304 &,28,1:gosub 306:&,27:return
306 dimbb$(31),dt$(61),ed$(61),nn$(61)
308 dima%(61),c%(61),d%(61),e%(31),f%(61),ac%(31),so%(31):return
309 cm$="1.3 Emulator":gosub 9:dr=5:gosub 3:load dr$+"im.emul13",dv%:goto 304
310 pu$=an$:ifan$="{uparrow}{question}"then315
311 if left$(an$,1)="{uparrow}" then an$=hs$(10-val(mid$(an$,2,1))):goto 314
312 &,15,6,140:uu$=an$:an$=a$
313 for ct=1 to 9:hs$(ct)=hs$(ct+1):next:hs$(10)=an$:return
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
' 12/18/2026: holding the space bar stops stacked commands, as the 1.2 manual
' says ("their only recourse is to hold down the spacebar to stop them"), and
' a loop at a prompt. kp% is the key read while the line above printed (the
' ML's outstr): a space drops the rest (uu$). 316: what's typed while the key
' is down is thrown away, until half a second passes without any, so it
' isn't in the next prompt's input
314 &p$+"{colon} {pound}v7{f6}":if kp%<>32 then return:else 316
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
315 for ct=1 to 10:a%=10-ct:a$=hs$(ct):&"{uparrow}{pound}%a{colon} {pound}$a{f6}":next:an$="":uu$="":return
316 uu$="":&"{f6}Commands Stopped.{f6}"
317 do:poke {sym:ndx},0:poke {sym:ridbs},peek({sym:ridbe}):&,22,5:loop while tr%>0 and (peek({sym:ndx})>0 or peek({sym:ridbs})<>peek({sym:ridbe}))
318 &"{f6}":goto 6
320 gosub 31:x=ac%+1:gosub 1:&,2,2:ag$=a$:&,2,2:close 2
321 if len(fl$)<len(a$) then fl$=fl$+mid$(a$,len(fl$)+1)
322 if len(fl$)>len(a$) then fl$=a$
323 if ac%<>ao% then fl$=a$:ao%=ac%
' get flags:
' flag  6: lines allowed in editor: le*10
' flag 16: max idle time: c64: 830, c128: 2816
' flag 20: downloads allowed: da%
'	a=6:gosub 11:le=(a+1)*10:a=16:gosub 11:poke 830,a:a=20:gosub 11:da%=a
324 a=6:gosub 11:le=(a+1)*10:a=16:gosub 11:poke {sym:idlemax},a:a=20:gosub 11:da%=a
325 return
330 dr=3:a$="e.macros":gosub 4
332 if e%=. then:&,2,2:a=val(a$):&"{f6:2}":x=int(rnd(1)*a)+2:gosub 1:&,3,2
334 close 2:return
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
349 &"{f6}Device{comma} Drive{colon} {pound}i1":an$="  "+an$:return
350 a=int(val(mid$(an$,3,2))):if a>. then if a<7 then dr=a:goto 353
351 if a<7 or a>29 then a=8
352 &,15,6,133:d2%=val(an$):d1%=a:dr=.:dv%(.)=d1%:dr%(.)=d2%
353 gosub 3:close 15:a=-(st<>.):return
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
370 a=1-a:&"{f6}{green}{pound}$b Mode{lt. green}{colon} {white}O"+mid$("ffn",a*2+1,2)+"{f6}":return
' 11/09/2026: 371 toggles uf$'s flag b (b$ its name, for 370's On/Off),
' through 377 and 378
371 gosub 377:gosub 370:goto 378
372 a=em:b$="Expert":gosub 370:em=a:&,52,20,em:return
373 im=3:goto 430
374 b=3:b$="Graphic Menu":gosub 371:&,52,44,a:return
375 &,53,a:im=2+a:goto 443
376 a=pm:b$="Prompt":gosub 370:pm=a:return
' 11/09/2026: uf$'s flags, one digit each: 1 line feeds, 2 More prompt (0-2),
' 3 graphic menus, 4 the editor (1: ++ visual), 5 not used; 6 on is the time
' zone, not flags. b the flag's position: 377 reads it into a, 378 sets it
' to a (0-9). sub.misc 60040 pads uf$ to 5 at logon
377 a=val(mid$(uf$,b,1)):return
378 uf$=left$(uf$,b-1)+chr$(a+48)+mid$(uf$,b+1):return
' 12/18/2026 (the user's): ek$, what the key is called on computer type co%
' (3500): ENTER on an IBM or a Tandy, both for Other Type; for prompts,
' &"Press "+ek$+" to...". The console (zz) is a Commodore
380 ek$="RETURN":if zz then return
381 if co%=5 or co%=8 then ek$="ENTER":else if co%=9 then ek$="RETURN/ENTER"
382 return
390 dr=3:a$="e.text":gosub 4:gosub 1:&,2,2:close 2:&"{f6}{pound}$a{f6}":return
400 rem**subroutine modules**
427 a$="turbo":goto 74
428 a$="comm1":goto 74
429 a$="comm2":goto 74
430 a$="param1":goto 74
431 a$="param2":goto 74
' 11/20/2026: sub.columns, a list in 1-4 columns for ll% (im=1)
432 a$="columns":goto 74
436 a$="menus":goto 74
437 a$="sysdos":goto 74
438 a$="stats":goto 74
439 a$="bar":goto 74
440 a$="editor":goto 74
441 a$="handles":goto 74
442 a$="protos":goto 74
443 a$="display":goto 74
444 a$="feedback":goto 74
445 a$="misc":goto 74
' 446 on-(lc=.andp2$="sub.modem")goto 60000:a$="modem":goto 74
' 10/20/2026: {$36}0000: see line 75
446 if lc=. and p2$="sub.modem" then {$36}0000:else a$="modem":goto 74
447 a$="info":goto 74
448 a$="local":goto 74
449 a$="misc2":goto 74
450 a$="stack":goto 74
500 rem**jump table**
' rem 12 bytes vs. 24: a=-(an$="I")-2*(an$="P"):
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
501 &"{f6}Edit (I)nfo or (P)arameters{question} {pound}g1{pound}v7{f6}":a=instr("IP",an$)
502 if a then im=1:on a goto 447,430:else return
503 im=2:goto 447
504 im=1:goto 443
505 im=1:goto 441
506 im=1:goto 430
507 im=1:goto 445
508 im=2:goto 445
509 im=1:goto 427
510 im=1:goto 428
511 im=2:goto 428
512 im=2:goto 430
513 im=4:goto 443
514 im=4:goto 430
515 im=5:goto 430
516 im=4:goto 447
520 im=1:goto 431
521 im=2:goto 431
525 im=1:goto 439
528 im=1:goto 438
533 im=13:goto 445
534 im=4:goto 445
535 im=5:goto 445
540 im=1:goto 437
541 im=2:goto 437
542 im=1:goto 440
543 im=2:goto 440
544 im=1:goto 429
545 im=8:goto 445
546 im=10:goto 445
547 im=14:goto 445
548 im=15:goto 445
549 im=1:goto 448
550 im=2:goto 448
551 im=3:goto 448
552 im=4:goto 448
553 im=5:goto 448
554 im=6:goto 448
555 im=7:goto 448
556 im=8:goto 448
557 im=9:goto 448
558 im=1:goto 436
559 im=2:goto 429
560 im=3:goto 429
561 im=4:goto 429
562 im=5:goto 429
563 im=6:goto 429
564 im=7:goto 429
565 im=2:goto 449
566 im=3:goto 449
567 im=1:goto 449
' TODO: drop 999
999 return
' FIXME: close all open files
' poke 22,25:for i=2 to peek(152):close peek(603):next:poke 2031,.
' TODO: dclose u(<var>)?
' close files but the first two opened: 152 open files (same on the 128);
' 868 = the 128's file table+2 (c64: 603); the wedge's error trap resets
' the temp string stack itself (c64: poke 22,25; 22 is linnum here)
2000 for i=2 to peek(152):close peek(868):next:poke {sym:mci},.
' e1 (error line) was el: EL is BASIC 7.0's own error-line variable,
' and dim el or el=y is a ?syntax error
' error number and line from the wedge's trap (c64: 780-782)
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
2002 x=peek({sym:sareg}):y=peek({sym:sxreg})+peek({sym:syreg})*256:&"{f6}[Error#{pound}!x{comma} Line#{pound}!y]{f6}":e1=y
' 10/21/2026: a file that won't load (?load error 29: a module, line 79, or an
' ML overlay, 29) twice within a minute stops here, saying which. The error
' handler (4000) carries on from the idle screen (4046: goto 302), which loads
' what it needs again, so a missing one failed on every pass and the boot
' looped for ever (until ?out of memory, or the screen filled with garbage).
' lz$ is the last file that failed, an$ the time (d1$) it did
2003 if x<>29 then lz$="":else if cm$=lz$ and ti-lw<3600 then an$=d1$:&,15:goto 2009:else lz$=cm$:lw=ti
' 2004 &,11:&,28,1:poke 53248,.
2004 &,11:&,28,1:poke {sym:local},.
' reload this program: "im 128" on the 128 disk
2006 dr$=mid$(str$(dr%(5)),2)+":":dv%=dv%(5):load dr$+"im 128",dv%,2
2008 gosub 304:goto 4000
' (by then & output may not reach the screen: as 4048, put the KERNAL's
' own output back with RESTOR and PRINT)
2009 sys 65418:print:print"{lt. red}"an$:print"Can't load {white}"cm$"{lt. red}: is it on the disk?":print"Halted.":end

' *** init ***

' color 0,1 => poke 53280,0 [vic border]
' color 4,1 -> poke 53281,0 [vic background]
' 3000 poke 828,peek(186):clr:print"{clear}{switchdisable}{white}{lowercase}":poke 53280,.:poke 53281,.
' boot device: peek, not the address of fa
' 40/80 key: $d505 (54533) bit 7 clear = key down = 80-column (VDC)
' sysop screen; up = 40-column (VIC). graphic 5/0 moves the editor to
' that screen, whichever it was on before im loaded
' color 6: 80-column background
' {$0b}: 128 mode's "disable shift+C=" ({switchdisable} is the C64's 8)
3000 poke {sym:bootdev},peek({sym:fa}):clr:if peek(54533) and 128 then graphic 0:else graphic 5
3001 print"{clear}{$0b}{white}{lowercase}":color 0,1:color 4,1:color 6,1
' the 128 KERNAL keeps the RS232 buffers at $0c00/$0d00 and doesn't
' move the top of BASIC on open, so the C64's pokes are gone: on the 128,
' 248 is the editor's scroll-disable flag and 52/56 are BASIC's
' end-of-arrays and string pointers (high bytes)
' 3002 open 131,2,134,chr$(6):poke 248,203:poke 250,204:poke 56,160:poke 52,160
3002 open 131,2,134,chr$(6)
3004 dima$,a%,ac%,am,ag$,ak$,am$,an$,ao%
3006 dimb$,b%,bd,bd$,bn$,bu
3008 dimc$,c%,c1$,c2$,c3$,ca,cc,cc$,cd%,ch$,cm$,cn,co$,co%,cr,ct,ct%
3010 dimd$,d%,d1$,d1%,d2$,d2%,d3%,d3$,d4$,d5$,d6$,da%,db%,dc,dc%,dd$,df%,dr,dr$,dv%
' 3012 dimdf%
3014 dime$,e%,e1,em,ef$,ep$,es$,ec,ec%,ek$
3016 dimf$,f%,f1,f2,f3,f4,ff$,fl,fl$,f1$,f2$,f3$,f4$,f5$,f6$,f7$,f8$
3018 dimg$,g%
3020 dimh$,h%,hx$
3022 dimi$,i%,id,im$,im,in$,is
' drop jn$ (haven't seen it used except in pre-TurboREL subs for join string)
3024 dimj$,j% ',jn$
3026 dimk$,k%,kk,kp%
' 10/21/2026: lz$ and lw (2003), DIMmed here with the rest: a variable first made
' after the boot is lost when Image puts the array pointers back
3028 diml$,l%,l1,l1$,l2,l2$,l3,l3$,lc,ld$,le,lf,lk%,ll$,ll%,lm$,lp,lt$,lt%,lw,lz$
3030 dimm$,m%,mc,mf,ml$,mp$,mt$,mw,mp%,mn%
3032 dimn$,n%,na$,nc,nf,nl,nl$,nm,nm$
3034 dimo$,o%
' TODO: change ph$ to em$ in varbl.asm?
3036 dimp$,p%,p1%,p2%,p3%,pf,ph$,pl,pm,po$,pp$,pr,pr$,ps,pu$,pw$,p1$,p2$
3038 dimq$,q%,qb,qe,qt$
3040 dimr$,r%,rc,rn$,rp,rq
3042 dims$,s%,sa%,sh,sg,sw
3044 dimt$,t%,t1,tc%,tf,tk$,tr%,tt,tt$,tz$
3046 dimu$,u%,uc,uh,ul,ur,uf$,uu$
3048 dimv$,v%
' 10/30/2026: ww%, xx%, yy%, zz%: i.SB's (3470-3471: a post's response count
' and its file's record numbers). Not DIMmed, they went at the next &,28:
' xx% read 0 at i/MM.sb-post 4018, and responses were never shown
3050 dimw$,w%,ww%
3052 dimx$,x%,xx%
3054 dimy$,y%,yy%
3056 dimz$,z%,zz,zz%
3058 ac%=16:x=rnd(-ti):hx$="0123456789ABCDEF"+""
3060 c3$="{f6}Returning To The Editor"+"{f6:2}"
' sw: sysop screen width, 40 or 80
3062 sw=rwindow(2):ak$=left$(" {192:78}",sw-1)+"{f6}"
' 11/10/2026: es$ is Escape (chr$(27)), DIMmed in 3014, for Esc sequences
' such as i/su.config's Esc P
3064 r$=chr$(13):es$=chr$(27):nl$=chr$(.):qt$=chr$(34)
' 650 [c64], 2594/$0a22 [c128]: key repeat
' FIXME: 836 is in datebuf, may be no longer needed (y2k fix?)
' 3066 open 4,4,7:poke 836,1:poke 650,128
' 10/20/2026: 836 (c64 cassbuff+8, in datebuf) is the 128's datebuf+5;
' 836 itself is in the 128's KERNAL RAM
3066 open 4,4,7:poke {sym:datebuf}+5,1:poke {sym:keyrept},128
3068 poke 56328,.:poke 56579,peek(56579)or 38:poke 56577,peek(56577) or 36
3070 dim tt$(254),dv%(36),dr%(36),co$(9),hs$(10),bf(6),st(40),im$(5),pf$(10)
3073 restore 3500:for i=1 to 9:read a$:co$(i)=a$+"":next
' dv%=peek(828):z%=dv%:dr$="0"+":":bd$=dr$:sr=2:pr=-1:f3=1:sys 49155:&,53
' sys protostart+3: intro's "jmp setup" (c64: sys 49155, $c003)
3074 dv%=peek({sym:bootdev}):z%=dv%:dr$="0"+":":bd$=dr$:sr=2:pr=-1:f3=1:sys {sym:protostart}+3:&,53
' NOTE: __BuildDate and __BuildTime are themselves quoted strings, hence the weirdness here:
' 10/27/2026: &,69 is column, then row, and row 0 draws nothing (dispstr6 skips
' it): row 1, under intro's "Image BBS 128 v..." on row 0 (the frame is 2-5)
' 11/09/2026: column 0, not 1 (with a longer date or time it wrapped in 40
' columns, and column 0 kept a stray character)
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
3075 &,69,0,1,"im 128 revision{colon} "+{usedef:__BuildDate}+" "+{usedef:__BuildTime},3
' a$="NTSC":if peek(678) then a$="PAL"
3076 a$="NTSC":if peek({sym:ntscpal})=255 then a$="PAL"
' 11/13/2026: booted from a Lt. Kernal, the boot disk is the LU logged in
' then (setup's lockinit, in the sys 3074 made: ltkon, ltklu), not "0:",
' which is LU 0 there. The boot device is the Lt. Kernal if it answers m-r
' with its status line (as sub.sysdos finds it: it has no m-r)
3077 if peek({sym:ltkon}) then open 15,dv%,15,"m-r"+chr$(187)+chr$(229)+chr$(16):get#15,a$,a$,a$:close 15:if a$="," then d1%=dv%:d2%=peek({sym:ltklu}):dr$=mid$(str$(d2%),2)+":":bd$=dr$
3078 gosub 3400:z3$=a$+" System Detected.":gosub 3404
' 3080 &,18,.:poke 53248,1:am$="1"+"0001018600":dv%=z%
3080 &,18,.:poke {sym:local},1:am$="1"+"0001018600":dv%=z%
3084 z3$="Reading Drive Configuration...":gosub 3404:close 15:open 15,dv%,15
3086 fl=.:close 2:open 2,dv%,2,bd$+"bd.data,s,r":gosub 5
' TODO: remove 3510. sets up modem type, should be moved to "i/setup 128"
' 3087 ife%thenclose2:gosub 3200:gosub 3510:z2$="":&"{home} ":&,28,1:goto 3084
3087 if e% then close 2:gosub 3200:z2$="":&"{home} ":&,28,1:goto 3084
3088 input#2,dv%(3),dr%(3),po$:close 2:if po$="" then po$="Main: "

3092 remifdv%=lk%thenprint#15,"l800"
3093 gosub 33:for i=1 to 6:x=i+51:gosub 1:&,2,2:dv%(i)=val(a$)
3094 &,2,2:dr%(i)=val(a$):next:close 2
' read rs232 interface type:
' 11/25/2026: the RS-232 driver (a: 0 user port, 1 SwiftLink). e.data's
' record 32 is every station's; on a Lt. Kernal, this port's own modem setup
' in e.i.modem (record port+1, as sub.modem 60110 reads it; the port is
' ltkprt, lockinit's) decides: its flag 11 (mt$'s character 11) if it has a
' modem, else the user port. Setting up port 1's SwiftLink in IM had made
' port 0, with no SwiftLink, load that driver too, and its boot wait on a
' modem that wasn't there (KNOWN_ISSUES.md)
3095 gosub 33:x=32:gosub 1:&,2,2:a=val(a$):close 2:if peek({sym:ltkon}) then a=.:dr=3:a$="e.i.modem":gosub 4:x=peek({sym:ltkprt})+1:gosub 1:&,2,2:close 2:if val(a$) then a=val(mid$(a$,11,1))
3096 dr=5:gosub 4:a$=dr$+"ml.rs232":&,7,dv%,2:&,16,a
3097 z3$="Reading System Info...":gosub 3404
3098 gosub 35:if e% then close 2:gosub 3240:goto 3097
3100 x=1:gosub 1:&,2,2:bs$=a$:close 2
3102 im=.:gosub 441:uh=a%
' 11/10/2026: "User" only for 1: (a%<>.) made it "User" for any count but 0
3103 z2$=left$(z2$,22)+"  ("+mid$(str$(a%),2)+left$(" Users",6+(a%=1))+")":gosub 3404
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
3104 dr=3:gosub 3:z3$="Loading System Defaults...":gosub 3414:gosub 3404:d$=" Definitions{colon} "
3106 &"{f6}{lt. blue}Extended Command Set{pound}$d":a$=dr$+"e.ecs.main":&,42,4:gosub 3192
3108 &"Print Mode{pound}$d":a$=dr$+"e.printmodes":&,7,dv%,7:gosub 3192
3110 &"Lightbar Checkmarks":a$=dr$+"e.lightbar":&,7,dv%,8:gosub 3192
3111 z3$="Setting Alarm Tables...":gosub 3404
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
3112 &"{f6:4}{lt. blue}Alarm Table{colon} ":a$=dr$+"e.alarms":&,7,dv%,9:gosub 3192
3114 :
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
3116 &"{lt. blue}Network Alarm Table{colon} ":dr=2:gosub 3:a$=dr$+"nm.times":&,7,dv%,12:gosub 3192
3118 dr=3:a$="e.fkeys,s,r":gosub 4:if e% then close 2:goto 3128
3120 z3$="Enabling Function Keys...":gosub 3404
3122 for i=1 to 8:&,2,2:if right$(a$,1)="{back arrow}" then a$=left$(a$,len(a$)-1)+r$
3124 tt$(i)=a$:next:close 2:f1$=tt$(1):f2$=tt$(2):f3$=tt$(3):f4$=tt$(4)
3126 f5$=tt$(5):f6$=tt$(6):f7$=tt$(7):f8$=tt$(8)
3128 z3$="Reading System Configuration...":gosub 3404:gosub 33:if e% then close2:gosub 3240:goto 3128
3130 x=1:gosub 1:&,2,2:ca=val(a$):x=12:gosub 1:&,2,2:ur=val(a$)-1
3132 x=17:gosub 1:&,2,2:d3$=a$:x=18:gosub 1:&,2,2:pp$=a$
' date/time of last user logoff, prime time data
3134 x=19:gosub 1:&,2,2:z$=a$:x=20:gosub 1:input#2,p1%,p2%,p3%
' system reservation?
3135 x=21:gosub 1:&,2,2:l2=val(a$):l2$=(mid$(a$,3)):if l2 then:&,52,40,1
3136 x=35:gosub 1:&,2,2:am$=a$:an$=a$:&,15:d6$=an$+"M"
' clock type, lt. kernal device number
3138 x=37:gosub 1:&,2,2:y%=val(a$):x=38:gosub 1:&,2,2:lk%=val(a$)
' default color [cyan]:
3140 df%=3:x=40:gosub 1:&,2,2:a=val(a$):if a>. and a<16 then df%=a
' printer device #
3142 x=41:gosub 1:&,2,2:a=val(a$):if a then close 4:open 4,4,a
' password mask character(s)
' 10/20/2026: the password mask character is mask ($0ae2); 17136 ($42f0) is
' in im's program text (the C64 3.0's mask is $12f2; 17136 was 1.2's)
3144 x=42:gosub 1:&,2,2:a=val(a$):if a then poke {sym:mask},a
' 12/10/2026: the color theme, e.data record 22: four colors, two digits
' each: the mask's values and labels, the lightbar's background and its
' highlight (thmtbl, lbar2.asm; "^" or anything else, Image's own grays).
' The chat page's flash from them: highlight, labels, values, background,
' values, labels (pagecol). i/IM.lightbar 4600 edits it
3145 x=22:gosub 1:&,2,2:if len(a$)=8 then for i=0 to 3:poke {sym:thmtbl}+i,val(mid$(a$,i*2+1,2))and 15:next:for i=0 to 5:poke {sym:pagecol}+i,peek({sym:thmtbl}+val(mid$("310201",i+1,1))):next
' system time zone string
3146 x=45:gosub 1:&,2,2:tz$=a$
' BBS name
3148 x=47:gosub 1:&,2,2:bn$=a$
' * entering chat mode *, * exiting chat mode *
3150 x=48:gosub 1:&,2,2:c1$="{clear}{f6}{$07}"+a$+"{f6:2}":x=49:gosub 1:&,2,2:c2$="{f6:2}"+a$+"{f6:2}"
3152 x=51:gosub 1:&,2,2:cc$=a$
' new user credits
' 10/20/2026: start the clock from the date im was built (z$, d1$: weekday
' 1-7, YYMMDDHHMM; build.sh sets imdate). A clock chip or drive (3155-3156)
' replaces z$; with the clock set by hand (y%=0), 3170-3182 set the date and
' time from this, not from an empty z$ (which gave "??? 0, 2010")
3153 z$={usedef:imdate}:d1$=z$
3154 x=58:gosub 1:&,2,2:nc=val(a$)

' 10/27/2026: the clock from sub.clocks, im=10, as Image 3.0 does (22c8d09,
' 8948c5f): the method saved in e.data record 37 (y%), quietly; it knows every
' clock (CMD, DS12C887, Ultimate, TeensyROM, the last AutoMaint date), where
' 3348-3366 knew only CMD and Lt. Kernal. "Clock Set." on the same line (3405).
' Manual (y%=0), or no clock read: from the date im was built, as before (3170)
' 11/16/2026: d1$=z$, the time just read: 3153 left d1$ the build's date and
' time (the IRQ keeps d1str, not d1$, up to date until the ML's logoff points
' d1$ at it), and the DST check at 3158 (sub.clocks im=12) read that: on
' daylight time it moved the clock by the build's date, not the clock's
' 11/23/2026: c=$8f again before 3405: 3404 set it (the boot frame's colour),
' but sub.clocks uses c as a temporary (the hour, the minute), so "Clock Set."
' and the line above it came out in whatever colour that left
3155 if y% then z3$="Setting Clock...":gosub 3404:im=10:a$="clocks":gosub 74:if e%=. then d1$=z$:z2$=left$(" "+z3$+" Clock Set."+s$,36):c=$8f:gosub 3405:goto 3158
3156 z$={usedef:imdate}:gosub 3170
' 10/20/2026: usrlin and usrlinm (c64 970, 971): on the 128, 970 ($03ca)
' is in the routines BASIC 7 keeps in RAM, and poking it stopped the
' boot with ?SYNTAX ERROR
' 11/02/2026: then daylight saving time (sub.clocks im=12): the clock moved
' an hour if the BBS was off when DST started or ended, and the BBS's zone
' (tzoneh) with daylight time's hour in it
3158 poke {sym:usrlin},.:poke {sym:usrlinm},23:mp$=" ...More? (Y/n) "+"":im=5:gosub 447:im=12:a$="clocks":gosub 74:gosub 3250

3160 gosub 30:for x=1 to 40:gosub 1:&,2,2:st(x)=val(a$):next:close 2
3162 an$=am$:lt$=am$:tk$=left$(am$,1):gosub 3300
3164 close 2:gosub 3186:&,37
3166 a$=z$:t1=mn%:an$=z$:&,15:d2$=an$+"M":for i=54272 to i+24:poke i,.:next
3168 f1=3:&,27,1:goto 302

' $cec7 (longdate):
' 10/20/2026: the clock's date is at bootdate_at ($0ec7; c64 $cec7, 52935)
3170 a=val(left$(z$,1)):gosub 3184:poke {sym:bootdate_at},a
3172 a=val(mid$(z$,2,2)):gosub 3184:poke {sym:bootdate_at}+3,a
3174 a=val(mid$(z$,4,2)):gosub 3184:poke {sym:bootdate_at}+1,a
3176 a=val(mid$(z$,6,2)):gosub 3184:poke {sym:bootdate_at}+2,a
3178 b=val(mid$(z$,8,2))
3180 c=val(mid$(z$,10,2))
3182 &,62,b,c:b=b+80*((b=92)-(b=12))+12*((b=93)or(b=13)):&,58,b,.:return

' convert a to bcd:
3184 a=16*int(a/10)+a-int(a/10)*10:return

' get system disk names, read blocks free
3186 restore 3504:for q=. to 6:bf(q)=-1:next
' 11/23/2026: and each drive's device,drive and its type: sub.sysdos im=2
' names every device on the bus from its ROM ("m-r": no reset, no disk
' access) into tt$(8)-tt$(30) ("1581", "CMD HD", "Lt. Kernal", "?" for one
' it doesn't know); tt$(1)-tt$(8), the f-keys, were copied out at 3124
3188 z3$="Reading Blocks Free...":gosub 3404:im=2:a$="sysdos":gosub 74:for q=1 to 6:dr=q:gosub 61
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
' 11/23/2026: Esc Q after the count clears the rest of its line (the 128
' editor's, on the console: docs/prg-master.adoc), so a shorter count than what was
' on that row leaves no old digits behind. Between the name and the count,
' the device,drive (dv%, dr$: gosub 61 set them, through gosub 2) at 16 and
' its type at 22, the count's colon at 33: a 40-column line
3190 read b$:&"{f6}{rvs off}{lt. blue} {pound}$b Disk{pound}{back arrow}16{white}"+mid$(str$(dv%),2)+","+left$(dr$,len(dr$)-1)+"{pound}{back arrow}22"+tt$(dv%)+"{pound}{back arrow}33{lt. blue}{colon}{cyan}"+str$(a)+es$+"q":next:q=.:return

' new: from 3100- report ok/error
3192 gosub 5:c$="{lt. green}":if e% then c$="{lt. red}"
3194 &"{pound}{back arrow}20"+c$+"{pound}$e{f6}{lt. blue}":return

' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
3200 &,27,1:z1$=" Insert All System Disks In Correct ":z2$="       Drives{comma} And Press RETURN     "
' ----+----+----+----+----+----+----+----+
'                Or Press:                 (16)
'
' (1) to configure a new BBS
' (2) to convert from Image BBS 64 v1.2
' (3) to convert from Image BBS 64 v2.0
' (4) to reset your C128

' ----+----+----+----+----+----+----+----+----+----+----+----+----+----+----+----+
'                                   Or Press:                                      (35)
'
' (1) to configure a new BBS               (3) to convert from Image BBS 64 v2.0
' (2) to convert from Image BBS 64 v1.2    (4) to reset your C128
' 10/20/2026: lay the options out for the screen width (sw), as above
' "Or Press:" at column 16 (40 columns) or 35 (80 columns); i counts options
3202 &,70,16-19*(sw=80),6:&"{green}Or Press{colon}":r=8:c=0:i=0
3204 a$="to configure a new BBS":gosub 3214:a$="to convert from Image BBS 64 v1.2":gosub 3214
3206 a$="to convert from Image BBS 64 v2.0":gosub 3214:a$="to reset your C128":gosub 3214
3208 gosub 3408:lm=val(an$):on lm goto 3220,3222,3224,3226
3210 if an$=r$ then gosub 3414
3212 return
' print option i+1 (text in a$) at column c, row r, then move down a row;
' on an 80-column screen, options 3 and 4 go in a second column at 41
3214 i=i+1:&,70,c,r:&"{yellow}({white}{pound}!i{yellow}) {lt. green}"+a$:r=r+1:if sw=80 and i=2 then c=41:r=8
3216 return

3220 z3$="Configure Image BBS 128 v1.0":goto 3228
3222 z3$="Convert from Image BBS 64 v1.2":goto 3228
3224 z3$="Convert from Image BBS 64 v2.0":goto 3228
' [c64] sys 64738 (reset) = [128] sys 16384
3226 z3$="Reset C128":gosub 3404:gosub 93:if a=. then return:else sys 16384
' 11/05/2026: the start-up menu's lines cleared with 3414's Esc @, not four
' lines of spaces
3228 gosub 3404:gosub 3414
' 3240 f$="i/setup 128":close 15:open 1,dv%,1,f$:s=ds:close15:ifsthen:&"{f6}Cannot find {quotation}{pound}$f{quotation}. Halting.{pound}w5":goto 4048
' ds=63: file exists
' the setup module (Image BBS 3.0's, ported): i/su.config
' 11/13/2026: found by opening it on the boot disk (bd$), not BASIC 7's
' "rename (f$) to (f$)" (63: it's there), which says drive 0: on a Lt. Kernal
' that's LU 0, not the LU Image booted from (im 3077)
3240 f$="i/su.config":close 15:open 15,dv%,15:close 1:open 1,dv%,2,bd$+f$+",p,r":input#15,e1:close 1:close 15:if e1 then:&"{f6}Cannot find {quotation}{pound}$f{quotation}. Halting.{pound}w5":goto 4048
3242 new 4000:load f$,dv%:gosub 4000:return

' gosub from 3158
3250 dr=3:a$="e.lightdefs,s,r":gosub 4:if e% then close 2:goto 3300
3252 z3$="Setting Default Checkmarks...":gosub 3404
' 10/27/2026: the page number, 1-8 as i/IM.lightbar numbers them (it printed "!x")
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
3254 for x=. to 7:&,2,2:if len(a$)<>16 then:&"Lightbar defaults length error{comma} page"+str$(x+1)+"{f6}":goto 3258
3256 for i=1 to 16:&,52,x*16+i-1,val(mid$(a$,i,1)):next
3258 next:close 2

' FIXME: duplicate code
' restart log file
' 12/28/2026 (#117): under lock 2, so one station makes it, not two at once
3300 &,13,1,2:dr=3:a$="e.log"+left$(lt$,1):gosub 4:if e%=. then close 2:&,13,2,2:return
3302 dr=3:a$="e.log"+left$(lt$,1):gosub 18:close 2:an$=d1$:&,15:d6$=an$
3304 a$=" LOG START: "+d6$+"{f6} {pound}q0{yellow}{pound}o{midline}{pound}o{midline}{f6}":gosub 51
3306 gosub 33:x=44:gosub 1:print#2,d6$:close 2
3308 gosub 30:for x=12 to 22:st(x)=.:gosub 17:next:close 2:&,13,2,2:return

' 10/27/2026: 3348-3366 (read a CMD or Lt. Kernal clock) removed: sub.clocks
' does it now (3155)

' TODO: use WINDOW command?
' based on fixed code in
' https://github.com/Pinacolada64/ImageBBS3/blob/master/core/tests/i.test%20frame.lbl

' &,69 [writestring] can't do special petscii characters like {$b0}
3400 z1$="":z2$="":s$="{space:36}":&,70,1,2:&"{gray2}{$b0}"+mid$(ak$,2,36)+"{$ae}"
3401 for i=3 to 4:&,70,1,i:&"{gray2}{$dd}{gray3}{rvrs on}{pound}$s{rvrs off}{gray2}{$dd}":next
3402 &,70,1,5:&"{gray2}{$ad}"+mid$(ak$,2,36)+"{$bd}":return

' scroll z1$ up, display z2$
' add trailing spaces after z2$

' NOTE: Immutable line number
' pass z3$ as new line of info to scroll
' scroll z1$ and z2$ up. z3$ is new line to display
' pad z2$ out with spaces
3404 z1$=z2$:c=$8f:z2$=left$(z3$+s$,36)
' display both z2$ and z3$, don't scroll
' then the cursor to row 6, column 0 (as Image BBS 3.0): what's printed
' after a message starts under the frame
3405 &,69,2,3,z1$,c:&,69,2,4,z2$,c:&,70,0,6:return

' 11/06/2026: 3406, a test menu ("1) Option 1"... with no return) nothing
' called, removed

' NOTE: Immutable line number
' flash z1$ and z2$ until a key, then return it in an$ (the caller acts on it),
' as Image BBS 3.0 does: c toggles between gray ($8f) and yellow ($87) each
' half second; sgn() so two keys waiting still jump; "ti>i-31" ends the wait
' if the jiffy clock wraps at midnight
3408 c=$8f:gosub 3405
3409 i=ti+30
3410 on sgn(peek({sym:ndx})) goto 3412:if ti<i and ti>i-31 then 3410
3411 c=278-c:gosub 3405:goto 3409
' 12/17/2026 (the user's): both lines blank (s$, 3400's 36 spaces), not "":
' &,69 with "" leaves what's on the row, so "Insert All System Disks..." stayed
' as the frame's first line when setup started
3412 get an$:c=$8f:z1$=left$(s$,36):z2$=z1$:goto 3405
' &,69,<column>,<row>,<text>,<color>

' color index
' 5 c=1
' t=time, e=elapsed time (1/2 second, 30 jiffies)
' 10 t=ti:e=30
' an=non-zero when key is hit, check for expired timeout (elapsed jiffies>30)
' 20 on peek(198) goto 40:if ti<t+e then 20
' if so, toggle color index, print color and index value
' 30 c=1-c:printmid$("{yellow}{light gray}",c+1,1)c:goto 10
' key hit: read key buffer, convert to numeric value
' 40 get an$:print"key:"an$:lm=val(an$):if lm<1 and lm>3 then 20

' NOTE: Immutable line number
' clear screen lines 5-23 (0-based)
' reposition cursor on row 7, col 0
' TODO: clear line links?
' 3414 for i=6 to 23:&,70,.,i:&"{pound}{back arrow}38":next:&,70,.,6:return

' rows 6-23, as Image BBS 3.0 (24 is the status line)
' 10/20/2026: on an 80-column screen, also clear columns 39-78 (the MCI
' tab stops short of column 40)
' TODO: it would be nice to expand MCI tab to 80 columns
' 11/05/2026: one Esc @ (the 128 editor clears to the end of its window,
' botline: & output passes Esc sequences to it now, shdlr.asm), not 18 lines
' of spaces printed one at a time
3414 &,70,0,6:&es$+"@":&,70,0,6:return


' computer types:
3500 data"Commodore 64","Commodore 128","Amiga","Apple/Comp."
3502 data"IBM/Comp.","Macintosh","Atari/ST","Tandy Series","Other Type"
' system disk names:
' 11/06/2026: drive 5 is the Module disk (was "Plus-File": modules and plus
' files, i/ and sub.*, are what it holds)
3504 data"System","E-Mail","Etcetera","Directory","Module","User"
' TODO: move these lines into i/setup 128:
' 3510 rem &"{f6}RS232 Interface Type:{f6}Enter 0 for User Port{f6}Enter 1 for SwiftLink/Turbo232{f6}> {pound}i1"
' 3512 rem a=val(an$):ifa<0ora>1then3510
' 3514 rem gosub 33:x=32:gosub 1:print#2,an$:close2:return
3999 rem copr. 2023-2026 new image software {usedef:__BuildDate}

' error trap stuff
' 12/28/2026 (#117): locks 2 (taken up to 4 deep) and 3 given back, or an error
' while this station had them would leave the other stations waiting. Not x: the error
4000 &,38:for i=1 to 4:&,13,2,2:next:&,13,2,3:cm$=cm$+"":p$=p$+"":pr$=pr$+"":p1$=p1$+"":p2$=p2$+""
' 65418: RESTOR through the KERNAL jump table ($ff8a), as on the C64
' FIXME: mostly copy of 4048
4002 if x<128 then 4006:else a$="FATAL ERROR!!":gosub 51:sys 65418:print"{clear}{$0b}{white}{lowercase}{down:2}"a$:end
4004 &,38:&,61,.,8:print"&,37:goto 300:":end
' 10/24/2026: just get error string from reserved err$() array
' 4006 restore 4072
4006 rem
' 4008 read a$:if a$<>"errors" then 4008
' 4008 do until a$="errors":read a$:loop
' 4010 &,40:d$="GURU":if x>. and x<42 then for k=1 to x:read d$:next
4010 &,40:d$="GURU":if x>. and x<42 then d$=err$(x)
4012 a%=x:&"{f6}{lt. red} SYSTEM ERROR #{pound}%a {white}({pound}$d error){f6}":r$=chr$(13)
4014 a$="im":if e1=>3000 then a$=pr$:if e1=>4000 then a$=p1$:if e1=>60000 then a$=p2$
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
4016 a=e1:&"{lt. blue} In Line{colon}{gray3}{pound}!a {lt. blue}Of {gray3}{pound}$a{f6}"
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
4018 &"{f6}{lt. red}Recording Error{comma} Please Wait...":d$=str$(x)+" ("+d$+" error)"
4020 dr=3:a$="e.errlog,s,a":gosub 4:if e%=. then 4024
4022 a$="e.errlog,s,w":gosub 4
4024 print#2,na$r$id;r$d1$r$ac%;r$ph$r$rn$r$co$(co%)r$
4026 print#2,"Error :"d$r$"Line  :"e1;r$"Area  : "cm$r$"Prompt: "p$
4028 print#2,"Program: "pr$r$"Module: "p1$r$"Sub Module: "p2$
4030 print#2,"ML File: "ml$r$"Protocol: "d4$r$
4032 for i=1 to 10:a$=chr$(58-i):if hs$(i)<>"" then print#2," {uparrow}"a$": "hs$(i)
' a red border on an error, if the lightbar's right Dbg is on (line 24)
4034 next:print#2,"^":close 2:a=2:gosub 24
' 10/27/2026: count the error: st(39) since the daily reset (i/lo.automaint
' 4064), st(40) since setup. e.stats has 40 records (i/su.config); 39 and 40
' were unused. sub.display shows them in 80 columns
4035 gosub 30:i=1:x=39:gosub 16:x=40:gosub 16:close 2
4036 a$="User  : "+na$+r$+"Error :"+d$+r$+"Line  :"+str$(b)+r$+"Time  : {04}"+d1$+r$
4038 a$=a$+"Pfile : "+pr$+r$+"Area  : "+cm$+r$+".":remgosub 51
4040 close 2:&,37:for x=1 to 4:&,11,x:next:sy$="":sb$="":sg=.
4042 p2$="":is=.:p1$="":pr$="":ml$="":pr=-1:pf=.
' carrst = modem carrier status
' 4044 if ac%<>16 then:&,52,4,3:if a% or if (peek(2033) and 1)=. then 4050
' 10/21/2026: "if a% or if (...)" was a ?syntax error, here in the error handler
' itself: every error ended in it (trapped again by the &,37 on 4040, until
' break in 5). As the c64: local (a%), or the carrier lost latch clear
4044 if ac%<>16 then:&,52,4,3:if a% or (peek({sym:carrst}) and 1)=. then 4050
4046 f1=2:goto 302
' 65418: RESTOR through the KERNAL jump table ($ff8a), as on the C64
4048 a$="FATAL ERROR!!":gosub 51:sys 65418:print"{clear}{$0b}{white}{lowercase}{down:2}"a$:end
' check for local mode (a%), immediate logon mode (i%), or sysop id (id=1):
4050 &,52,4,3:if a% or i% or id=1 then 4068
' get sysop name:
4052 gosub 35:x=1:gosub 1:&,2,2:i1$=a$:close 2:kk=.:a$="s.errmail,s,r":dr=1:gosub 4:if e% then close 2:goto 4068
'    kk=kk+1:&,2,2:s=(64andst):tt$(kk)=a$:ifs=.then4054
' 10/22/2026: stop at the end of the file or any error (st<>0), not only at EOF (64):
' a read error without bit 6 ran on until tt$() gave ?bad subscript
' 10/27/2026: kk<254, not 255: tt$() is DIMmed 254, and kk<255 let it reach 255
4054 do while st=. and kk<254:kk=kk+1:&,2,2:tt$(kk)=a$:loop
4056 close 2:tt$=na$:a$="a":gosub 32:if e% then a$="w":gosub 32
4058 a$="[System Error ("+d$+")]":a=.:print#2,i1$r$1;r$d1$r$a$r$
4060 gosub 39:close 15
4062 gosub 30:i=1:x=14:gosub 16:x=25:gosub 16:x=32:gosub 16:close 2
' backspaces over "Recording Error, Please Wait..." up to the point of "Record":
' 11/10/2026: symbols in & output as quoter tokens (CLAUDE.md)
4064 &"{pound}ho{pound}h9ed!{f6:2}{white}{$07}You Have New E-Mail Waiting{colon}{f6:2}{green}Read Now{question} ":gosub 96
4066 if a then a$="E"+"M":goto 70
4068 pr$="":goto 300
' 10/24/2026: just read strings from reserved array err$()
' 30 errors in BASIC 2.0
' 41 errors in BASIC 7.0
' error strings also used in another module...
' 4070 data"errors"
' 1-3
' 4072 data"TOO MANY FILES","FILE OPEN","FILE NOT OPEN"
' 4-6
' 4074 data"FILE NOT FOUND","DEVICE NOT PRESENT","NOT INPUT FILE"
' 7-9
' 4076 data"NOT OUTPUT FILE","MISSING FILE NAME","ILLEGAL DEVICE NUMBER"
' 10-12
' 4078 data"NEXT WITHOUT FOR","SYNTAX","RETURN WITHOUT GOSUB"
' 13-15
' 4080 data"OUT OF DATA","ILLEGAL QUANTITY","OVERFLOW"
' 16-18
' 4082 data"OUT OF MEMORY","UNDEF'D STATEMENT","BAD SUBSCRIPT"
' 19-21
' 4084 data"REDIM'D ARRAY","DIVISION BY ZERO","ILLEGAL DIRECT"
' 22-24
' 4086 data"TYPE MISMATCH","STRING TOO LONG","FILE DATA"
' 25-27
' 4088 data"FORMULA TOO COMPLEX","CAN'T CONTINUE","UNDEFINED FUNCTION"
' 28-32
' 4090 data"VERIFY","LOAD","BREAK ","CAN'T RESUME","LOOP NOT FOUND"
' 33-35
' 4092 data"LOOP WITHOUT DO","DIRECT MODE ONLY","NO GRAPHICS AREA"
' 36-38
' 4094 data"BAD DISK","BEND NOT FOUND","LINE # TOO LARGE"
' 39-41
' 4096 data"UNRESOLVED REFERENCE","UNIMPLEMENTED COMMAND","FILE READ"
4100 rem "im: copr. 1996 new image 5/6/96-jlf"
4102 rem "im 128" {usedef:__BuildDate} {usedef:__BuildTime} rs
