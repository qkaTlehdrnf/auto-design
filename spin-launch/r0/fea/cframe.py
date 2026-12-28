"""트랙 C형 리브 1 m 구간. 콘크리트가 아니라 강 리브(S690QL). -X쪽 z면이 암반에 고정, +X쪽은 열림. 상하 대칭 절반, 리브 두께 방향 대칭 절반."""
import cadquery as cq, numpy as np, json, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from loads import run
from common import *
W='/home/user/w/fea/'
P=dict(t=60.,D=420.,B=520.,xb=-700.,Dt=170.,tp=20.,h=25.,s=1.08,n=2)
def solve(p,tag):
    # 케이블 중심 x=-550,+210, z=860. 위 팔: z 915.. , 뒤 기둥: x xb-B..xb
    ti=30.; z0=905+ti; X=[-550,210]; hb=p['t']/2; half=500./p['n']
    xb=p['xb']; xo=xb-p['B']; xe=210+45+60
    arm=[(xo,0),(xb,0),(xb,z0-160),(xb+160,z0),(xe,z0),(xe,z0+p['Dt']),(xb+200,z0+p['D']),(xo,z0+p['D'])]
    r=cq.Workplane('XZ').polyline(arm).close().extrude(-hb)
    r=r.edges('|Y').edges(cq.selectors.BoxSelector((xb-5,-5,z0-165),(xb+165,hb+5,z0+5))).fillet(120)
    # 케이블을 따라가는 연속 케이스(안쪽이 열린 홈) + 리브 위 플랜지
    bx=lambda x0,x1,a,b,y1: cq.Workplane('XY').box(x1-x0,y1,b-a,centered=False).translate((x0,0,a))
    for x in X: r=r.union(bx(x-45-ti,x+45+ti,815-ti,z0,half).cut(bx(x-45,x+45,815,905,half)))
    r=r.union(bx(xb,xe,z0,z0+p['tp'],half))
    for x in X:                      # 케이스 옆판을 플랜지에 넓게 잇는 보강
        r=r.union(cq.Workplane('XZ').polyline([(x+45+ti-1,z0+1),(x+45+ti-1,792),(x+45+ti+4,792),(min(x+45+ti+110,xe),z0+1)]).close().extrude(-hb))
        r=r.union(cq.Workplane('XZ').polyline([(x-45-ti+1,z0+1),(x-45-ti+1,792),(x-45-ti-4,792),(x-45-ti-110 if x>0 else xb+30,z0+1)]).close().extrude(-hb))
    co=[bx(x-45,x+45,815,905,half) for x in X]
    step=W+tag+'.step'; cq.exporters.export(cq.Workplane(obj=cq.Compound.makeCompound([s for w in [r]+co for s in w.solids().vals()])),step)
    nodes,el,vol,cen=mesh_step(step,p['h'],None)
    c=[(abs(cen[:,2]-860)<45)&(abs(cen[:,0]-x)<45) for x in X]; st=~(c[0]|c[1])
    o=run(); f=[o[('track',-1,1)]*p['s'],o[('track',1,1)]*p['s']]; rc=8e-9
    acc=lambda f:(f[0]/1e3/8100/rc,f[1]/1e3/8100/rc)
    acs=[('C0',c[0],rc,acc(f[0])),('C1',c[1],rc,acc(f[1])),('ST',st,7.85e-9,(0.,-9810.))]
    e=.01; n=nodes; bc={2:np.where((abs(n[:,1])<e)|(abs(n[:,1]-half)<e))[0],3:np.where(abs(n[:,2])<e)[0],1:np.where(abs(n[:,0]-xo)<e)[0]}
    r_=ccx(W+tag,nodes,el,acs,{'ST':(206000.,.3),'C0':(100000.,.3),'C1':(100000.,.3)},[],0.,bc)
    vm=r_['vm']; i=np.argsort(-vm*st)[:5]; u=r_['u']; cu=[u[np.where((abs(n[:,2]-860)<30)&(abs(n[:,0]-x)<30))[0]].mean(0) for x in X]
    res=dict(tag=tag,p=p,nodes=len(nodes),elems=len(el),Fx_MN_per_m=(f[0][0]+f[1][0])/1e6*2,Rx_expected=(f[0][0]+f[1][0])/1e3*half,Rx=r_['Rx'],vm_max=vm[st].max(),vm_999=wq(vm[st],vol[st],.999),vm_99=wq(vm[st],vol[st],.99),umax=r_['umax'],cable_disp=np.round(cu,2).tolist(),mass_kg_per_m=vol[st].sum()*2*1000/half*7.85e-6,coil_vm99=wq(vm[~st],vol[~st],.99),hot=[(np.round(cen[k]).tolist(),float(vm[k])) for k in i])
    np.savez(W+tag+'.npz',nodes=nodes,el=el,vmn=r_['vmn'],u=u,ti=st)
    json.dump(res,open(W+tag+'.json','w'),indent=1,default=float); return res
if __name__=='__main__':
    q=dict(P); q.update(json.loads(sys.argv[1]) if len(sys.argv)>1 else {}); r=solve(q,sys.argv[2] if len(sys.argv)>2 else 'cf')
    for k,v in r.items(): print(k,v if not isinstance(v,float) else round(v,2))
