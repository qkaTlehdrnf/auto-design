import cadquery as cq, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, numpy as np, glob, os
from matplotlib.path import Path; from matplotlib.patches import PathPatch
from matplotlib import font_manager as fm
for f in glob.glob('/usr/share/fonts/**/*',recursive=True)+glob.glob('/tmp/*.ttf'):
    if any(k in f for k in('Nanum','NotoSansCJK','NotoSansKR','korean')): fm.fontManager.addfont(f); plt.rcParams['font.family']=fm.FontProperties(fname=f).get_name(); print(f); break
plt.rcParams['axes.unicode_minus']=False
L={'shell':('몸통 (강판 3 mm)','#8fa3b5'),'accumulator':('흡입 어큐뮬레이터','#b7c4cf'),'cylinder':('실린더','#c9803a'),'roller':('롤러','#e8c547'),'vane':('베인','#d04848'),'shaft':('편심축','#4b5860'),'main_bearing':('위 베어링','#6d9f71'),'sub_bearing':('아래 베어링','#9cc29f'),'stator':('고정자 철심','#9aa0a6'),'windings':('권선','#c4663a'),'rotor':('회전자 철심','#707780'),'magnets':('자석','#7a4fb5'),'balance':('균형추','#d9b44a'),'muffler':('소음기','#7fb3c8')}
fig,ax=plt.subplots(figsize=(7.2,8)); seen=set()
def draw(shape,c,lab):
    for f in shape.faces().vals():
        vs=[]; cd=[]
        for w in [f.outerWire()]+f.innerWires():
            p=[]
            for e in w.Edges() if False else cq.Wire.assembleEdges(w.Edges()).Edges(): pass
            pts=[]
            for e in w.__iter__() if hasattr(w,'__iter__') else w.Edges(): 
                q=[e.positionAt(t) for t in np.linspace(0,1,2 if e.geomType()=='LINE' else 14)]; pts.append([(v.y,v.z) for v in q])
            pp=pts[0]
            for s in pts[1:]:
                d0=np.hypot(*np.subtract(pp[-1],s[0])); d1=np.hypot(*np.subtract(pp[-1],s[-1]))
                if len(pp)==len(pts[0]) and min(np.hypot(*np.subtract(pp[0],s[0])),np.hypot(*np.subtract(pp[0],s[-1])))<min(d0,d1)-1e-6: pp=pp[::-1]; d0=np.hypot(*np.subtract(pp[-1],s[0])); d1=np.hypot(*np.subtract(pp[-1],s[-1]))
                pp=pp+(s if d0<=d1 else s[::-1])
            vs+=pp+[pp[0]]; cd+=[Path.MOVETO]+[Path.LINETO]*(len(pp)-1)+[Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(vs,cd),fc=c,ec='#222',lw=.5,label=lab if lab not in seen else None)); seen.add(lab)
for fn in sorted(glob.glob('cad/parts/*.step')):
    n=os.path.basename(fn)[:-5]; k=next((k for k in L if n.startswith(k)),None); lab,c=L[k] if k else ('기타 (단자, 볼트, 발)','#cccccc')
    s=cq.importers.importStep(fn); pl=cq.Workplane('YZ').rect(400,500).extrude(.02)
    try:
        q=s.intersect(pl); q=q.faces('<X')
        if q.vals(): draw(q,c,lab)
    except Exception as e: print(n,e)
ax.set_xlim(-60,108); ax.set_ylim(-6,162); ax.set_aspect('equal'); ax.set_xlabel('mm'); ax.set_ylabel('mm'); ax.legend(loc='upper left',bbox_to_anchor=(1,1),fontsize=9,frameon=False); ax.spines[['top','right']].set_visible(False)
fig.savefig('out/section.png',dpi=140,bbox_inches='tight')
import motors as mo, motor_fem as f, math
r=f.solve(mo.C,0,(0,0,0),2.); fig,ax=plt.subplots(figsize=(6.4,5.6)); X=r['X']*1e3; t=ax.tripcolor(X[:,0],X[:,1],r['tri'],np.minimum(r['B'],2),cmap='viridis',rasterized=True); ax.tricontour(X[:,0],X[:,1],r['tri'],r['a'],24,colors='w',linewidths=.5); ax.set_aspect('equal'); ax.set_xlabel('mm'); fig.colorbar(t,label='자속 밀도 (T)'); fig.savefig('out/field.png',dpi=140,bbox_inches='tight'); print(r['n'])
