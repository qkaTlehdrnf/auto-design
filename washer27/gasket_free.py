"""문 고무의 눌리기 전 꼴 (금형 치수) 과 단면 그림. cad/door_gasket_free.step, img/gasket.png"""
import re,os; s=open('b_head.py').read(); exec(s.replace("os.path.abspath(__file__)","'/root/w27/x'"))
t=open('b_body.py').read(); P0=eval(re.search(r"^dg=rev\((\[.*?\])\)$",t,re.M)[1],dict(_gl=lambda y:196-(y-10.75)*13/43+.05))
DR=3.0; F=[(r-DR,y) if r<200 and y<30 else (r,y) for r,y in P0]
i=next(k for k,p in enumerate(F) if p==(236.2,12.9)); F[i+1:i+1]=[(236.2,13.2),(236.7,13.5),(236.7,13.9),(236.2,14.2),(236.2,17.2),(236.7,17.5),(236.7,17.9),(236.2,18.2)]      # 물림 줄 둘 0.5 x 1
i=next(k for k,p in enumerate(F) if p==(216,80)); F[i+1:i+1]=[(216,79.6),(215.5,79.3),(215.5,78.9),(216,78.6),(216,71.4),(215.5,71.1),(215.5,70.7),(216,70.4)]      # 뒤 덮개 안쪽 줄 둘 0.5 (생산기술 r16)
q=rev(F); assert q.isValid(); cq.exporters.export(cq.Workplane(obj=q),'cad/door_gasket_free.step')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Polygon,Circle
import matplotlib.font_manager as fm; K=[f.name for f in fm.fontManager.ttflist if 'CJK' in f.name or 'Nanum' in f.name]; plt.rcParams['font.family']=K[0] if K else 'DejaVu Sans'; ko=bool(K)
fig,a=plt.subplots(figsize=(9,6)); 
for pts,c,l in(([(201,-2.75),(196,10.75),(183,53.75),(178,53.75),(191,10.75),(196,-7.1),(229.5,-7.1),(229.5,-2.75)],'#AFC6D2',('유리','glass')),([(236.2,0),(237,0),(237,19.6),(236.2,19.6)],'#222',('앞판 턱','panel lip')),([(212,68),(216,68),(216,82),(300,82),(300,85),(212,85)],'#C9B98A',('수조','tub')),([(258.7,40),(299,40),(299,81.5),(231.7,81.5),(231.7,67)],'#999',('앞추','weight')),(P0,'#444',('고무 (닫힘)','gasket, closed'))): a.add_patch(Polygon(pts,fc=c,ec='k',lw=.5,label=l[0 if ko else 1]))
a.add_patch(Polygon(F,fill=False,ec='r',ls='--',lw=1,label='고무 (눌리기 전)' if ko else 'gasket, free'))
for r,y,w in((233.6,16.2,1.5),(219.8,75,1.4)): a.add_patch(Circle((r,y),w,fc='#4477cc'))
a.set_xlim(175,300); a.set_ylim(90,-12); a.set_aspect('equal'); a.legend(loc='upper right',fontsize=8); a.set_xlabel('r (mm)'); a.set_ylabel('y (mm)'); os.makedirs('img',exist_ok=True); fig.savefig('img/gasket.png',dpi=130,bbox_inches='tight')
