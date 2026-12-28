"""7 cc R290 인버터 로터리 압축기 직접 설계안 CAD. 치수 mm. 출력: cad/*.step, cad/masses.json, 간섭 검사"""
import cadquery as cq, math, json, os, itertools
os.chdir(os.path.dirname(os.path.abspath(__file__)))
BORE,E,H=42.,3.8,None; H=7000/(math.pi*E*(BORE-E)); Rr=BORE/2-E; RS=7.; RE=RS+E+.8; T=3.; RI=47.; TH=math.radians(200)
cy=lambda d,z0,z1,x=0,y=0: cq.Workplane('XY',origin=(x,y,z0)).circle(d/2).extrude(z1-z0)
tu=lambda D,d,z0,z1,x=0,y=0: cq.Workplane('XY',origin=(x,y,z0)).circle(D/2).circle(d/2).extrude(z1-z0)
bx=lambda x0,x1,y0,y1,z0,z1: cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
z=dict(sb0=8.,sb1=24.,cy0=30.); z['cy1']=z['cy0']+H; z['mb1']=z['cy1']+8; z['hub']=z['mb1']+18; z['st0']=z['hub']+2.5; z['st1']=z['st0']+40; ztop=z['st1']+12+20
P={}
def add(n,s,mat,rho): P[n]=(s,mat,rho)
ex,ey=E*math.cos(TH),E*math.sin(TH)
S='강 '; 
add('shell_tube',tu(100,94,6,ztop-8),S+'SPHC 3.0 (말아 용접한 관)',7.85)
def cap(z0,up):
    s=cq.Workplane('XY').circle(46.9).extrude(14).faces('>Z').edges().fillet(9).cut(cq.Workplane('XY').circle(43.9).extrude(11).faces('>Z').edges().fillet(6.5)); return s.translate((0,0,z0)) if up else s.mirror('XY').translate((0,0,z0))
tc=cap(ztop-14,True).cut(cy(20,ztop-5,ztop+2)).cut(cy(8,ztop-5,ztop+2,28,0))
add('shell_top',tc,S+'SPHD 3.0 드로잉',7.85); add('shell_bottom',cap(14,False).union(cy(30,-1,0.5).cut(cy(24,-2,1))),S+'SPHD 3.0 드로잉',7.85)
vs=3.2; cyl=cy(2*RI-.2,z['cy0'],z['cy1']).cut(cy(BORE,0,200)).cut(bx(BORE/2-3,RI-7,-vs/2,vs/2,0,200)).cut(cy(8,0,200,RI-6,0))
for a in(60,120,180,240,300): cyl=cyl.cut(cy(5.2,0,200,33*math.cos(math.radians(a)),33*math.sin(math.radians(a))))
for a in(35,90,150,210,270,325): cyl=cyl.cut(cy(12,0,200,41*math.cos(math.radians(a)),41*math.sin(math.radians(a)))) # 기름·가스 길
cyl=cyl.cut(cq.Workplane('YZ',origin=(0,0,z['cy0']+H/2)).circle(4.5).extrude(60).rotate((0,0,0),(0,0,1),25)); add('cylinder',cyl,'FC250 주철 + 호닝·평면 연삭',7.2)
add('roller',tu(2*Rr,2*RE+.024,z['cy0']+.009,z['cy1']-.009,ex,ey),'Ni-Cr-Mo 합금 주철, 연삭',7.3)
rv=math.sqrt(Rr**2-(E*math.sin(TH))**2)+ex; add('vane',bx(rv,rv+19,-vs/2+.01,vs/2-.01,z['cy0']+.009,z['cy1']-.009),'SKH51 + 질화',8.1)
zs0,zs1=z['sb0']-3,z['st1']-1; sh=cy(2*RS,zs0,zs1).union(cy(2*RE,z['cy0']+1.5,z['cy1']-1.5,ex,ey)).cut(cy(5,zs0-1,z['hub'])); add('shaft',sh,'FCD600 주조 + 연삭 (인산 망간)',7.2)
mb=cy(82,z['cy1'],z['mb1']).union(cy(26,z['mb1'],z['hub'])).cut(cy(2*RS+.02,0,200)).cut(cy(5.5,0,200,BORE/2-4,-9))
sb=cy(70,z['sb1'],z['cy0']).union(cy(24,z['sb0'],z['sb1'])).cut(cy(2*RS+.02,0,200))
for a in(60,120,180,240,300): q=(33*math.cos(math.radians(a)),33*math.sin(math.radians(a))); mb=mb.cut(cy(5.2,0,200,*q)); sb=sb.cut(cy(5.2,0,200,*q))
add('main_bearing',mb,'FC250 (소결 가능)',7.2); add('sub_bearing',sb,'FC250 (소결 가능)',7.2)
add('discharge_valve',bx(14,34,-14,-9,z['mb1'],z['mb1']+1.5),'밸브 강 0.3 + 받침',7.8)
add('muffler',tu(78,76,z['mb1']+1.5,z['hub']-10).union(tu(78,27,z['hub']-10,z['hub']-9)),S+'SPCC 1.0',7.85)
bo=None
for a in(60,120,180,240,300):
    q=(33*math.cos(math.radians(a)),33*math.sin(math.radians(a))); b=cy(5,z['sb1']-3,z['mb1']+1.4,*q); bo=b if bo is None else bo.union(b)
bo=bo.union(cy(8.5,z['sb1']-4,z['sb1'],*[33*math.cos(math.radians(60)),33*math.sin(math.radians(60))])); add('bolts_M5x5',bo,'강 M5',7.85)
# 모터 (motor_fem.py 의 치수)
st=tu(94,81,z['st0'],z['st1']); 
for k in range(9):
    a=40*k; t=bx(25.6,41,-4.5,4.5,z['st0'],z['st1']).rotate((0,0,0),(0,0,1),a); st=st.union(t)
rg=tu(53.8,50.2,z['st0'],z['st1'])
for k in range(9): rg=rg.cut(bx(0,40,-1.4,1.4,0,200).rotate((0,0,0),(0,0,1),40*k+20))
st=st.union(rg)
for k in range(6): st=st.cut(cy(6,0,200,48*math.cos(math.radians(60*k+20)),48*math.sin(math.radians(60*k+20))))
add('stator_core',st,'35~50 두께 규소강판',7.65)
co=tu(80.6,54.2,z['st0']-10,z['st1']+10)
for k in range(9): co=co.cut(bx(20,45,-5.0,5.0,z['st0']-.6,z['st1']+.6).rotate((0,0,0),(0,0,1),40*k)).cut(bx(20,45,-1.2,1.2,0,200).rotate((0,0,0),(0,0,1),40*k+20))
add('windings',co,'구리 (점적률 0.42) + 절연 틀',3.9)
ro=cy(49,z['st0'],z['st1']).cut(cy(2*RS,0,200)); mg=None
for k in range(6):
    ro=ro.cut(bx(18.5,20.7,-11.25,11.25,0,200).rotate((0,0,0),(0,0,1),60*k)); m=bx(18.5,20.7,-9.75,9.75,z['st0']+.3,z['st1']-.3).rotate((0,0,0),(0,0,1),60*k); mg=m if mg is None else mg.union(m)
add('rotor_core',ro,'규소강판',7.65); add('magnets_x6',mg,'NdFeB N38SH급 19.5x2.2x39.4',7.5)
ang=math.degrees(TH); bw=lambda z0,z1,a:tu(46,16,z0,z1).intersect(bx(0,30,-30,30,z0,z1).rotate((0,0,0),(0,0,1),a))
# 편심 불균형 약 360 g·mm (롤러 + 편심축) 을 회전자 위아래 두 면에서 맞춤
U=(P['roller'][0].val().Volume()*7.3e-3+math.pi*RE**2*(H-3)*7.2e-3)*E; ze=z['cy0']+H/2; za,zb=z['st0']-6,z['st1']+2; Ub=U*(zb-ze)/(zb-za); Ut=Ub-U
def bal(di,z0,sgn,U,a):
    A=.5*math.pi*(23**2-(di/2)**2); rc=4/(3*math.pi)*(23**3-(di/2)**3)/(23**2-(di/2)**2); t=U/(A*8.4e-3*rc); return tu(46,di,min(z0,z0+sgn*t),max(z0,z0+sgn*t)).intersect(bx(0,30,-30,30,0,250).rotate((0,0,0),(0,0,1),a)),t
b1,t1=bal(28,z['st0'],-1,Ub,ang+180); b2,t2=bal(16,z['st1'],1,Ut,ang); print('균형추 두께',t1,t2,'불균형',U,Ub,Ut)
add('balance_bottom',b1,'황동',8.4); add('balance_top',b2,'황동',8.4)
add('terminal',cy(19.9,ztop-6,ztop+9),'유리 밀봉 단자 3핀',5.); add('discharge_tube',tu(7.9,6.5,ztop-6,ztop+20,28,0),'Cu',8.94)
ac=tu(45,42,30,130,0,78).union(cy(45,28.5,30,0,78)).union(cy(45,130,131.5,0,78)).cut(cy(9.5,120,140,0,78)); add('accumulator',ac,S+'SPCC 1.5 관',7.85)
ft=None
for k in range(3):
    a=120*k+90; f=bx(48,72,-14,14,3,6).cut(cy(15,0,20,68,0)).rotate((0,0,0),(0,0,1),a+0); ft=f if ft is None else ft.union(f)
ft=ft.union(tu(108,100.2,3,6)); add('foot',ft,S+'SPHC 3.0',7.85)
M={};A=cq.Assembly()
for n,(s,mat,rho) in P.items():
    v=s.val().Volume()/1000 if len(s.vals())==1 else sum(q.Volume() for q in s.vals())/1000; M[n]=dict(mat=mat,cm3=round(v,2),kg=round(v*rho/1000,3)); A.add(s,name=n); cq.exporters.export(s,f'cad/parts/{n}.step')
A.export('cad/comp7cc_assembly.step'); bad=[]
ks=list(P); C={k:cq.Compound.makeCompound(P[k][0].vals()) for k in ks}
for a,b in itertools.combinations(ks,2):
    x,y=C[a].BoundingBox(),C[b].BoundingBox()
    if x.xmin<y.xmax and y.xmin<x.xmax and x.ymin<y.ymax and y.ymin<x.ymax and x.zmin<y.zmax and y.zmin<x.zmax:
        v=C[a].intersect(C[b]).Volume()
        if v>1: bad.append((a,b,round(v,1)))
tot=sum(m['kg'] for m in M.values()); print(json.dumps(M,ensure_ascii=False)); print('H',H,'총 높이',ztop+9,'몸통 높이',ztop,'질량',tot,'간섭',bad)
json.dump(dict(parts=M,total_kg=tot,H=H,height=ztop,bad=bad,z=z),open('cad/masses.json','w'),ensure_ascii=False,indent=1)

