1 rem & calls the guide had described only from the source (12/01/2026):
2 rem &,64 (convstr), &,53 (logoff), &,45/&,46 (prtvar), &,50 (outscn),
3 rem &,43 (chatchk), &,47 (carchk), &,67 (copyrite), &,63 (inline1:
4 rem tools/ampcalls.py types the input), &,10 (term: the script pokes
5 rem 653, the c64's shift flags, to see whether that's what ends it)
8 sys 7171:poke 2794,0:poke 2787,1:poke 53252,80
10 &chr$(147):q$=chr$(92):r$=chr$(13)
20 rem &,64,1-4, on copies (+""): results and character codes
21 an$="O'MALLEY'S BAR"+"":&,64,1:&"64,1 shifted: "+an$+r$
22 an$="o'malley's bar"+"":&,64,1:&"64,1 plain:   "+an$+r$
23 an$="host"+chr$(134)+"port"+"":&,64,2:&"64,2 f3: "+str$(asc(mid$(an$,5,1)))+" | want 58"+r$
24 an$=chr$(135)+chr$(139)+chr$(140)+"":&,64,2:&"64,2 f5 f6 f8:"+str$(asc(an$))+str$(asc(mid$(an$,2)))+str$(asc(mid$(an$,3)))+" | want 135 139 140"+r$
25 an$="file: a*b?"+"":&,64,3:&"64,3: "+an$+" | want file- a-b-"+r$
26 an$=chr$(135)+chr$(139)+chr$(140)+"":&,64,4:&"64,4 f5 f6 f8:"+str$(asc(an$))+str$(asc(mid$(an$,2)))+str$(asc(mid$(an$,3)))+" | want 34 13 94"+r$
27 b$="HELLO"+"":an$=b$:&,64,1:&"64,1 an$=b$: b$ is now "+b$+r$
28 for i=1 to 2:an$="WORD":&"64,1 literal, pass"+str$(i)+": "+an$:&,64,1:&" -> "+an$+r$:next
30 rem &,53: curdsp (2772), chatpage (53256), sndrept (6278), d1$
31 poke 53256,1:poke 6278,5:d1$="test":&,53,1
32 &"53,1: curdsp"+str$(peek(2772))+" chat"+str$(peek(53256))+" snd"+str$(peek(6278))+" d1$ "+d1$+" | want 1 0 0 digits"+r$
33 &,53:&"53: curdsp"+str$(peek(2772))+" | want 0"+r$
40 rem &,45/&,46: a$ is ml variable 1; mci (6350) 1 = mci off
41 b$="ok":a$="["+q$+"$b]":poke 6350,1:&"45 mci off: ":&,45,1:&r$
42 &"46 mci off: ":&,46,1:&" | want [ok]"+r$:poke 6350,0
43 &"45 mci on:  ":&,45,1:&" | want [ok]"+r$
50 &"50: [":poke 254,65:&,50:&"] | want [a]"+r$
55 rem &,43: cht left is check 8
56 &,52,8,1:&,43:x=peek(6):&,52,8,0:&,43:y=peek(6)
57 &"43: on"+str$(x)+" off"+str$(y)+" | want not 0, 0"+r$
60 &,47:&"47:"+str$(peek(6))+" (local"+str$(peek(53248))+") | want 0"+r$
65 &,67:&"67 an$: "+an$+r$
70 rem &,1, then &,63 with another prompt (the script types abc, def)
71 poke 53252,10:p$="one":&,1:a1$=an$:p$="two":&,63
72 &r$+"1: "+a1$+"  63: "+an$+" | want abc def"+r$
80 &"term"+r$:&,10:&"term left"+r$
90 &"done"+r$
99 goto 99
