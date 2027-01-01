exec(open('/root/mfg/check/d2_1228/probe.py').read().split("print(len(BD)")[0])
src=open('/root/mfg/check/d2_1228/probe.py').read(); exec(src[src.index("def hit"):src.index("for x in(12,588)")])
t=L('top_panel'); print(bb(t),len(t.Solids()),round(t.Volume()*7.85e-6,2),'kg')
print('가운데 두께',[bb(s)[4:] for s in t.intersect(B(300,300.5,300,300.5,820,855)).Solids()])
for y in(3,12,30,100,320,600,640): print('y',y,[[round(v,1) for v in bb(s)[:2]+bb(s)[4:]] for s in t.intersect(B(-1,601,y,y+.05,825,848.8)).Solids()])
for x in(20,100,250,300,560,583,595): print('x',x,[[round(v,1) for v in bb(s)[2:]] for s in t.intersect(B(x,x+.05,-1,652,825,848.8)).Solids()])
print('윗면 구멍',[bb(s)[:4] for s in B(1,599,1,645,849.5,849.8).cut(t).Solids()][:10])
print('닿거나 0.3 안의 부품')
T=bb(t)
for n in BD:
    q=BD[n]
    if q[1][2]>829 and n!='top_panel':
        d=t.distance(L(n)); 
        if d<1.2: print(n,round(d,2),[round(float(v),1) for v in (*q[:,0],*q[:,1],*q[:,2])])
