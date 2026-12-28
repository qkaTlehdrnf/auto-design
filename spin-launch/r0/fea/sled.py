"""썰매 반복 구간(리브 반 피치, 상하 대칭)과 끝단 모델 3D 해석. 단위 mm, N, MPa, t(톤), s.  python3 sled.py '{"h":12}' tag"""
import cadquery as cq, gmsh, numpy as np, json, sys, subprocess, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from loads import run
from common import *
W='/home/user/w/fea/'
P=dict(solver='SPOOLES',ts=4.,tb=4.,tt=2.5,tw=3.,tl=3.4,ti=2.5,tr=8.,pitch=180.,wL=45.,wR=105.,xc=75.,zc=480.,hp=0.,hm=50.,sx=-120.,sz=484.,sl=150.,sh=60.,gx=85.,hs=15.,rc=10.,Fy=0.5e6,s_end=1.08,h=12.,end=0,Mv=5.,Lc=6400.,g=4410e3)
def geom(p):
    R=405.; Ro=R+p['ts']; zb=575-p['tb']; xo=425.
    L=p['pitch']/2 if not p['end'] else p['end']*p['pitch']+30
    def bx(x0,x1,z0,z1,y0=0.,y1=None): 
        y1=L if y1 is None else y1; return cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
    half=bx(-2000,2000,0,2000,-10,L+10)
    # 띠: 바깥쪽(+X) 반원 + 안쪽(-X) 얇은 띠
    cyl=lambda r,y0,y1: cq.Workplane('XZ').circle(r).extrude(-(y1-y0)).translate((0,y0,0))
    sp=cyl(Ro,0,L).cut(cyl(R,-5,L+5)).intersect(bx(0,2000,0,2000,-10,L+10))
    sn=cyl(R+p['tl'],0,L).cut(cyl(R,-5,L+5)).intersect(bx(-2000,0,0,2000,-10,L+10))
    ti=sp.union(sn)
    # 리브
    ys=[0.] if not p['end'] else [i*p['pitch'] for i in range(p['end']+1)]
    xr=R+p['ts']+p['wR']; xl=R+p['tl']+p['wL']; X=xo+p['tw']
    poly=[(xr,0),(xr,150),(X+p['xc'],p['zc']),(X,zb+1),(-X,zb+1),(-X,420),(-xl,150),(-xl,0)]
    for i,y in enumerate(ys):
        y0=y-p['tr']/2 if i else 0.; y1=y+p['tr']/2
        rb=cq.Workplane('XZ').polyline(poly).close().extrude(-(y1-y0)).translate((0,y0,0)).cut(cyl(R+2,y0-1,y1+1))
        for sx,r_ in((-1,p['hm']),(1,p['hp'])):
            if r_>0: rb=rb.cut(cq.Workplane('XZ').center(sx*345,470).circle(r_).extrude(-(y1-y0+2)).translate((0,y0-1,0)))
        rb=rb.cut(cq.Workplane('XZ').center(p['sx'],p['sz']).slot2D(p['sl'],p['sh']).extrude(-(y1-y0+2)).translate((0,y0-1,0)))
        G=p['gx']     # 자석 상자 옆 보강판 (바깥, 안쪽)
        for sx in(-1,1):
            a=sx*(X-1); b=sx*(X+max(G,p['xc'] if sx>0 else G)); c=sx*(X+8)
            g_=cq.Workplane('XZ').polyline([(a,zb-60),(b,zb-60) if sx>0 else (a,zb-61),(b,zb),(c,665),(a,665)]).close().extrude(-(y1-y0)).translate((0,y0,0)) if G>0 else None
            if g_: rb=rb.union(g_)
        if G>0:
            a=335-p['ti']+1; hh=575+p['hs']      # 도체 사이 바닥판 위 낮은 리브, 양 끝에서 높아짐
            rb=rb.union(cq.Workplane('XZ').polyline([(-a,574),(a,574),(a,665),(a-12,665),(a-G,hh),(-a+G,hh),(-a+12,665),(-a,665)]).close().extrude(-(y1-y0)).edges('|Y').edges(cq.selectors.BoxSelector((-a+G-3,-1e3,hh-3),(a-G+3,1e3,hh+3))).fillet(60).translate((0,y0,0)))
        ti=ti.union(rb)
    # 자석 상자
    ti=ti.union(bx(-X,X,zb,575)).union(bx(-X,X,665,665+p['tt']))
    for s in(-1,1):
        a,b=sorted((s*xo,s*X)); ti=ti.union(bx(a,b,zb,665+p['tt']))
        a,b=sorted((s*335,s*(335-p['ti']))); ti=ti.union(bx(a,b,575,665))
    co=[bx(-425,-335,575,665),bx(335,425,575,665)]
    rc=p['rc']; y1=L if not p['end'] else L-30
    if p['end']: ti=ti.union(bx(-X,X,zb,665+p['tt'],L-30,L))          # 끝판 30 mm
    co=[bx(-425,-335,575,665,0,y1),bx(335,425,575,665,0,y1)]
    if rc>0: co=[c.edges('|Y').fillet(rc) for c in co]
    if p['end']:
        e=bx(-336,336,575,665,L-120,L-30); 
        if rc>0: e=e.edges('|X').fillet(rc)
        co.append(e.cut(co[0]).cut(co[1]))
        for sx in(-1,1):
            a,b=sorted((sx*336,sx*220)); ti=ti.union(bx(a,b,575,665,L-160,L-30).cut(bx(a-1,b+1,576,664,L-159.,L-30.) if False else bx(-219,219,575,665,L-160,L-30)))   # 모서리 채움
    for x0 in(-425,335): ti=ti.union(bx(x0,x0+90,575,665,0,y1))
    for c in co: ti=ti.cut(c)
    return ti,co,L
def solve(p,tag):
    ti,co,L=geom(p); step=W+tag+'.step'
    cq.exporters.export(cq.Workplane(obj=cq.Compound.makeCompound([s for w in [ti]+co for s in w.solids().vals()])),step)
    mesh=mesh_step(step,p['h'],[(-380,620),(380,620)],p.get('hf'))
    nodes,el,vol,cen=mesh
    # 재료 구분: 도체는 90x90 자리에 있는 요소
    iny=np.ones(len(el),bool)
    c0=(abs(cen[:,2]-620)<45)&(abs(cen[:,0]+380)<45); c1=(abs(cen[:,2]-620)<45)&(abs(cen[:,0]-380)<45); c2=np.zeros_like(c0)
    if p['end']:
        c0&=cen[:,1]<L-30; c1&=cen[:,1]<L-30; c2=(abs(cen[:,2]-620)<45)&(abs(cen[:,0])<335)&(cen[:,1]>L-120)&(cen[:,1]<L-30)
    rc=p['rc']
    if rc>0:
        qx=np.maximum(abs(abs(cen[:,0])-380)-45+rc,0); qz=np.maximum(abs(cen[:,2]-620)-45+rc,0); k=np.hypot(qx,qz)<rc; c0&=k; c1&=k
        qy=np.maximum(abs(cen[:,1]-(L-75))-45+rc,0); c2&=np.hypot(qy,qz)<rc if p['end'] else True
    tiE=~(c0|c1|c2)
    o=run(); fm=[o[('sled',-1,1)],o[('sled',1,1)]]           # N/m, 위쪽 두 도체
    rhoT,rhoC=4.43e-9,8.0e-9; g=p['g']; A=8100.
    # 발사체 압력: 원통 접촉 길이로 나눈 균일 압력
    pr=p['Mv']*1e3*g/1e3/p['Lc']/(2*405.)
    faces=pick_faces(nodes,el,tiE,lambda q:(abs(np.hypot(q[...,0],q[...,2])-405)<.3).all(-1)&(q[...,0]>-.3).all(-1))
    Fv=pr*405*L                      # 위쪽 절반이 받는 +X 힘
    m=dict(ti=vol[tiE].sum()*rhoT,c=(vol[c0|c1|c2]).sum()*rhoC)
    Fin=(m['ti']+m['c'])*g; Lm=vol[c0].sum()/A
    s=(Fv+Fin)/(-(fm[0][0]+fm[1][0])/1e3*Lm)
    if p['end']: s=p['s_end']        # 끝단: 안쪽 구간과 같은 자석 전류, 모자란 힘은 y=0 단면의 전단으로
    acc=lambda f,extra=0: ((f[0]/1e3*s/A/rhoC)+g, f[1]/1e3*s/A/rhoC)
    acs=[('C0',c0,rhoC,acc(fm[0])),('C1',c1,rhoC,acc(fm[1])),('C2',c2,rhoC,(g,0.,p['Fy']/8100./670./rhoC)),('TI',tiE,rhoT,(g,0.))]
    n=nodes; eps=.01
    bc={2:np.where(abs(n[:,1])<eps)[0],3:np.where(abs(n[:,2])<eps)[0]}
    y2=np.where(abs(n[:,1]-L)<eps)[0]
    if not p['end']: bc[2]=np.r_[bc[2],y2]
    xr=np.where((abs(n[:,2])<eps)&(n[:,0]>0))[0]; bc[1]=xr[[np.argmin(abs(n[xr,1])+1e-3*n[xr,0])]]
    print('nodes',len(nodes),'elems',len(el),flush=True)
    if p['end']: bc[1]=np.where((abs(n[:,1])<eps)&(n[:,2]>566))[0]
    r=ccx(W+tag,nodes,el,acs,{'TI':(114000.,.34),'C0':(100000.,.3),'C1':(100000.,.3),'C2':(100000.,.3)},faces,pr,bc,solver=p['solver'])
    vm=r['vm']; T=vm[tiE]; C=vm[~tiE]
    top=np.argsort(-vm*tiE)[:6]
    res=dict(tag=tag,p=p,nodes=len(nodes),elems=len(el),L=L,s_mag=s,It_MA=1.7*s,press_MPa=pr,mass_ti_kg_per_m=m['ti']*2e3/L*1e3,mass_c_kg_per_m=m['c']*2e3/L*1e3,
      Rx=r['Rx'],vm_ti_max=T.max(),vm_ti_999=wq(T,vol[tiE],.999),vm_ti_99=wq(T,vol[tiE],.99),vm_c_max=C.max(),vm_c_99=wq(C,vol[~tiE],.99),umax=r['umax'],hot=[(np.round(cen[i],0).tolist(),float(vm[i])) for i in top])
    for nm,zone in(('strap+X',(abs(np.hypot(cen[:,0],cen[:,2])-405-p['ts']/2)<p['ts']/2)&(cen[:,0]>0)&tiE),('strap-X',(np.hypot(cen[:,0],cen[:,2])<405+p['tl'])&(cen[:,0]<0)&tiE),('rib',(cen[:,2]<575-p['tb'])&(np.hypot(cen[:,0],cen[:,2])>413)&tiE),('tray',(cen[:,2]>575-p['tb'])&tiE)):
        res['z_'+nm]=[float(wq(vm[zone],vol[zone],.99)),float(vm[zone].max())]
    if p['end']:
        far=(cen[:,1]>60)&tiE; res.update(far_max=float(vm[far].max()),far_999=float(wq(vm[far],vol[far],.999)),far_99=float(wq(vm[far],vol[far],.99)),far_hot=np.round(cen[np.where(far)[0][np.argsort(-vm[far])[:4]]]).tolist())
    cut=r['cutT']; res['cut_T']=cut
    np.savez(W+tag+'.npz',nodes=nodes,el=el,vmn=r['vmn'],u=r['u'],ti=tiE)
    json.dump(res,open(W+tag+'.json','w'),indent=1,default=float); return res
if __name__=='__main__':
    q=dict(P); q.update(json.loads(sys.argv[1]) if len(sys.argv)>1 else {}); r=solve(q,sys.argv[2] if len(sys.argv)>2 else 'seg')
    for k,v in r.items():
        if k!='p': print(k,v if not isinstance(v,float) else round(v,3))
