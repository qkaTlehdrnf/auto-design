"""물이 넘침 턱까지 찬 문: 강판 (테+경첩판+유리 받침) 과 유리 그릇을 함께. 유리 날개는 눌릴 때만 미는 비선형 스프링 (고무 입술+고리 턱) 으로 테에, 경첩 쪽은 glass_rest 에.
걸쇠: 나사 자리 둘을 강체로 묶어 (93,8,530) 에서 y 만 잡음. 경첩: 눈을 강체로 묶어 핀 둘레 회전만 풂. 손잡이 당김 200 N 은 선택."""
import sys,numpy as np; sys.path.insert(0,'..'); sys.path.insert(0,'.')
from fe import *; import fe
P='../cad/parts/'; REST='norest' not in sys.argv; PULL=200. if 'pull' in sys.argv else 0.; LAT=550. if 'latch' in sys.argv else 0.; CL='clamp' in sys.argv; DN=251. if 'down' in sys.argv else 0.   # 열린 문 끝을 220 N 으로 누름 + 문 무게 6.4 kg 몫 31
h=float(sys.argv[1]); job='door'+('C' if CL else '')+('' if REST else 'N')+('P' if PULL else '')+('L' if LAT else '')+('D' if DN else '')
st=[P+'door_frame.step','door_step/hinge_weld.step']+(['door_step/rest.step'] if REST else [])+(['door_step/clamp15.step'] if CL else [])+[P+'door_bowl.step']
t,X,E,com,vol=mesh(st,h,job)
_i=np.full(int(t.max())+1,-1); _i[t]=np.arange(len(t))
for k,(e,c_) in list(E.items()):      # 부피가 0 에 가까운 납작한 요소는 뺌 (부피 0.01 mm3 아래, 몇 개)
    p=X[_i[c_[:,:4].astype(int)]]; q=np.abs(np.linalg.det(p[:,1:]-p[:,:1]))/6; L_=np.ptp(p,axis=1).max(1); g_=q>1e-3*L_**3; E[k]=(e[g_],c_[g_]); print('뺀 납작 요소',k,int((~g_).sum()),round(float(q[~g_].sum()),4)) if (~g_).any() else 0
print('nodes',len(t),{k:(round(vol[k]),[round(c) for c in com[k]]) for k in E},flush=True)
C=np.array([343.,0,530.]); gl=max(vol,key=vol.get); ix=np.full(int(t.max())+1,-1); ix[t]=np.arange(len(t))
ng=np.zeros(len(t),bool); ng[ix[np.unique(E[gl][1].astype(int))]]=True
ns=np.zeros(len(t),bool)
for k in E:
    if k!=gl: ns[ix[np.unique(E[k][1].astype(int))]]=True
r=np.hypot(X[:,0]-C[0],X[:,2]-C[2]); th=np.degrees(np.arctan2(X[:,2]-C[2],X[:,0]-C[0]))
# 강판 몸 안 이음 확인 (맞닿지 않은 덩어리는 점용접/나사로 묶음)
bodies=[k for k in E if k!=gl]; nb={k:set(np.unique(E[k][1].astype(int))) for k in bodies}
for i,a in enumerate(bodies):
    for b in bodies[i+1:]: print('함께 쓰는 점',a,b,len(nb[a]&nb[b]))
# 물 압력: 유리 바깥 (드럼 쪽) 면, 반지름 < 212, 수면 z933
zs=933.; rho=1e-9*9810; F=np.zeros((len(t),3)); c=E[gl][1].astype(int); fc={}
for el in c:
    for f in ((0,1,2,4,5,6),(0,3,1,7,8,4),(1,3,2,8,9,5),(2,3,0,9,7,6)):
        k=tuple(sorted(el[list(f[:3])])); fc[k]=None if k in fc else (el[list(f)],el)
tot=np.zeros(3)
for v in fc.values():
    if v is None: continue
    f,el=v; p=X[ix[f[:3]]]; n=np.cross(p[1]-p[0],p[2]-p[0])/2; m=p.mean(0); q=X[ix[el[:4]]].mean(0)
    if n@(m-q)<0: n=-n
    u=n/np.linalg.norm(n); rr=np.hypot(m[0]-C[0],m[2]-C[2]); rad=((m-C)*[1,0,1])/max(rr,1)
    out=(u[1]>.2) or (u@rad>.3)          # 드럼 쪽 면
    if out and rr<212 and m[1]>-3.5 and not (rr<150 and u[1]<0): 
        g=-n*rho*(zs-m[2])
        for nn in f[3:]: F[ix[nn]]+=g/3
        tot+=g
print('물 힘 N',tot.round(1))
# 스프링: 유리 날개 앞면 <-> 강판
fl=np.where(ng&(abs(X[:,1]+7.15)<.02)&((r>221.5)|(X[:,0]>540))&(r>206)&(r<229.3))[0]; sp=[]
S=np.where(ns)[0]; kl=10.*2*np.pi*225/len(fl) # N/mm (둘레 mm 당 10)
fr=S[(X[S,1]>-13.2)&((r[S]<234)|(r[S]>237.6))&(r[S]>224.5)&(X[S,1]<-12.3)]; rs=S[(abs(X[S,1]+8.0)<.02)&(X[S,0]>537.9)&(r[S]<232)] if REST else np.array([],int)
for i in fl:      # r17: 경첩 쪽은 채널 앞 다리, 나머지는 테. 가까운 쪽
    for cand in(rs,fr):
        d=np.hypot(X[cand,0]-X[i,0],X[cand,2]-X[i,2]) if len(cand) else np.array([99.]); j=cand[d.argmin()] if len(cand) else 0
        if d.min()<(4 if cand is rs else 14) and not (cand is fr and abs(th[i])<30): sp.append((i,j,1.)); break
if CL:
    bk=np.where(ng&(abs(X[:,1]+2.75)<.02)&((r>215)|((X[:,0]>545.6)&(r>206)))&(r<229.3))[0]; cs=S[(abs(X[S,1]+1.95)<.02)&((r[S]<231)|(X[S,0]>545.4))]; kb=10.*2*np.pi*225/len(bk)
    for i in bk:
        d=np.hypot(X[cs,0]-X[i,0],X[cs,2]-X[i,2]); j=cs[d.argmin()]
        if d.min()<(4 if X[i,0]>545 else 14): sp.append((i,j,-1.))
    print('뒤 스프링',sum(q[2]<0 for q in sp))
SG=np.array([q[2] for q in sp]); sp=[q[:2] for q in sp]
print('스프링',len(sp),'날개 점',len(fl),'테 점',len(fr),'받침 점',len(rs),'k',round(kl,2),flush=True)
pin=S[(np.hypot(X[S,0]-597.5,X[S,1]+22)<7)&(X[S,0]>590)]; rb=np.hypot(X[pin,0]-597.5,X[pin,1]+22); print('눈 점',len(pin),rb.min().round(2),rb.max().round(2)); pin=pin[rb<5.06]
tap=S[((np.hypot(X[S,0]-101.5,X[S,2]-521)<3.2)|(np.hypot(X[S,0]-101.5,X[S,2]-539)<3.2))&(X[S,1]<-20)]; print('걸쇠 점',len(tap))
REFH,ROTH,REFL,ROTL=[900001+i for i in range(4)]; ne=int(max(E[k][0].max() for k in E))+1
ne0=ne if 'ne' in dir() else 0; on=np.ones(len(sp),bool)
if DN: kl*=1e-3   # 유리는 거의 안 도움 (나쁜 쪽)
for it in range(14):   # 당기는 스프링은 끄고, 다시 눌리면 켬 (유리 날개는 밀기만 함)
    with open(job+'.inp','w') as f:
        head(f,t,X,E); f.write(f'*NODE\n{REFH},597.5,-22,530\n{ROTH},597.5,-22,530\n{REFL},93,8,530\n{ROTL},93,8,530\n')
        for nm,ids,a,b in (('NP',pin,REFH,ROTH),('NT',tap,REFL,ROTL)):
            f.write(f'*NSET,NSET={nm}\n'); wr(f,t[ids]); f.write(f'*RIGID BODY,NSET={nm},REF NODE={a},ROT NODE={b}\n')
        f.write('*MATERIAL,NAME=GL\n*ELASTIC\n70000,.22\n*MATERIAL,NAME=ST\n*ELASTIC\n206000,.3\n')
        for k in E: f.write(f'*SOLID SECTION,ELSET=E{k},MATERIAL={"GL" if k==gl else "ST"}\n')
        f.write('*ELEMENT,TYPE=SPRING2,ELSET=SY\n'); [f.write(f'{ne+q},{t[i]},{t[j]}\n') for q,(i,j) in enumerate(sp) if on[q]]; ne+=len(sp); f.write(f'*SPRING,ELSET=SY\n2,2\n{kl}\n')
        for d in (1,3):
            f.write(f'*ELEMENT,TYPE=SPRING2,ELSET=S{d}\n'); [f.write(f'{ne+q},{t[i]},{t[j]}\n') for q,(i,j) in enumerate(sp) if on[q]]; ne+=len(sp); f.write(f'*SPRING,ELSET=S{d}\n{d},{d}\n{kl*.3}\n')
        f.write('*ELSET,ELSET=EG\nE%d\n*ELSET,ELSET=EST\n'%gl+''.join(f'E{k},\n' for k in bodies))
        f.write(f'*BOUNDARY\n{REFH},1,3\n{ROTH},1,2\n{REFL},2,2\n{ROTL},1,3\n' if 0 else f'*BOUNDARY\n{REFH},1,3\n{ROTH},1,2\n{REFL},2,2\n')
        f.write('*STEP,INC=60\n*STATIC\n*CLOAD\n')
        if not LAT and not DN:
            for i in np.where(np.abs(F).sum(1)>0)[0]:
                for d in range(3): f.write(f'{t[i]},{d+1},{F[i,d]:.6g}\n')
        if PULL or LAT or DN:   # 고리 왼쪽 끝에서 바깥 (-y) 으로 당김
            e=S[(X[S,0]<103)&(abs(X[S,2]-530)<30)&(X[S,1]<-20)]; [f.write(f'{t[i]},{3 if DN else 2},{-(PULL+LAT+DN)/len(e):.6g}\n') for i in e]
        f.write('*NODE FILE,FREQUENCY=99\nU,RF\n*EL FILE,FREQUENCY=99\nS\n*END STEP\n')
    print(solve(job,2))
    R=frd(job); U=[x for x in R if x[0].startswith('DISP')][-1]; Sg=[x for x in R if x[0].startswith('STRESS')][-1]; RF=[x for x in R if x[0].startswith('FORC')]
    u=np.zeros((len(t),3)); q=U[1]<900000; u[ix[U[1][q]]]=U[2][q][:,:3]
    rel=np.array([u[j,1]-u[i,1] for i,j in sp]); new=rel*SG>0; ch=int((new!=on).sum()); print('되풀이',it,'바뀜',ch,'켜짐',int(new.sum()),'합',round(float(kl*rel[on].sum())),flush=True)
    if DN or ch<=max(1,len(sp)//300): break
    on=new
s=np.zeros((len(t),6)); q=Sg[1]<900000; s[ix[Sg[1][q]]]=Sg[2][q][:,:6]; v=vm(s)
M=np.zeros((len(t),3,3)); a=s.T; M[:,0,0],M[:,1,1],M[:,2,2]=a[0],a[1],a[2]; M[:,0,1]=M[:,1,0]=a[3]; M[:,1,2]=M[:,2,1]=a[4]; M[:,0,2]=M[:,2,0]=a[5]; p1=np.linalg.eigvalsh(M[ng])[:,-1]
I=np.where(ng)[0]; print(job,'유리 처짐 y',u[ng,1].min().round(2),'주응력 최고',p1.max().round(1),'99.9%',np.percentile(p1,99.9).round(1),X[I[p1.argmax()]].round(0))
ss=ns&~np.isin(np.arange(len(t)),np.r_[pin,tap]); I=np.where(ss)[0]; print('강판 처짐 y',u[ss,1].min().round(2),u[ss,1].max().round(2),'응력 최고',v[ss].max().round(0),X[I[v[ss].argmax()]].round(0),'99.9%',np.percentile(v[ss],99.9).round(0))
f=np.array([kl*max(0,-(u[i,1]-u[j,1])) for i,j in sp]); an=np.array([th[i] for i,_ in sp]); 
for a,b,c in RF[-1:]:
    m=b>900000; print('반력',dict(zip(b[m]-900000,c[m].round(1).tolist())))
    w=c[~m]; g=np.zeros((len(t),3)); g[ix[b[~m]]]=w[:,:3]; print('눈 y',g[pin,1].sum().round(1),'걸쇠 y',g[tap,1].sum().round(1),'모두',g.sum(0).round(1))
print('강판 아래 처짐 z',u[ss,2].min().round(2)); print('강판 덩어리별 최고',{str([round(x) for x in com[k]]):round(float(v[ix[np.setdiff1d(np.unique(E[k][1].astype(int)),t[np.r_[pin,tap]])]].max())) for k in bodies if vol[k]>1500})

H=min((k for k in bodies if vol[k]>20000),key=lambda k:abs(com[k][0]-551)); FR=min((k for k in bodies if vol[k]>20000),key=lambda k:abs(com[k][0]-281)+abs(com[k][1]+22))
# 용접 줄 2.5 mm 밖의 응력 (줄 끝은 모형의 뾰족한 점)
near=np.zeros(len(t),bool); at=abs(th)
for a0,a1,r0 in((31,46.5,229),(50,57,232),(50,57,241)): near|=(at>a0-.8)&(at<a1+.8)&(abs(r-r0)<3.3)&(X[:,1]<-22)
for nm,k in(('경첩판',H),('테',FR)):
    n_=ix[np.unique(E[k][1].astype(int))]; n_=np.setdiff1d(n_,np.r_[pin,tap]); q=n_[~near[n_]]; o=q[np.argsort(-v[q])[:400]]; print(nm,'용접 밖 최고',v[o[0]].round(0),X[o[0]].round(0),'40번째',v[o[40]].round(0))
    F_=None
nf=np.zeros((len(t),3))
np.savez(job+'.npz',X=X,u=u,s=s,t=t)
if CL:
    K=max((k for k in bodies if com[k][1]>-6),key=lambda k:vol[k]); n_=ix[np.unique(E[K][1].astype(int))]; ed=n_[(r[n_]<215.5)&(abs(X[n_,1]+1.95)<.3)]; gb=np.where(ng&(r>205)&(r<222)&(abs(X[:,1]+2.75)<.3))[0]
    gpp=[]
    for i in ed:
        d=np.hypot(X[gb,0]-X[i,0],X[gb,2]-X[i,2]); j=gb[d.argmin()]; gpp.append((X[i,1]+u[i,1])-(X[j,1]+u[j,1]))
    gpp=np.array(gpp); q=gpp.argmin(); print('안쪽 모서리와 유리 틈 mm 최소',gpp.min().round(2),'자리',X[ed[q]].round(0),'최대',gpp.max().round(2))
    q=n_[np.argsort(-v[n_])[:200]]; print('누름 테 최고',[(round(float(v[a])),X[a].round(0).tolist()) for a in q[::40]])
w=g[pin]; 
for nm,m in(('위 눈',X[pin,2]>530),('아래 눈',X[pin,2]<530)): 
    zc=X[pin[m],2]; print('경첩',nm,'힘 N (x,y,z)',w[m].sum(0).round(0),'z',zc.min().round(0),zc.max().round(0))

for nm,k in(('채널',min(bodies,key=lambda k:abs(com[k][0]-549)+abs(com[k][1]+8)+abs(com[k][2]-530))),):
    n_=ix[np.unique(E[k][1].astype(int))]; o=n_[np.argsort(-v[n_])]; print(nm,round(vol[k]),'최고',[(round(float(v[o[q]])),X[o[q]].round(0).tolist()) for q in(0,10,40,200) if q<len(o)],'처짐 y',u[n_,1].min().round(2),u[n_,1].max().round(2))
q=np.where(ng&(X[:,0]>551.4))[0]; print('유리 곧은 변: 주응력 최고',np.linalg.eigvalsh(M[q])[:,-1].max().round(1),'모서리 (높이 90~96)',np.linalg.eigvalsh(M[q[abs(X[q,2]-530)>80]])[:,-1].max().round(1),'변의 y',u[q,1].min().round(2),u[q,1].max().round(2))
