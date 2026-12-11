1 rem 80 columns, row 22: a 16-character module name (columns 48-63) next to
2 rem &,9's window (64-79), with the mask on. "abcdefghijklmnop" has to end
3 rem at 63 and "Commodore 128" stay whole after it
5 sys 7171:poke 2794,0:poke 2787,1:poke 53252,60
6 &chr$(147)
10 &,18,1
20 for i=0 to 15:poke 6570+i,65+i:next:poke 6569,16:poke 6568,1
30 an$="Commodore 128":&,9
40 &"module name and &,9 set"+chr$(13)
50 goto 50
