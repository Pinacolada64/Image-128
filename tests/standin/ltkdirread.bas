1 rem sub.su.copy's dir read on a lt. kernal lu ("$5"): &,2,2,2 then &,2,2,30
2 rem for the header, then each line &,2,2,2 (its link) and &,2,2,30, with
3 rem st after each read. run by tools/ltk_dos.py (no parts: it just ends)
60 sys 7171:poke 2794,0:poke 2787,1:poke 53252,60:poke 53248,1
70 print chr$(147);"the dir read on $5":d=8
80 close 2:open 2,d,0,"$5":&,2,2,2:print "load";len(a$);st:&,2,2,30:print "header";len(a$);st;mid$(a$,5,20)
90 for i=1 to 6:&,2,2,2:print "link";len(a$);st;:&,2,2,30:print " line";len(a$);st;mid$(a$,3,20):next
100 close 2:print "done"
