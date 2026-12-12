1 rem i.test calls 71's two lengths (12/12/2026): len() and the visible
2 rem length &,15,7 centers by, from &,15,8 on tt$(1) alone (peek(6),
3 rem sareg), with tt$(1) put back after. failed checks are listed at the
4 rem end, then "done". \ is the pound (petcat)
10 sys 7171:poke 2794,0:poke 2787,1:poke 53252,60:poke 56328,0
15 print chr$(147);:f=0:f$="":dim tt$(5):tt$(1)="kept"
20 c$="hello":x$="plain":xl=5:xv=5:gosub 900
25 c$=chr$(5)+"hello"+chr$(146):x$="colors":xl=7:xv=5:gosub 900
30 b$="world":c$="hi \$b!":x$="pound-$":xl=7:xv=9:gosub 900
35 n%=123:c$="n=\%n":x$="pound-%":xl=5:xv=5:gosub 900
40 c$=chr$(154)+"Hello"+chr$(5)+", \$b! "+chr$(159)+"(\%n)"+chr$(5):x$="test 71's example":xl=21:xv=19:gosub 900
45 if tt$(1)<>"kept" then f=f+1:f$=f$+" tt$(1)-not-kept"
50 print:if f then print "failed:";f$
55 print "done";f
60 goto 60
900 l=len(c$):t$=tt$(1):tt$(1)=c$:&,15,8,0,1:v=peek(6):tt$(1)=t$
910 print x$;": len";l;"visible";v
920 if l<>xl then f=f+1:f$=f$+" "+x$+"-len"+str$(l)
930 if v<>xv then f=f+1:f$=f$+" "+x$+"-visible"+str$(v)
940 return
