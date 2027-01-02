"""회전체 (드럼 셸 S6 + 스파이더·축 C3D10) 1,400 rpm: 원심 + 젖은 빨래 압력 + 편심. CalculiX 선형, 도는 좌표계에서 정적."""
import gmsh,numpy as np,math,os,sys,json
HH=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HH+'/..')
from spec import *
h=float(sys.argv[1]) if len(sys.argv)>1 else 3.0
# ---- 솔리드
gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.option.setNumber('General.NumThreads',4)
o=gmsh.model.occ
a=o.importShapes(HH+'/../cad/parts/spider.step'); b=o.importShapes(HH+'/../cad/parts/shaft.step')
out,mp=o.fragment(a,b); o.synchronize()
vs=gmsh.model.getEntities(3); vol={t:o.getMass(3,t) for _,t in vs}
bb={t:gmsh.model.getBoundingBox(3,t) for _,t in vs}
sh=[t for t in vol if bb[t][4]>560]; sp=[t for t in vol if t not in sh]
gmsh.option.setNumber('Mesh.MeshSizeMax',h); gmsh.option.setNumber('Mesh.MeshSizeMin',h*.35); gmsh.option.setNumber('Mesh.MeshSizeFromCurvature',12); gmsh.option.setNumber('Mesh.Algorithm3D',10); gmsh.option.setNumber('Mesh.ElementOrder',2); gmsh.option.setNumber('Mesh.HighOrderOptimize',1)
gmsh.model.mesh.generate(3)
nt,nc,_=gmsh.model.mesh.getNodes(); X=dict(zip(nt.astype(int),nc.reshape(-1,3)))
def els(dim,tags,et):
    E=[]
    for t in tags:
        ty,_,n=gmsh.model.mesh.getElements(dim,t)
        for i,k in enumerate(ty):
            if k==et: E.append(n[i].reshape(-1,{11:10,9:6}[et]))
    return np.vstack(E).astype(int)
Esp,Esh=els(3,sp,11),els(3,sh,11); gmsh.finalize()
# ---- 드럼 셸 (구조 격자, S8R): 통 + 앞 원판 + 뒤 원판
nid=max(X)+1; Nd={}; 
nth=180; base=nid
def node(r,y,k):   # k: 반칸 단위 각
    global nid
    key=(round(r,3),round(y,3),k%(2*nth))
    if key not in Nd: a=math.pi*k/nth; Nd[key]=nid; X[nid]=np.array([CX+r*math.cos(a),y,CZ+r*math.sin(a)]); nid+=1
    return Nd[key]
def strip(path):
    E=[]
    for (r0,y0),(r1,y1) in zip(path[:-1],path[1:]):
        rm,ym=(r0+r1)/2,(y0+y1)/2
        for i in range(nth):
            k=2*i; E.append([node(r0,y0,k),node(r1,y1,k),node(r1,y1,k+2),node(r0,y0,k+2),node(rm,ym,k),node(r1,y1,k+1),node(rm,ym,k+2),node(r0,y0,k+1)])
    return E
Rm=R_DR+T_DR/2; lin=lambda a,b,n:list(np.linspace(a,b,n+1))
cyl=[(Rm,y) for y in lin(Y_DF,Y_DB,40)]; tail=[(Rm,y) for y in lin(Y_DB,Y_DE,6)]
fr=[(r,Y_DF) for r in lin(Rm,R_DO+18,12)]+[(R_DO+8,Y_DF-7.6),(R_DO+.4,Y_DF-7.6),(R_DO+.4,Y_DF+6)]
bk=[(r,Y_DB) for r in lin(Rm,190,9)]+[(r,y) for r,y in zip(lin(190,80,16)[1:],lin(Y_DB,Y_DB-21.6,16)[1:])]+[(r,Y_DB-21.6) for r in lin(80,10,8)[1:]]
Ec,Et,Ef,Eb=strip(cyl),strip(tail),strip(fr),strip(bk)
# ---- 쓰기
L=['*NODE,NSET=NALL']+['%d,%.6g,%.6g,%.6g'%(n,*p) for n,p in X.items()]
eid=1; 
def wr(name,ty,E):
    global eid
    L.append(f'*ELEMENT,TYPE={ty},ELSET={name}'); e0=eid
    for e in E: L.append(('%d,'%eid)+','.join(map(str,e))); eid+=1
    return e0
t10=[0,1,2,3,4,5,6,7,9,8]
wr('ESP','C3D10',Esp[:,t10]); wr('ESH','C3D10',Esh[:,t10]); ec0=wr('ECY','S8R',Ec); et0=wr('ETA','S8R',Et); wr('EFR','S8R',Ef); wr('EBK','S8R',Eb)
# 드럼-스파이더: 나사 6개 자리 (반지름 9 mm) 셸 마디를 발 끝면에 TIE
SPA=[30,150,270]; ids=np.array(list(X)); P=np.array([X[i] for i in ids]); issp=np.isin(ids,np.unique(Esp))
loc=P-[CX,0,CZ]; rad=np.hypot(loc[:,0],loc[:,2])
slave=[]
for (r,y,k),n in Nd.items():
    if abs(r-round(Rm,3))<.01 and y>Y_DB+.5:
        for a in SPA:
            for dz in(-16,16):
                an=math.radians(a); q=np.array([CX+Rm*math.cos(an)-dz*math.sin(an),Y_DB+12,CZ+Rm*math.sin(an)+dz*math.cos(an)])
                if np.linalg.norm(X[n]-q)<9.5: slave.append(n)
rr_={i:rad[j] for j,i in enumerate(ids)}
slb=[n for (r,y,k),n in Nd.items() if abs(y-Y_DB)<.01 and r<R_DR-5 for a in SPA if np.hypot(X[n][0]-CX-204*math.cos(math.radians(a)),X[n][2]-CZ-204*math.sin(math.radians(a)))<7.5]
slave=sorted(set(slave))
ispf={i for i in ids if 190<rr_[i]<216 and abs(X[i][1]-(Y_DB+.82))<.02}
# 발 끝면 요소면
F4=[(0,1,2),(0,3,1),(1,3,2),(2,3,0)]; ms=[]; mb=[]; rr={i:rad[j] for j,i in enumerate(ids)}
for i,e in enumerate(Esp):
    for f,t in enumerate(F4):
        if all(rr[e[j]]>R_DR-1.9 for j in t): ms.append((i+1,f+1))
        if all(e[j] in ispf for j in t): mb.append((i+1,f+1))
L+=['*NSET,NSET=NSL']+[str(n)+',' for n in slave]+['*SURFACE,NAME=SSL,TYPE=NODE','NSL','*SURFACE,NAME=SMS']+[f'{e},S{f}' for e,f in ms]+['*TIE,NAME=T1,POSITION TOLERANCE=4.0','SSL,SMS','*NSET,NSET=NSB']+[str(n)+',' for n in slb]+['*SURFACE,NAME=SSB,TYPE=NODE','NSB','*SURFACE,NAME=SMB']+[f'{e},S{g}' for e,g in mb]+['*TIE,NAME=T2,POSITION TOLERANCE=3.0','SSB,SMB']
def ring(y0,y1,r):
    m=np.isin(ids,np.unique(Esh))&(np.abs(rad-r)<.05)&(P[:,1]>y0)&(P[:,1]<y1); q=ids[m]; an=np.degrees(np.arctan2(loc[m,2],loc[m,0]))%360; ym=np.median(P[m,1]); pick={int(min(range(len(q)),key=lambda i:abs((an[i]-t+180)%360-180)*r*.0175+abs(P[m,1][i]-(y0+y1)/2))) for t in range(0,360,20)}; return q[sorted(pick)]
b1,b2=ring(BF['y0']+3,BF['y0']+16,15),ring(BR['y0']+3,BR['y0']+16,15); pl=ring(554,566,10)
def eq(ns,d,co=None):
    L.append('*EQUATION'); tm=[]
    for i,n in enumerate(ns):
        if co is None: tm.append((n,d,1.))
        else: tm+= [(n,1,co[i][0]),(n,3,co[i][1])]
    tm=[t for t in tm if abs(t[2])>1e-6]; tm.sort(key=lambda t:-abs(t[2])); L.append(str(len(tm)))
    for i in range(0,len(tm),4): L.append(','.join('%d,%d,%.5g'%t for t in tm[i:i+4]))
def sub(a,used): return [n for n in a if n not in used]
eq(b1,1);eq(b1,3);eq(b2[1:],1);eq(b2[1:],3);eq(b2,2); 
tq=[((X[n][2]-CZ)/10,-(X[n][0]-CX)/10) for n in pl]; eq(pl,0,tq)
L+=['*MATERIAL,NAME=AL','*ELASTIC','71000,0.33','*DENSITY','2.70E-9','*MATERIAL,NAME=ST','*ELASTIC','206000,0.3','*DENSITY','7.85E-9','*MATERIAL,NAME=SS','*ELASTIC','200000,0.3','*DENSITY','7.75E-9',
'*MATERIAL,NAME=SP','*ELASTIC','148000,0.3','*DENSITY','7.3E-9',   # 구멍 Ø3.5 피치 14: 강성 약 0.74
'*SOLID SECTION,ELSET=ESP,MATERIAL=AL','*SOLID SECTION,ELSET=ESH,MATERIAL=ST','*SHELL SECTION,ELSET=ECY,MATERIAL=SP','0.6','*SHELL SECTION,ELSET=ETA,MATERIAL=SS','0.6','*SHELL SECTION,ELSET=EFR,MATERIAL=SS','0.8','*SHELL SECTION,ELSET=EBK,MATERIAL=SS','0.8']
L+=['*ELSET,ELSET=ALLE','ESP,ESH,ECY,ETA,EFR,EBK']
m_wet=16.; p=m_wet*OM**2*.205/(2*math.pi*R_DR/1000*(Y_DB-Y_DF)/1000)/1e6
def patch(a,y0):
    w=[]
    for (r,y,k),n in Nd.items():
        if abs(r-round(Rm,3))<.01 and y0-25<=y<=y0+25:
            d=(k*180/nth-a+180)%360-180
            if abs(d)<18: w.append(n)
    return w
# 셸 법선: 마디 순서 (y 증가, 각 증가) -> 바깥인지 부호 확인
e=Ec[0]; n_=np.cross(X[e[1]]-X[e[0]],X[e[3]]-X[e[0]]); out_=n_@(X[e[0]]-[CX,X[e[0]][1],CZ]); sg=1 if out_>0 else -1
CASE=[('고른 빨래만',0,None),('편심 0.25 kg 앞, 팔 방향',.25,30),('편심 0.25 kg 앞, 팔 사이',.25,90),('감지 고장 0.50 kg 앞, 팔 사이',.5,90)]
for nm,mu,a in CASE:
    L+=['*STEP','*STATIC','*DLOAD,OP=NEW','ALLE,CENTRIF,%.6g,%g,0,%g,0,1,0'%(OM**2,CX,CZ),'ECY,P,%.6g'%(sg*p)]   # 셸 P 는 법선 방향 +
    L.append('*CLOAD,OP=NEW')
    if mu:
        w=patch(a,116.); f=mu*OM**2*R_DR/1000/len(w); an=math.radians(a)
        for n in w: L+=['%d,1,%.6g'%(n,f*math.cos(an)),'%d,3,%.6g'%(n,f*math.sin(an))]
    L+=['*NODE FILE,OUTPUT=2D','U','*EL FILE,OUTPUT=2D','S','*END STEP']
open(HH+'/rotor.inp','w').write('\n'.join(L)+'\n')
json.dump(dict(nodes=len(X),el=eid-1,slave=[len(slave),len(slb)],master=[len(ms),len(mb)],cases=[c[0] for c in CASE],p_MPa=p,b=[len(b1),len(b2),len(pl)],nsp=int(np.unique(Esp).size)),open(HH+'/rotor_meta.json','w'),ensure_ascii=False)
print(open(HH+'/rotor_meta.json').read())
np.savez(HH+'/rotor_sets.npz',sp=np.unique(Esp),sh=np.unique(Esh),cy=np.unique(Ec),ta=np.unique(Et),fr=np.unique(Ef),bk=np.unique(Eb),tri=Esp)
