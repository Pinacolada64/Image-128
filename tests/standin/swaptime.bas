1 rem how long module swaps take: 50 &,9 calls (swap2 swapped in from bank
2 rem 1's hidden top and back out each time, hiswap.asm), timed in jiffies
3 rem (ti). 80 columns: the status line's Swp (stat_vdc) is drawn on each.
4 rem the mask on (&,18,1): btmvar draws nothing with it off. prints "done"
8 sys 7171:poke 2794,0:poke 2787,1:poke 53252,80
10 &chr$(147):&,18,1:an$="hello"
20 t=ti:for i=1 to 50:&,9,0:next:t=ti-t
30 &"50 swaps:"+str$(t)+" jiffies"+chr$(13)+"done"+chr$(13)
40 goto 40
