"""문 고무 단면 그림 (아래쪽, x 300): img/gasket.png"""
import cadquery as cq,json,os,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
H0=os.path.dirname(os.path.abspath(__file__)); J=json.load(open(H0+'/cad/parts.json'))
ft=[f.name for f in fm.fontManager.ttflist if 'CJK' in f.name or 'Nanum' in f.name]; plt.rcParams['font.family']=ft[:1] or ['DejaVu Sans']; print(ft[:1]); plt.rcParams['axes.unicode_minus']=False
C={'door_bowl':'#8EC6DE','front_panel':'#D0584E','door_gasket':'#555B63','tub_front':'#E0A640','gasket_clamp_front':'#1F7A4D','gasket_clamp_tub':'#1F7A4D','drum_front':'#A9B0B8','door_inner':'#C9CDD2','door_ring':'#C9CDD2','door_frame':'#3E4650','bowl_pad':'#555B63','door_lens':'#20262E'}
fig,a=plt.subplots(figsize=(10.5,6.4),dpi=130); sl=cq.Solid.makeBox(.2,170,120,cq.Vector(322,-40,212))
for n,c in C.items():
    s=cq.importers.importStep(f'{H0}/cad/parts/{n}.step').val().intersect(sl)
    for f in (s.Faces() if s else []):
        if abs(f.normalAt().x)>.9 and f.Center().x<322.01:
            p=[q.toTuple() for q in sum([e.positions([i/12 for i in range(12)]) if e.geomType()!='LINE' else [e.startPoint(),e.endPoint()] for e in f.outerWire().Edges()],[])]
            v=f.tessellate(.05); 
            for t in v[1]: a.fill([v[0][i].y for i in t],[v[0][i].z for i in t],color=c,lw=.3)
for t,xy,tx in (('유리를 누르는 입술',(33,294.5),(20,318)),('앞판에 무는 홈',(9,255.5),(-74,300)),('앞 조임 테',(12.5,250),(-74,262)),('수조 쪽 조임 테',(74.5,261),(84,240)),('수조',(78,266),(92,270)),('문 유리',(44,302),(58,314)),('앞 접힘',(28,257),(26,240)),('뒤 접힘',(59,259),(52,240)),('앞판',(10,239),(24,228)),('유리 누름 테',(-3,246),(-74,280)),('강판 테',(-20,239.3),(-74,246))):
    a.annotate(t,xy,tx,fontsize=10,arrowprops=dict(arrowstyle='-',color='#333',lw=.8))
a.set_xlim(-76,112); a.set_ylim(214,324); a.set_aspect('equal'); a.set_xlabel('앞 ← 깊이 (mm) → 뒤'); a.set_ylabel('높이 (mm)'); a.set_title('문 아래쪽 단면 (닫힌 상태)'); fig.tight_layout(); fig.savefig(H0+'/img/gasket.png')
