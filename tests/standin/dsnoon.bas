1 rem dsnoon: VICE's DS12C887 starts in 24-hour mode with register B
2 rem saying 12-hour (0), so at noon it gives $12 (12 AM) where a chip
3 rem gives $92. Writing B back (sub.clocks' sub.ds12c887) puts VICE in
4 rem B's mode: hour register 4 before and after. Needs -ds12c887rtc
5 rem -ds12c887rtcbase 0xd700. Between 1 and 11 PM: 13-23 before, 81-91 after
10 cp=55040:print chr$(147);"dsnoon"
20 poke cp,11:f=peek(cp+1):poke cp,4:h1=peek(cp+1)
30 poke cp,11:poke cp+1,f:poke cp,4:h2=peek(cp+1)
40 print "b";f;"hour before ";hex$(h1);" after ";hex$(h2)
50 print "done"
