1 rem module swaps without end, for tools to watch the 80-column status
2 rem line's Swp (stat_vdc, drawn by hiswap since 11/30/2026): &,9 swaps
3 rem swap2 in from bank 1's hidden top and back out each time
8 sys 7171:poke 2794,0:poke 2787,1:poke 53252,80
10 &chr$(147):&,18,1:an$="hello"
20 &"looping"+chr$(13)
22 &,9,0:goto 22
