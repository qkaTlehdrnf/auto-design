"""경첩 높이에서 앞판·보강 상자·옆판이 물리는 꼴 -> img/hinge_joint.png"""
import cadquery as cq,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt,os,glob
from matplotlib import font_manager as fm
for f in glob.glob('/usr/share/fonts/**/Nanum*.ttf',recursive=True)+glob.glob('/usr/share/fonts/**/Noto*CJK*',recursive=True): fm.fontManager.addfont(f)
plt.rcParams['font.family']=[n for n in ('NanumGothic','Noto Sans CJK KR','Noto Sans CJK JP') if n in {x.name for x in fm.fontManager.ttflist}] or ['sans-serif']
H=os.path.dirname(os.path.abspath(__file__)); L=lambda n:cq.importers.importStep(f'{H}/cad/parts/{n}.step').val()
P=dict(side_panel_R='#8FA3B5',front_panel='#D4574E',hinge_tap_1='#E0A63C'); fig,ax=plt.subplots(1,2,figsize=(13,6.2),gridspec_kw=dict(width_ratios=[1.5,1]))
def sec(a,plane,at,ix,iy,win):
    for n,c in P.items():
        b=cq.Workplane('XY').box(.02 if plane=='x' else 200,60,.02 if plane=='z' else 400).translate((at if plane=='x' else 560,10,at if plane=='z' else 440)).val()
        for q in L(n).intersect(b).Solids():
            for f in q.Faces():
                nn=f.normalAt(); 
                if abs(nn.z if plane=='z' else nn.x)<.99: continue
                w=f.outerWire(); v=[p.toTuple() for p in [e.positionAt(t) for e in cq.Workplane(obj=w).val().Edges() for t in (0,)]]
                pts=[x.toTuple() for x in w.positions([i/400 for i in range(400)])]; a.fill([p[ix] for p in pts],[p[iy] for p in pts],color=c,lw=0)
                break
    a.set_xlim(*win[:2]); a.set_ylim(*win[2:]); a.set_aspect('equal')
sec(ax[0],'z',506.,0,1,(555,602,19,-1)); ax[0].set_title('위에서 본 단면 (빗살 높이)'); ax[0].set_xlabel('왼쪽 ← mm → 오른쪽'); ax[0].set_ylabel('앞 ↑ mm ↓ 뒤')
for t,xy,tx in (('앞판',(565,.4),(557,2.9)),('앞 입술',(588,2.1),(566,3.4)),('옆판 턱 + 덧판',(598,4.4),(584,11.5)),('뒤 빗살',(590,6.9),(588,14)),('보강 상자',(575,16),(565,12)),('옆판',(599.6,14),(590,17.5))): ax[0].annotate(t,xy,tx,fontsize=12,arrowprops=dict(arrowstyle='-',color='#333'))
sec(ax[1],'x',589.,1,2,(-1,12,428,512)); ax[1].set_aspect(.22); ax[1].set_title('옆에서 본 단면 (경첩 높이 일부)'); ax[1].set_xlabel('앞 ← mm → 뒤'); ax[1].set_ylabel('높이 mm')
plt.tight_layout(); plt.savefig(H+'/img/hinge_joint.png',dpi=110)
