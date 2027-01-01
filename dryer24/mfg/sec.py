exec(open('/root/mfg/check/d2_1228/probe.py').read().split("print(len(BD)")[0])
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def sec(n,y):
    s=L(n).intersect(B(-1,601,y,y+.05,0,850)); return s
fig,ax=plt.subplots(1,3,figsize=(21,9))
for a,y in zip(ax,(.4,4,8)):
    for n in BD:
        q=BD[n]
        if q[0][1]>y+.05 or q[1][1]<y or q[1][0]<440 or q[0][2]>720 or q[1][2]<340: continue
        s=sec(n,y); 
        if s.Volume()<1e-4: continue
        for f in s.Faces():
            if abs(f.normalAt().y)>.99:
                for w in f.Wires():
                    p=[(v.x,v.z) for v in (w.positionAt(t/200) for t in range(201))]; ln,=a.plot(*zip(*p),lw=1.2,label=n)
                break
    a.set_xlim(440,605); a.set_ylim(340,720); a.set_title(f'y={y}'); h,l=a.get_legend_handles_labels(); d=dict(zip(l,h)); a.legend(d.values(),d.keys(),fontsize=6)
plt.savefig('sec.png',dpi=60)

src=open('/root/mfg/check/d2_1228/probe.py').read(); exec(src[src.index("def hit"):src.index("for x in(12,588)")])
for y0,y1 in((.9,5.8),(5.8,9.8),(9.8,14),(14,20)): print(y0,y1,hit(B(500,592,y0,y1,425,635)),'왼',hit(B(8,100,y0,y1,425,635)))
