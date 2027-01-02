import trimesh,os,numpy as np,matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from shapely.geometry import Polygon
import glob
ko=[f.name for f in fm.fontManager.ttflist if any(k in f.name for k in("Nanum","Noto Sans CJK","Noto Sans KR"))]
fm.fontManager.addfont("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"); plt.rcParams["font.family"]="WenQuanYi Zen Hei"
H=os.path.dirname(os.path.abspath(__file__)); B=H+"/parts/"; D=H+"/../out/parts/"
C={"lint_housing":"#b9bec6","mesh_belt":"#1f6fd1","roller_idle":"#e8a33d","roller_drive":"#e8a33d","belt_cage":"#7f8894","peel_blade":"#d13b3b","lint_bin":"#3fa66b","bin_seal":"#333333","felt_top":"#111","felt_bottom":"#111","cage_seal":"#111","bin_window":"#9fd4f5","bin_hall":"#d6336c","idler_magnet":"#d6336c","bin_magnet":"#d6336c","drive_gear":"#c77f1a","drive_motor":"#8a5fc2","hp_module_upper":"#d9dde3"}
OLD=["lint_hall_sensor","front_panel","front_bulkhead","front_lip_ring","drum_front_ring","door_bowl"]
def sec(a,o,n,u,v):
    for k,p in [(k,D) for k in OLD]+[(k,B) for k in C]:
        m=trimesh.load(p+k+".stl"); s=m.section(plane_origin=o,plane_normal=n)
        if s is None: continue
        q=None
        for e in s.discrete:
            if len(e)<4: continue
            g=Polygon(e[:,[u,v]]).buffer(0); q=g if q is None else q.symmetric_difference(g)
        if q is None: continue
        for g in getattr(q,"geoms",[q]):
            if g.is_empty or g.geom_type!="Polygon": continue
            from matplotlib.path import Path; from matplotlib.patches import PathPatch
            vs=[];cs=[]
            for r in [g.exterior,*g.interiors]:
                c=np.array(r.coords); vs+=c.tolist(); cs+=[Path.MOVETO]+[Path.LINETO]*(len(c)-2)+[Path.CLOSEPOLY]
            a.add_patch(PathPatch(Path(vs,cs),fc=C.get(k,"#e6e6e6"),ec="#555",lw=.4))
fig,ax=plt.subplots(2,1,figsize=(13,11),gridspec_kw=dict(height_ratios=[1,1.35]))
a=ax[0]; sec(a,[0,0,295],[0,0,1],0,1); a.set_xlim(130,500); a.set_ylim(104,-6)
def T(a,t,xy,p,c="#111"): a.annotate(t,xy,p,fontsize=11,color=c,ha="center",arrowprops=dict(arrowstyle="-",color=c,lw=.8))
a.text(300,101,"드럼 쪽 (보풀이 실린 바람이 들어옴)",ha="center",fontsize=11); a.text(300,2.2+2,"앞판 (사용자 쪽)",ha="center",fontsize=10,va="top")
T(a,"도는 망 (뒤 줄이 보풀을 받음)",(260,79),(300,66),"#1f4f9a"); T(a,"보풀 통 0.50 L",(300,38),(300,24),"#1e7345")
T(a,"떼는 날",(424,43),(400,55),"#a11"); T(a,"모터\n(바람길 밖)",(466,38),(485,20),"#5c3a91")
T(a,"통 센서",(155,35),(143,18),"#a3244f"); T(a,"망 도는지 보는\n센서 + 자석",(147,76),(200,60),"#a3244f")
a.annotate("",(200,86),(330,86),arrowprops=dict(arrowstyle="->",color="#1f6fd1",lw=2)); a.annotate("",(385,48.5),(250,48.5),arrowprops=dict(arrowstyle="->",color="#1f6fd1",lw=2))
a.set_title("위에서 본 단면 (z 295)",loc="left",fontsize=13)
b=ax[1]; sec(b,[310,0,0],[1,0,0],1,2); b.set_xlim(-15,125); b.set_ylim(245,362)
T(b,"보풀 통\n(위로 들어 문 입구로 꺼냄)",(20,300),(22,285),"#1e7345"); T(b,"도는 망",(79,300),(64,312),"#1f4f9a")
T(b,"펠트 실",(79,321.3),(100,345)); T(b,"바람이 아래\n증발기 쪽으로",(61,262),(61,280)); T(b,"기운 지붕",(73,337),(50,352)); T(b,"드럼 앞 테",(98,262),(110,275)); T(b,"입구 창",(88,315),(108,325))
b.set_title("옆에서 본 단면 (x 310, 가운데)",loc="left",fontsize=13)
for z in ax: z.set_aspect("equal"); z.set_xlabel("mm"); z.grid(alpha=.15)
plt.tight_layout(); plt.savefig(H+"/wiper_sections.png",dpi=95)
