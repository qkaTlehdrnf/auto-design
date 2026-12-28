# 인증 36절 도구 (compliance/reach) 와 같은 셈: 1 mm 칸, 곧은 막대 + 굽는 손가락 80 mm. 카세트 뺀 상태
import cadquery as cq,numpy as np,glob,os,trimesh,sys
from scipy import ndimage as nd
from skimage.graph import MCP_Geometric
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Lin,gp_Pnt,gp_Dir
P='/mnt/project-files/dryer24/hp10/out/parts/'; O='/root/mfg/check/hvcover/'; L=lambda p:cq.importers.importStep(p).val()
x0,x1,y0,y1,z0,z1=100,480,-12,60,22,250; sh=(x1-x0,y1-y0,z1-z0)
def vox(s):
    o=np.zeros(sh,bool); b=s.BoundingBox(); I=IntCurvesFace_ShapeIntersector(); I.Load(s.wrapped,1e-4)
    for i in range(max(0,int(b.xmin-x0)),min(sh[0],int(b.xmax-x0)+1)):
        for k in range(max(0,int(b.zmin-z0)),min(sh[2],int(b.zmax-z0)+1)):
            I.Perform(gp_Lin(gp_Pnt(x0+i+.503,-900,z0+k+.497),gp_Dir(0,1,0)),0,2500); u=[]
            for v in sorted(I.Pnt(q).Y() for q in range(1,I.NbPnt()+1)):
                if not u or v-u[-1]>1e-3: u.append(v)
            for a,c in zip(u[::2],u[1::2]):
                ja,jc=max(0,int(np.ceil(a-y0-.5))),min(sh[1],int(np.floor(c-y0-.5))+1)
                if jc>ja: o[i,ja:jc,k]=True
    return o
base=np.zeros(sh,bool); T={}
for f in sorted(glob.glob(P+'*.stl')):
    n=os.path.basename(f)[:-4]; b=trimesh.load(f).bounds
    if n in('plinth_filter_cassette','plinth_sponge','plinth_cassette_seal') or b[1][0]<x0 or b[0][0]>x1 or b[1][1]<y0 or b[0][1]>y1 or b[1][2]<z0 or b[0][2]>z1: continue
    try: s=L(P+n+'.step')
    except Exception: print('뺌',n[-30:]); continue
    if n in('harness_drive','hp_module_lower','harness_drive_cover'): T[n]=vox(s)
    else: base|=vox(s)
hv=T['harness_drive']; dh=nd.distance_transform_edt(~hv); hp=np.argwhere(hv&~nd.binary_erosion(hv))[::10]
new=base|vox(L(O+'hp_module_lower_front3.step'))|vox(L(O+'harness_drive_cover_low.step'))
np.savez_compressed('/tmp/hv.npz',a=base|T['hp_module_lower']|T['harness_drive_cover'],b=new,hv=hv)
for nm,o in(('지금',base|T['hp_module_lower']|T['harness_drive_cover']),('모듈 벽 y3 + 낮은 덮개',new)):
    dist=nd.distance_transform_edt(~o)
    for d in(5.6,8.6,12.):
        G=np.array([(x-x0-.5,-6-y0,q-z0-.5) for x in np.arange(159+d/2,441-d/2+.1,5) for q in np.arange(43+d/2,244-d/2+.1,5)]); best=1e9;cnt=0
        for q in hp:
            v=q-G; l=np.linalg.norm(v,axis=1); ok=l<112
            if not ok.any(): continue
            g,LL=G[ok],l[ok]; I=np.clip(np.rint(g[:,None]+(v[ok]/LL[:,None])[:,None]*np.arange(112)[None,:,None]).astype(int),0,np.array(sh)-1)
            bad=dist[I[...,0],I[...,1],I[...,2]]<d/2-.5; stop=np.where(bad.any(1),bad.argmax(1),999); r=np.maximum(LL-d/2-np.minimum(stop,LL),0).min(); cnt+=r<=.5; best=min(best,r)
        free=dist>=d/2-.5; st=[p for p in(tuple(np.rint((x-x0,-3-y0,q-z0)).astype(int)) for x in np.arange(159+d/2,441-d/2,3) for q in np.arange(43+d/2,244-d/2,3)) if free[p]]
        c,_=MCP_Geometric(np.where(free,1.,-1),fully_connected=True).find_costs(st)
        for Lm in(80,110):
            m=np.where(c<=Lm,dh,1e9); a=np.unravel_index(m.argmin(),sh); print(nm,'Ø',d,'곧은 막대 닿는 점',int(cnt),'/',len(hp),'틈',round(float(best),1),'| 굽힘',Lm,'틈',round(float(m.min()-d/2),1),(np.array(a)+[x0,y0,z0]).tolist(),flush=True)
