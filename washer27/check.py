"""정적 간섭 + 매달린 묶음 흔들림 간섭 + 도는 부품 최소 거리 + 나사 물림. 부품 쌍을 4개 프로세스로."""
import cadquery as cq,json,itertools,os,math
from multiprocessing import Pool
H0=os.path.dirname(os.path.abspath(__file__)); J=json.load(open(H0+'/cad/parts.json')); SC=json.load(open(H0+'/cad/screws.json')); S={}
GR={**{k:v['g'] for k,v in J.items()},**{s['name']:s['g'] for s in SC}}; SCD={s['name']:s for s in SC}
V=cq.Vector
def L(n):
    if n not in S: S[n]=cq.importers.importStep(f'{H0}/cad/parts/{n}.step').val()
    return S[n]
def bb(s,d=(0,0,0)): b=s.BoundingBox(); return (b.xmin+d[0],b.xmax+d[0],b.ymin+d[1],b.ymax+d[1],b.zmin+d[2],b.zmax+d[2])
def hit(a,b,g=0): return all(a[i]-g<b[i+1] and b[i]-g<a[i+1] for i in (0,2,4))
def vol(a,b,d=(0,0,0)):
    A=L(a); B=L(b).translate(V(*d)) if any(d) else L(b)
    if not hit(bb(A),bb(B)): return 0
    try: r=A.intersect(B); return r.Volume() if r and r.Solids() else 0
    except Exception: return -1
def stat(p):
    a,b=p
    for s,o in ((a,b),(b,a)):
        if s in SCD and (SCD[s]['into']==o): return p,0       # 나사산 겹침은 물림에서 셈
    return p,vol(*p)
# 흔들림: 동역학의 극값 순간 자세 (강체 이동 + 회전, 원점 기준) + 빈 상태. 비슷한 자세는 합침
import numpy as np
def poses():
    R=json.load(open(H0+'/calc/dyn.json')); P=[np.array(p) for k,r in R.items() for p in r['poses']]
    P.append(np.array([0,0,-40.,0,0,0]))   # 물이 가득 찬 수조: 스프링만이면 -52, 댐퍼 멈춤이 -40 에서 받음
    X=np.array(P)*np.array([1,1,1,500,500,500]); sel=[int(np.abs(X).sum(1).argmax())]
    while len(sel)<NP:
        d=np.min([np.linalg.norm(X-X[s],axis=1) for s in sel],axis=0); sel.append(int(d.argmax()))
        if d.max()<2: break
    return [P[s].tolist() for s in sel]
NP=16
def place(s,q):
    th=np.array(q[3:]); a=np.linalg.norm(th)
    if a>1e-9: s=s.rotate(V(0,0,0),V(*(th/a)),math.degrees(a))
    return s.translate(V(*q[:3]))
def mov(p):
    m,F,Q=p; w=[]
    for q in Q:
        B=place(L(m),q); bB=bb(B)
        for f in F:
            if not hit(bb(L(f)),bB): continue
            try: r=L(f).intersect(B); v=r.Volume() if r and r.Solids() else 0
            except Exception: v=-1
            if v>1 or v<0: w.append((f,[round(x,1) for x in q[:3]],round(v)))
    return m,w
def dist(p):
    a,b=p; 
    if not hit(bb(L(a)),bb(L(b)),15): return p,99
    return p,L(a).distance(L(b))
def thread(s):
    """나사 축 둘레 (지름 0.9d) 가 상대 부품 속에 잠긴 길이"""
    q=SCD[s]; p,a=V(*q['p']),V(*q['ax']); r=q['d']*.5
    ring=cq.Solid.makeCylinder(r,q['L'],p,a).cut(cq.Solid.makeCylinder(r*.97,q['L'],p,a)); i=ring.intersect(L(q['into']))
    return s,i.Volume()/(ring.Volume()/q['L']) if i.Solids() else 0
if __name__=='__main__':
    ns=list(GR); pairs=list(itertools.combinations(ns,2))
    F=[n for n in ns if GR[n] in 'FDW']; M=[n for n in ns if GR[n] in 'M' or n in('pulley','scr_pulley')]
    R=[n for n in ns if GR[n]=='R']; NR=[n for n in ns if GR[n]=='M' and n not in('bearing_front','bearing_rear','shaft_seal','belt')]
    with Pool(4) as po:
        r=[x for x in po.imap_unordered(stat,pairs,64) if x[1]>1 or x[1]<0]
        Q=poses(); q=[x for x in po.imap_unordered(mov,[(m,F,Q) for m in M],1) if x[1]]
        ds=sorted([x for x in po.imap_unordered(dist,[(a,b) for a in R for b in NR],8) if x[1]<6],key=lambda x:x[1])
        th=dict(po.imap_unordered(thread,list(SCD),4))
    print('정적 간섭',len(r)); [print(' ',a,round(v)) for a,v in sorted(r,key=lambda x:-x[1])]
    print('흔들림 간섭',len(q),'자세',len(Q)); [print(' ',a,sorted({(x[0],max(y[2] for y in v if y[0]==x[0])) for x in v})) for a,v in q]
    print('도는 부품 거리 <6'); [print(' ',a,round(v,2)) for a,v in ds]
    bad=[(s,round(v,1),round(v/SCD[s]['d'],2)) for s,v in sorted(th.items()) if v/SCD[s]['d']<(1.0 if 'ST4.2' not in SCD[s]['spec'] and 'M4x8' not in SCD[s]['spec'] else 99)]
    print('물림 1d 미만 (판금 나사 빼고)',bad); print('물림 대표',{k:round(th[k],1) for k in list(th)[:60:6]})
    json.dump(dict(static=[[*a,v] for a,v in r],moving=q,poses=Q,rot=[[*a,v] for a,v in ds],thread=th),open(H0+'/cad/check.json','w'),ensure_ascii=False,indent=1)
