"""인증 223절: 앞 아래 구멍에서 고압선까지, 1 mm 칸. A 모듈이 달린 제품 (필터 카세트·덮개만 뺌), B 모듈을 뺀 제품 + 막이 판·돌림쇠 아홉
시험봉: 공 (반지름 5.9 / 2.7) 이 지나갈 수 있는 빈 칸만 이어서 감 (관절 있는 봉보다 더 잘 들어가는 쪽)"""
import numpy as np,json,sys,os,cadquery as cq
from concurrent.futures import ProcessPoolExecutor
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Lin,gp_Pnt,gp_Dir
D='/mnt/project-files/dryer24/hp10/out/parts/';PL='/mnt/project-files/dryer24/design/step_d2_hp10/'
x0,x1,y0,y1,z0,z1=110,600,-34,110,18,272;N=(x1-x0,y1-y0,z1-z0)
OFF={'kick_flap','flap_magnet_1','flap_magnet_2','plinth_filter_cassette','plinth_sponge','plinth_cassette_seal','filter2_lip_front','filter2_lip_rear'}
def one(n):
    f=(PL if n.startswith('module_out') else D)+n+'.step'
    if not os.path.exists(f):return n,None
    s=cq.importers.importStep(f).val();b=s.BoundingBox()
    if b.xmax<x0 or b.xmin>x1 or b.ymax<y0 or b.ymin>y1 or b.zmax<z0 or b.zmin>z1:return n,None
    o=np.zeros(N,bool);I=IntCurvesFace_ShapeIntersector();I.Load(s.wrapped,1e-4)
    for i in range(max(0,int(b.xmin-x0)),min(N[0],int(b.xmax-x0)+1)):
        for k in range(max(0,int(b.zmin-z0)),min(N[2],int(b.zmax-z0)+1)):
            I.Perform(gp_Lin(gp_Pnt(x0+i+.503,-900,z0+k+.497),gp_Dir(0,1,0)),0,2500)
            u=[]
            for v in sorted(I.Pnt(q).Y()-0 for q in range(1,I.NbPnt()+1)):
                if not u or v-u[-1]>1e-3:u.append(v)
            for a,c in zip(u[::2],u[1::2]):
                ja,jc=max(0,int(np.ceil(a-y0-.5))),min(N[1],int(np.floor(c-y0-.5))+1)
                if jc<=ja and c-a>.3:ja=max(0,min(N[1]-1,int((a+c)/2-y0)));jc=ja+1   # 얇은 판도 한 칸은 채움
                if jc>ja:o[i,ja:jc,k]=True
    return n,(np.packbits(o),round(float(s.Volume())))
if __name__=='__main__':
    P=json.load(open('/mnt/project-files/dryer24/hp10/out/parts.json'));P=list(P) if isinstance(P,dict) else [q['name'] for q in P]
    P=[p for p in P if p not in OFF]+['module_out_plate','module_out_toggles'];R={}
    with ProcessPoolExecutor(int(sys.argv[1])) as e:
        for n,r in e.map(one,P):
            if r is not None:R[n]=np.unpackbits(r[0],count=N[0]*N[1]*N[2]).reshape(N).astype(bool)
    np.savez_compressed('/tmp/v223.npz',**R);print(len(R),sorted((k,int(v.sum())) for k,v in R.items()))
