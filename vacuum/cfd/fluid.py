"""유체 영역 만들기: python3 fluid.py sep|fan 출력폴더  -> constant/triSurface/*.stl (구역 이름: inlet outlet wall rot)"""
import sys, os, math, numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cad'))
import build_cad as b, cadquery as cq
def write(solid,f,cls,tol=.03,ang=.12):
    vs,ts=solid.tessellate(tol,ang); v=np.array([p.toTuple() for p in vs]); g={}
    for t in ts:
        p=v[list(t)]; n=np.cross(p[1]-p[0],p[2]-p[0]); L=np.linalg.norm(n)
        if L<1e-12: continue
        g.setdefault(cls(p.mean(0),n/L),[]).append((n/L,p*1e-3))
    with open(f,'w') as o:
        for k,T in g.items():
            o.write(f'solid {k}\n'); 
            for n,p in T: o.write('facet normal %g %g %g\nouter loop\n'%tuple(n)+''.join('vertex %.8g %.8g %.8g\n'%tuple(q) for q in p)+'endloop\nendfacet\n')
            o.write(f'endsolid {k}\n')
    print(f,{k:len(T) for k,T in g.items()},'부피 cm3',round(solid.Volume()/1e3,1),'덩이',len(solid.Solids()))
def big(s):
    w=max(s.Solids(),key=lambda q:q.Volume()); return w
if __name__=='__main__':
    kind,out=sys.argv[1:3]; d=out+'/constant/triSurface'; os.makedirs(d,exist_ok=True); W=lambda n:cq.Workplane(obj=b.P[n]['s'])
    if kind=='sep':
        e=b.cyl(b.RI,-90.5,104.0).union(b.duct(0)).union(b.cylx(15.0,b.NX-3,b.NX+60,0,b.ZW))
        for n in ('head','shroud_core','tip_seal','cone_pack',*[f'vf_plug_{i}' for i in range(b.NC)],'plug_seals','vf_plate','cone_seal','chassis','tube_seal','flap','cup'): e=e.cut(W(n)) if n not in('cup','head') else e
        e=e.cut(b.ring(b.RI+.5,38.3,47.5,50)).cut(b.ring(53.2,16.7,-91,-90.4))
        for n in ('filter_drawer',): pass
        s=big(e.val()); x1=b.NX+60
        write(s,d+'/fluid.stl',lambda c,n:'inlet' if c[0]>x1-.05 else('outlet' if c[2]>103.95 and math.hypot(c[0],c[1])<43.6 else 'wall'))
    else:
        F=b.FAN; z0=F['z0']; n=30; sh=[b.shr_curve(i/n) for i in range(n+1)]; hz=F['hub_h']; zt=z0+hz+1.7
        pts=[(0,z0-22),(F['D1s']/2,z0-22)]+[(r,z+z0) for r,z in sh]+[(24.6,z0+hz-F['b2']),(24.6,zt+30),(20.6,zt+30),(20.6,z0+hz+.0),(0,z0+hz+.0)]
        e=b.rev(pts); nose=b.rev([(0,z0-5)]+[(5*math.sin(a),z0-5*math.cos(a)) for a in np.linspace(.1,math.pi/2,9)]+[(b.hub_curve(i/n)[0],b.hub_curve(i/n)[1]+z0) for i in range(1,n+1)]+[(20,z0+hz+.5),(0,z0+hz+.5)])
        e=e.cut(nose); _,bl=b.impeller()
        # 날개는 덮개까지 늘림 (끝 틈 0.25 는 풀지 않음 -> 보정)
        for i in range(F['Z']): e=e.cut(bl.rotate((0,0,0),(0,0,1),360/F['Z']*i))
        for i in range(b.DIF['Z']): e=e.cut(b.vane(zt).rotate((0,0,0),(0,0,1),360/b.DIF['Z']*i))
        s=big(e.val())
        def cls(c,n):
            r=math.hypot(c[0],c[1]); z=c[2]
            if z<z0-21.95: return 'inlet'
            if z>zt+29.95: return 'outlet'
            hubby = z<=z0+hz+.05 and z>z0-5.2 and r<20.05
            if hubby:
                # 덮개(고정) 면은 덮개 곡선 가까이
                ds=min(math.hypot(r-a,z-z0-q) for a,q in sh)
                if ds>.06: return 'rot'
            return 'wall'
        write(s,d+'/fluid.stl',cls,tol=.015,ang=.1)
