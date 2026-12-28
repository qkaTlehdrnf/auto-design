"""위성 CAD (mm). python build.py -> parts/, STEP, GLB, 간섭/포락선 점검. 몸체축: X=태양, Z=지구"""
import cadquery as cq,sys,json,math,os
from cadquery import Vector as V, Location as L
sys.path.insert(0,'../calc'); import params as P
m=1000.; C=lambda r,g,b,a=1.:cq.Color(r,g,b,a)
box=lambda x,y,z,c:cq.Workplane('XY').box(x,y,z).translate(c)
def cyl(r,l,p,d,ri=0):
    w=cq.Workplane(cq.Plane(p,normal=d)).circle(r)
    if ri: w=w.circle(ri)
    return w.extrude(l)
R=1200.; X0=-7600.; X1=-300.
A,B_,K,D,G_,W,CU,BL=C(.78,.8,.83),C(.12,.13,.15),C(.85,.66,.25),C(.10,.16,.42),C(.93,.94,.95),C(.55,.58,.62),C(.72,.42,.2),C(.2,.45,.75)
def common():
    Q=[]; a=lambda n,s,c:Q.append((n,s,c))
    a('bus_cylinder',cyl(R+15,X1-X0,(X0,0,0),(1,0,0),R-15),K)
    a('adapter_cone',cq.Workplane('YZ',origin=(X1,0,0)).circle(R+15).workplane(offset=550).circle(1312).loft().cut(cq.Workplane('YZ',origin=(X1-1,0,0)).circle(R-25).workplane(offset=552).circle(1272).loft()),W)
    for i,(x,ri) in enumerate(((X1-40,350),(-1900,850),(-4900,850),(-6200,350),(X0+40,350))): a(f'deck_{i}',cyl(R-15,80,(x-40,0,0),(1,0,0),ri+(1 if ri==850 else 0)),W)
    v=cyl(850,3000,(-4900,0,0),(1,0,0),840)
    for x0,s in((-4900,-1),(-1900,1)):
        cap=cq.Workplane('XY').sphere(850).cut(cq.Workplane('XY').sphere(840)).intersect(box(850,1800,1800,(425,0,0)))
        g=cap.val().transformGeometry(cq.Matrix([[.35*s,0,0,x0],[0,1,0,0],[0,0,1,0]])); a('vessel_dome_'+('aft' if s<0 else 'fwd'),cq.Workplane(obj=g),A)
    a('compute_vessel',v,A)
    for x0,sx,nm in((-1941,-1,'fwd'),(-4859,1,'aft')):   # 압력용기 고리 -> 몸통 원뿔 지지대 (r4)
        fr_=lambda r0,r1:cq.Workplane(cq.Plane((x0,0,0),normal=(sx,0,0))).circle(r0).workplane(offset=559).circle(r1).loft()
        a('vessel_cone_'+nm,fr_(872,1184).cut(fr_(851.5,1163)),W)
    for sy in(1,-1): a(f'cradle_wall_{sy}',box(2250,20,1068,(-3400,sy*311,0)),A)   # 랙 발사 고정틀 (r4)
    a('cradle_back',box(2250,600,20,(-3400,0,-545)),A)
    for x0,sx in((-2274,1),(-4526,-1)):
        rc=lambda q,r,o=0:cq.Workplane(cq.Plane((x0+sx*o,0,0),xDir=(0,1,0),normal=(sx,0,0))).rect(642-q,1112-q).workplane(offset=250).circle(r).loft()
        a('cradle_ring_'+('fwd' if sx>0 else 'aft'),rc(0,838).cut(rc(60,808)),A)
    fr=box(2236,600,1068,(-3400,0,0)).cut(box(2160,540,1100,(-3400,0,0))); a('rack_frame',fr,B_)
    for i in range(27):
        sw=9<=i<18; a(f'{"nvswitch" if sw else "compute"}_tray_{i+1}',box(44,536,800,(-4380+i*75,0,0)),BL if sw else C(.25,.6,.35))
    for s in(1,-1): a(f'coolant_manifold_{s}',box(2150,60,60,(-3400,s*150,480)),CU)
    for i in range(4): a(f'dcdc_converter_{i+1}',box(320,400,300,(-1100,*(700*math.cos(math.radians(45+90*i)),700*math.sin(math.radians(45+90*i))))),C(.6,.2,.2))
    for i in range(4): a(f'battery_{i+1}',box(330,420,360,(-1430,*(850*math.cos(math.radians(90*i)),850*math.sin(math.radians(90*i))))).rotate((0,850*math.cos(math.radians(90*i)),850*math.sin(math.radians(90*i))),(1,850*math.cos(math.radians(90*i)),850*math.sin(math.radians(90*i))),90*i),C(.85,.75,.15))
    for i in range(2): a(f'nh3_pump_hx_{i+1}',box(480,420,420,(-5440,(-1)**i*700,0)),CU)
    for i in range(4): a(f'nh3_pump_{i+1}',box(200,200,200,(-5440,(1 if i<2 else -1)*700,(-1)**i*320)),W); a(f'water_pump_{i+1}',box(140,140,140,(-5440,(1 if i<2 else -1)*380,(-1)**i*300)),BL)
    for i in range(2): a(f'cold_loop_hx_{i+1}',box(260,300,160,(-5440,0,(-1)**i*130)),C(.35,.65,.8))   # r5 공기 냉각용 저온 회로
    for i in range(4): a(f'cold_loop_pump_{i+1}',box(110,110,110,(-5760,(1 if i<2 else -1)*330,(-1)**i*250)),C(.35,.65,.8))
    for i in range(2): a(f'nh3_bypass_valve_{i+1}',box(120,120,120,(-5760,(-1)**i*700,0)),C(.8,.3,.2))
    for i in range(2): a(f'propellant_tank_ep_{i+1}',cq.Workplane('XY').sphere(330).translate((-5550,0,(-1)**i*600)),G_)
    for i in range(4): a(f'reaction_wheel_{i+1}',cyl(190,130,(-6500,820*math.cos(math.radians(45+90*i)),820*math.sin(math.radians(45+90*i))),(-1,0,0)),W)
    for i in range(2): a(f'hydrazine_tank_{i+1}',cq.Workplane('XY').sphere(430).translate((-6900,(-1)**i*440,0)),G_)
    for i in range(4):
        t=math.radians(45+90*i); y,z=900*math.cos(t),900*math.sin(t)
        a(f'laser_terminal_{i+1}',box(120,320,320,(X0-60,y,z)).union(cyl(110,260,(X0-120,y,z),(-1,0,0))).union(cq.Workplane('XY').sphere(140).translate((X0-420,y,z))),B_)
        y,z=500*math.cos(t),500*math.sin(t); a(f'reentry_thruster_{i+1}',cq.Workplane(cq.Plane((X0,y,z),normal=(-1,0,0))).circle(30).workplane(offset=220).circle(75).loft(),C(.4,.35,.3))
    g,b=math.radians(P.EP_G),math.radians(P.EP_B); cg=V(-2960,0,0)
    for sz in(1,-1):            # 추력선이 무게중심을 지남. 분사 방향은 +Y(뒤쪽)
        d=V(-math.sin(g),math.cos(g)*math.cos(b),sz*math.cos(g)*math.sin(b)); r=1330/math.cos(g)
        t=V(0,-math.sin(b)*sz,math.cos(b)); 
        for i in(-1,1):
            p=cg+d*r+t*(170*i)
            a(f'hall_thruster_{sz}_{i}',cyl(130,90,p.toTuple(),d.toTuple()).union(cyl(110,70,(p+d*90).toTuple(),d.toTuple(),60)),C(.3,.3,.35))
    for s in(1,-1):             # 방열판 발사 고정 받침 27점 (r4). 헤더(x=-5.5, -2.5)에서 80 mm 비킴
        for i,xh in enumerate((200,800,1420,2200,3000,3800,4580,5200,5800)):
            for z in(-780,0,780):
                y0=math.sqrt(1217**2-max(0,abs(z)-30)**2)+1; a(f'radiator_holddown_{s}_{i+1}_{z}',box(60,1254-y0,60,(-7000+xh,s*(1254+y0)/2,z)),W)
    for x in(-600,X0+250):
        for i in range(4):
            t=math.radians(30+[0,120,180,300][i]); y,z=1255*math.cos(t),1255*math.sin(t)
            a(f'rcs_pod_{int(-x)}_{i+1}',box(120,80,80,(x,0,1255)).rotate((0,0,0),(1,0,0),-90+math.degrees(t)),C(.4,.35,.3))
    return Q
PW=2000.
HX=(-5500,-5220,-2500,-2780); CX=(-5770,-6040,-2230,-1960)   # 헤더 x: 주회로 두 루프, 저온 회로 두 루프 (뿌리 쪽 패널 2장만)
hdr=lambda i:[(x,24) for x in HX]+([(x,10) for x in CX] if i<2 else [])
def root_link(s,x,dep):
    """몸통과 첫 패널을 잇는 굳은 팔: 양 끝이 회전 이음. 축 A 고정, 접힘 B0 와 펼침 B1 이 A 에서 같은 거리"""
    A=(1215.,436.5); B=(1262.,1010.); D=(1590.,0.); xo=x+(55 if x<-4000 else -55); cx=lambda p,l,rr:cyl(rr,l,(x-l/2,s*p[0],p[1]),(1,0,0))
    th=math.atan2(D[1]-A[1],D[0]-A[0])-math.atan2(B[1]-A[1],B[0]-A[0]) if dep else 0.
    ro=lambda p:(A[0]+(p[0]-A[0])*math.cos(th)-(p[1]-A[1])*math.sin(th),A[1]+(p[0]-A[0])*math.sin(th)+(p[1]-A[1])*math.cos(th))
    def pipe(p,q,rr=16):
        L_=math.hypot(q[0]-p[0],q[1]-p[1]); return cyl(rr,L_,(xo,s*p[0],p[1]),(0,s*(q[0]-p[0])/L_,(q[1]-p[1])/L_))
    e_=(A[0],1010.); w=cx(A,160,22).union(pipe(ro(A),ro(e_))).union(cq.Workplane('XY').sphere(16).translate((xo,s*ro(e_)[0],ro(e_)[1]))).union(pipe(ro(e_),ro(B))).union(cx(ro(B),160,22))
    n=math.hypot(*A); return w.union(cyl(16,n-1217,(x,s*A[0]*1217/n,A[1]*1217/n),(0,s*A[0]/n,A[1]/n)))
def rad(dep):
    Q=[]; x0,x1=P.RD_X0*m,P.RD_X1*m; xc=(x0+x1)/2; h=x1-x0
    for s in(1,-1):
        for i in range(P.NPAN):
            if dep:
                y=s*(P.RD_Y0*m+PW*(i+.5)); p=box(h,PW-40,P.HC*m,(xc,y,0))
                for x,_ in hdr(i):   # 회전 이음 자리 홈
                    for q in(-1,1): p=p.cut(box(170,50,60,(x,y+q*(PW/2-20),0)))
                for x,rr in hdr(i): p=p.union(cyl(rr,PW-80,(x,y-(PW-80)/2,0),(0,1,0)))
            else:
                y=s*(1262+P.PITCH*m*i); p=box(h,P.HC*m,PW-40,(xc,y,0))
                for x,_ in hdr(i):
                    for q in(-1,1): p=p.cut(box(170,40,50,(x,y,q*(PW/2-20))))
                for x,rr in hdr(i): p=p.union(cyl(rr,PW-80,(x,y,-(PW-80)/2),(0,0,1)))
            if i<P.NPAN-1:                 # 경첩축 회전 이음 (바깥지름 60) + 앞 방호판 (r5). 경첩축은 패널 중심면에서 접는 간격의 절반만큼 떨어짐
                for x in HX+(CX if i==0 else ()):
                    e=1 if i%2 else -1; o=P.PITCH*m/2; t=P.HC*m/2+.5
                    if dep:   # 경첩축: y=이음매, z=e*o. 팔은 헤더 끝에서 축으로
                        e=-e; yj=s*(P.RD_Y0*m+PW*(i+1)); hz=cyl(30,160,(x-80,yj,e*o),(1,0,0))
                        for q,xo in((-1,-50*s),(1,50*s)): hz=hz.union(box(44,34,o+18,(x+xo,yj+q*22,e*(o+18)/2-e*9))).union(box(72,9,46,(x+xo*36/50,yj+q*34.5,0)))
                        yb=yj-100; bp=box(260,1,o+30-t,(x,yb,e*(t+(o+30-t)/2))).cut(cyl(25,20,(x,yb-10,0),(0,1,0)))
                    else:     # 접힘: 두 패널 사이 가운데, 모서리 바로 바깥
                        yc=s*(1262+P.PITCH*m*(i+.5)); zj=e*PW/2; hz=cyl(30,160,(x-80,yc,zj),(1,0,0))
                        for q,xo in((-1,-50),(1,50)): hz=hz.union(box(44,o+9,34,(x+xo,yc+q*s*(o+9)/2,zj-e*22))).union(box(72,46,9,(x+xo*36/50,yc+q*s*o,zj-e*34.5)))
                        q=1 if s>0 else -1; bh=P.PITCH*m-2*t-3; bp=box(260,bh,1,(x,yc,zj-e*100))
                        for q in(-1,1): bp=bp.cut(cyl(25,20,(x,yc+q*o,zj-e*100-10),(0,0,1)))
                    Q.append((f'joint_shield_{"P" if s>0 else "N"}{i+1}_{x}',bp,W))
                    Q.append((f'rotary_joint_{"P" if s>0 else "N"}{i+1}_{x}',hz,C(.8,.75,.5)))
            if dep and s<0 and i==P.NPAN-1: Q.append(('ram_edge_bumper',box(h,2,40,(xc,-(P.RD_Y0+P.RD_L)*m-40,0)),W))
            Q.append((f'radiator_panel_{"P" if s>0 else "N"}{i+1}',p,C(.96,.96,.97)))
        for x in HX+CX: Q.append(('root_link_%s_%d'%('P' if s>0 else 'N',x),root_link(s,x,dep),C(.8,.75,.5)))
        for x in(x0-90,x1+90):
            y0=s*1215
            Q.append((f'radiator_boom_{s}_{int(x)}',cyl(75,20385 if dep else 820,(x,y0,0),(0,s,0),73),W))
    return Q
def arr(dep):
    Q=[]; Lw=P.WG_L*m; Ww=P.WG_W*m; z0=P.WG_Z0*m
    for sz in(1,-1):
        for sy in(1,-1):
            n=f'{"E" if sz>0 else "Z"}{"P" if sy>0 else "N"}'; yc=sy*(P.WG_Y0*m+Ww/2)
            if dep:
                Q.append((f'array_canister_{n}',cyl(150,Ww,(0,yc-Ww/2,sz*(z0-200)),(0,1,0),142),W))
                Q.append((f'array_arm_{n}',box(260,140,220,(-190,sy*250,sz*(z0-235))).union(box(500,140,100,(-560,sy*250,sz*(1215+50)))).cut(cyl(150,Ww,(0,yc-Ww/2,sz*(z0-200)),(0,1,0))),W))
                nseg=12
                for i in range(nseg): Q.append((f'blanket_{n}_{i+1}',box(4,Ww-120,Lw/nseg-30,(0,yc,sz*(z0+Lw/nseg*(i+.5)))),D))
                for e in(-1,1): Q.append((f'array_boom_{n}_{e}',cyl(45,Lw,(-60,yc+e*(Ww/2-300),sz*z0),(0,0,sz),43.5),W))
                Q.append((f'array_tipbar_{n}',box(60,Ww,60,(-10,yc,sz*(z0+Lw+45))),W))
            else:
                Q.append((f'array_canister_{n}',cyl(190,Ww,(-500-Ww,sy*330,sz*1470),(1,0,0),182),D))
                Q.append((f'array_arm_{n}',box(160,140,260,(-420+0,sy*330,sz*1345)),W))
    return Q
def asm(dep):
    Q=common()+rad(dep)+arr(dep)+([] if dep else [('separation_ring',cyl(1330,60,(X1+551,0,0),(1,0,0),1250),W)]); A_=cq.Assembly(name='space_dc_'+('deployed' if dep else 'stowed'))
    for n,s,c in Q: A_.add(s,name=n,color=c)
    return Q,A_
if __name__=='__main__':
    from itertools import combinations
    os.makedirs('parts',exist_ok=True); rep={}
    for dep in(1,0):
        nm='deployed' if dep else 'stowed'; Q,A_=asm(dep); S=[(n,s.val() if s.size()==1 else cq.Compound.makeCompound(s.vals())) for n,s,_ in Q]
        bb=[s.BoundingBox() for _,s in S]; hits=[]
        for (i,(n,s)),(j,(n2,s2)) in combinations(enumerate(S),2):
            a,b=bb[i],bb[j]
            if a.xmin<b.xmax-1 and b.xmin<a.xmax-1 and a.ymin<b.ymax-1 and b.ymin<a.ymax-1 and a.zmin<b.zmax-1 and b.zmin<a.zmax-1:
                try: v=s.intersect(s2).Volume()
                except Exception as e: v=-1
                if v>50 or v<0: hits.append((n,n2,round(v)))
        inv=[n for n,s in S if not s.isValid()]
        import numpy as np
        r=0; mx=(0,0)
        for n,s in S:
            vs,_=s.tessellate(5,.3); q=np.array([(v.x,v.y,v.z) for v in vs]); rr=np.hypot(q[:,1],q[:,2]).max(); 
            if rr>r: r=rr; w=n
        c=cq.Compound.makeCompound([s for _,s in S]).BoundingBox()
        rep[nm]=dict(parts=len(S),invalid=inv,interference=hits,r_max=r,r_part=w,x=[c.xmin,c.xmax],y=[c.ymin,c.ymax],z=[c.zmin,c.zmax])
        A_.export(f'space_dc_{nm}.step'); A_.export(f'space_dc_{nm}.glb',tolerance=2,angularTolerance=.3)
    json.dump(rep,open('cad_check.json','w'),indent=1); print(json.dumps(rep,indent=0)[:3500])
