exec(open('cand.py').read().split("print('밖 귀")[0])
allm=mg([n for n in P if P[n]['step']<=11.6 and n!='base_pan']);f=mg([n for n in P if n!='base_pan'])
for x,y in((34,22),(36,20),(38,20),(110,22),(112,20),(120,20),(104,22)):
    b=A['base_pan'].ray.intersects_location([[x+dx,y+dy,60] for dx in(-6,6) for dy in(-6,6)],[[0,0,-1]]*4)[0]
    print((x,y),'귀',q(f,box(x,y,14,21.4,27)),'Ø12',q(allm,cyl(x,y,6,27,370)),'Ø10',q(allm,cyl(x,y,5,27,370)),'바닥 z',sorted(set(b[:,2].round(1))),'너트 밑',q(f,cyl(x,y,5,14,19.9)))
print('앞판 뒤',A['front_panel'].bounds.round(1).tolist())
pc=[c for c in A['pcb_components'].split()]
for x,y in((92,218),(116,218)):
    for c in pc:
        B=c.bounds;dx=max(B[0][0]-x,x-B[1][0],0);dy=max(B[0][1]-y,y-B[1][1],0);d=np.hypot(dx,dy)
        if d<8:print((x,y),'부품',B.round(1).tolist(),'중심까지',round(d,1))
print(A['ebox_hood'].bounds.round(1).tolist())
