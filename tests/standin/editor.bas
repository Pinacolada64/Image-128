1 rem the line editor (&,54, entry1) as sub.editor starts it: 11/29/2026 it
2 rem waits in bank 1's hidden top and caller swaps it in at protostart
3 rem (swap1 out first, back after), hiswap.asm. type two lines, then .s:
4 rem the editor returns x=1 (saved), and tt$(1), tt$(2) hold the lines.
5 rem sub.editor 60018-60022's pokes: lines 6338, mline 6332, flags 6334,
6 rem cline 6335, modes 6339. prints "done"
8 sys 7171:poke 2794,0:poke 2787,1:poke 53252,40
9 dim tt$(254)
10 &chr$(147)
12 poke 6338,20:poke 53249,0:poke 6332,1:poke 6334,4:poke 6335,1:poke 6339,87
14 &"editor test: type two lines, then .s"+chr$(13)
20 &,54,0:a=peek(7):b=peek(6)
30 &chr$(13)+"x="+str$(a)+" 1:"+tt$(1)+" 2:"+tt$(2)+chr$(13)
32 &"done"+chr$(13)
40 goto 40
