1 rem the 80-column cursor (tools/vdccursor.py looks at each stop): on, where
2 rem the text ends, after & (stops 1-4: a short string, one that wraps
3 rem words, an empty one, one ending in return), and while &,1 waits (stop
4 rem 5) and &,4 is polled (6)
8 sys 7171:poke 2794,0:poke 2787,1:poke 53252,80:r$=chr$(13)
10 &,18,1:&chr$(147):&chr$(5)+"hello":gosub 90
20 lp=1:&r$+chr$(158)+"words wrapped at the edge of the screen, enough of them that the line has to break somewhere":gosub 90
30 &"":gosub 90
40 &chr$(154)+"a line"+r$:gosub 90
50 poke 53252,10:p$="name":&,1:&r$+"got "+an$:poke 250,6
60 &,4:if peek(250)=6 then 60
70 poke 250,99
80 goto 80
90 x=x+1:poke 250,x
92 if peek(250)=x then 92
94 return
