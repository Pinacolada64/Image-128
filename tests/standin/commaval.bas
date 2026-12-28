1 rem i.empire's {:sub.comma_value} (600-640, as it is) against one with
2 rem print using caught by &,15,9 (700-720): each prints x with commas,
3 rem right-justified in 11 if j. times 10 rounds of eight values each way,
4 rem in jiffies, then shows both for the eight, j 0 and 1 ([old] [new]).
5 rem \ is the pound (petcat). prints "done"
10 sys 7171:poke 2794,0:poke 2787,1:poke 53252,80
20 &chr$(147):dim v(7):for i=0 to 7:read v(i):next
30 data 7,42,1234,56789,1234567,-45678,123456789,0
50 j=0:t=ti:for k=1 to 10:for i=0 to 7:x=v(i):gosub 600:next:next:t1=ti-t
55 t=ti:for k=1 to 10:for i=0 to 7:x=v(i):gosub 700:next:next:t2=ti-t
60 j=1:t=ti:for k=1 to 10:for i=0 to 7:x=v(i):gosub 600:next:next:t3=ti-t
65 t=ti:for k=1 to 10:for i=0 to 7:x=v(i):gosub 700:next:next:t4=ti-t
68 &chr$(147):for j=0 to 1:for i=0 to 7:x=v(i):&"[":gosub 600:&"] [":gosub 700:&"]"+chr$(13):next:next
70 &"old j0"+str$(t1)+" new j0"+str$(t2)+" old j1"+str$(t3)+" new j1"+str$(t4)+chr$(13)
75 &"done"+chr$(13)
80 goto 80
600 z$=mid$(str$(x),2,9):l=len(z$):a=l:if j then:&left$("           ",9-l+abs(l<4)+abs(l<7))
610 &left$("-",-(x<.)):if l<4 then:&"\$z":return
620 a=a-3:if a>3 then 620
630 &left$(z$,a):for y=a+1 to l step 3:if a<>l then:&","
640 &mid$(z$,y,3):next:return
700 &,15,9:print using "###,###,###";x;:&,15,9,1,z$
710 if j=0 then l=len(str$(x))-1:z$=right$(z$,l+int((l-1)/3)-(x<.))
720 &z$:return
