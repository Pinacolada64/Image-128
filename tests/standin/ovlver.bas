1 rem &,16,254 (asm/ovlver.asm, 12/01/2026): each "++" overlay loaded with
2 rem &,7 and asked for its build date and time, in a$ (copied at once:
3 rem it points into the overlay). then &,16,255 as before, in three that
4 rem answer it (netsub 10, netlist 9, copier 2): the other calls still
5 rem reach their code. "done"
8 sys 7171:poke 2794,0:poke 2787,1:poke 53252,80
10 &chr$(147):r$=chr$(13):restore 90
20 read n$:if n$="end" then 50
30 a$="0:++ "+n$:&,7,8,2:a$="":&,16,254,254:v$=a$+""
40 &left$(n$+"          ",10)+v$+r$:goto 20
50 for i=1 to 3:read n$,w:a$="0:++ "+n$:&,7,8,2:a%=-1:&,16,255
60 &"&,16,255 "+left$(n$+"          ",10)+str$(a%)+" | want"+str$(w)+r$:next
70 &"done"+r$
80 goto 80
90 data index,clock,menu2,2,read,post,path,net,netsub,netlist,copier,visual
91 data chatmode,xmodem,punter,end
92 data netsub,10,netlist,9,copier,2
