"""위성 발사체 본체(민간 2단, 개념)의 껍데기 구조 해석. 전체 둘레 모델(nth는 반 둘레 요소 수), S8R 껍데기, CalculiX 1코어.
추진제, 엔진, 분리 장치, 위성은 질량만 있는 대체물이다. 좌표: X 링 바깥(옆 가속의 반대, 즉 관성력 방향), Y 진행, Z 위.
사용: python3 veh.py CASE TAG ['{"h":30,"nth":48,...}']"""
import numpy as np, sys, json, os, subprocess
from scipy.interpolate import PchipInterpolator
from lam import *
W=os.environ.get('W','/home/user/w5')+'/';G=9810.
case,TAG=sys.argv[1],sys.argv[2];P=dict(h=30.,nth=48,tcase=6.,tc2=3.5,tis=5.,tfs=5.,tfair=6.,tfcyl=8.,tsk=8.,tcone=8.,tdome=14.,tnose=6.,kc=20.,ksad=50.,p0=0.,g=140.,sad=0,fw=60.,tfr=12.,rib=0,buck=0,alpha=1.0,daf=2.,nz=1,mp=155.,frame=0,arc=130.,bu=150.,tb=4.,tb2=2.5,bo=45.,tboss=36.,tboss2=20.,td2=6.,pm=5.,pm2=3.,mga=1.15)
if len(sys.argv)>3:P.update(json.loads(sys.argv[3]))
R0=400.;RS=240.;M1P,M2P=3634.,591.                       # 추진제 대체 질량 kg
# ---- 부품: 이름, (y,r) 점, 두께, 재료, 비구조 질량 kg/mm2
def line(a,b,n=None,h=None):
    L=np.hypot(b[0]-a[0],b[1]-a[1]);n=max(1,int(round(L/(h or P['h']))));s=np.linspace(0,1,2*n+1);return np.c_[a[0]+(b[0]-a[0])*s,a[1]+(b[1]-a[1])*s]
def ell(y0,rp,sg,depth=230.):
    R=R0;ph=np.linspace(0,np.arccos(rp/R),401);p=np.c_[y0+sg*depth*np.sin(ph),R*np.cos(ph)];s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];n=int(round(s[-1]/P['h']));q=np.linspace(0,s[-1],2*n+1);return np.c_[np.interp(q,s,p[:,0]),np.interp(q,s,p[:,1])]
fp=PchipInterpolator([2400,3000,3700,4500,4960],[400,330,235,120,50])
def nose(y0,y1):
    y=np.linspace(y0,y1,2001);r=fp(y);s=np.r_[0,np.cumsum(np.hypot(np.diff(y),np.diff(r)))];n=int(round(s[-1]/P['h']));q=np.linspace(0,s[-1],2*n+1);yy=np.interp(q,s,y);return np.c_[yy,fp(yy)]
INS,TPS=3.3e-6,3.4e-6
B=P['bu']        # 이음 둘레 덧댐 길이
def split(p,f):
    """끝(구멍 쪽)에서 f mm 를 보스 고리로 나눔. 짝수 칸에서 자름"""
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];k=2*int(np.argmin(abs(s[::2]-(s[-1]-f))));k=min(max(k,2),len(p)-3);return p[:k+1],p[k:]
d1a,b1a=split(ell(-4100,200,-1),P['bo']);d1f,b1f=split(ell(400,80,1),P['bo']);d2a,b2a=split(ell(1400,130,-1),P['bo']);d2f,b2f=split(ell(1850,80,1),P['bo'])
d1ae,d1ao=d1a,None
C=[('skirt',line((-7500,R0),(-5000,R0)),P['tsk'],'QI',90./(2500*2*np.pi*R0)),('aft',line((-5000,R0),(-4100,R0)),P['tis'],'QI',0),
 ('case1ba',line((-4100,R0),(-4100+B,R0)),P['tcase']+P['tb'],'CASE',INS),('case1',line((-4100+B,R0),(400-B,R0)),P['tcase'],'CASE',INS),('case1bf',line((400-B,R0),(400,R0)),P['tcase']+P['tb'],'CASE',INS),
 ('dome1a',d1a,P['tdome'],'QI',INS),('dome1f',d1f,P['tdome'],'QI',INS),('boss1a',b1a,P['tboss'],'TI',0),('boss1f',b1f,P['tboss'],'TI',0),
 ('inter',line((400,R0),(1400,R0)),P['tis'],'QI',0),
 ('case2ba',line((1400,R0),(1400+B,R0)),P['tc2']+P['tb2'],'CASE',INS),('case2',line((1400+B,R0),(1850-B,R0)),P['tc2'],'CASE',INS),('case2bf',line((1850-B,R0),(1850,R0)),P['tc2']+P['tb2'],'CASE',INS),
 ('dome2a',d2a,P['td2'],'QI',INS),('dome2f',d2f,P['td2'],'QI',INS),('boss2a',b2a,P['tboss2'],'TI',0),('boss2f',b2f,P['tboss2'],'TI',0),
 ('fskirt',line((1850,R0),(2200,R0)),P['tfs'],'QI',0),('cone',line((2200,R0),(2390,RS)),P['tcone'],'QI',0),
 ('fr1',line((2200,R0),(2200,R0-P['fw']),n=2),P['tfr'],'QI',0),('fr2',line((2390,RS),(2390,RS-40),n=2),10.,'QI',0),('sat',line((2390,RS),(3090,RS)),20.,'AL',0),('fcyl',line((2200,R0),(2400,R0)),P['tfcyl'],'QI',TPS),('fnose',nose(2400,4000),P['tfair'],'QI',TPS),('ftip',nose(4000,4860),P['tnose'],'QI',TPS),('tipb',nose(4860,4960),15.,'TI',TPS)]
CI={c[0]:i for i,c in enumerate(C)};K1=('case1ba','case1','case1bf','dome1a','dome1f','boss1a','boss1f');K2=('case2ba','case2','case2bf','dome2a','dome2f','boss2a','boss2f')
nt=2*P['nth'];th=np.linspace(0,2*np.pi,2*nt+1)
X=[];key={};EL=[];ec=[];SETS={}
def node(y,r,j):
    j%=2*nt;k=(round(y,2),round(r,2),j)
    if k not in key:key[k]=len(X);X.append((r*np.cos(th[j]),y,r*np.sin(th[j])))
    return key[k]
for ci,(nm,p,t,m,ns) in enumerate(C):
    n=(len(p)-1)//2
    for i in range(n):
        for j in range(nt):
            a,b=2*i,2*j;q=[(a,b),(a+2,b),(a+2,b+2),(a,b+2),(a+1,b),(a+2,b+1),(a+1,b+2),(a,b+1)]
            EL.append([node(p[u][0],p[u][1],v) for u,v in q]);ec.append(ci)
X=np.array(X);EL=np.array(EL);ec=np.array(ec);NN=len(X);rr=np.hypot(X[:,0],X[:,2]);ang=abs(np.degrees(np.arctan2(X[:,2],X[:,0])))
# ---- 형상함수 적분
g=1/np.sqrt(3);gp=[(u,v) for u in(-.7745967,0,.7745967) for v in(-.7745967,0,.7745967)];gw=[a*b for a in(5/9,8/9,5/9) for b in(5/9,8/9,5/9)]
def sh(x,e):
    c=[(-1,-1),(1,-1),(1,1),(-1,1)];N=[.25*(1+x*a)*(1+e*b)*(x*a+e*b-1) for a,b in c]+[.5*(1-x*x)*(1-e),.5*(1+x)*(1-e*e),.5*(1-x*x)*(1+e),.5*(1-x)*(1-e*e)];return np.array(N)
def dsh(x,e,d=1e-5):return (sh(x+d,e)-sh(x-d,e))/2/d,(sh(x,e+d)-sh(x,e-d))/2/d
GP=[]
for (x,e),w in zip(gp,gw):
    N=sh(x,e);a,b=dsh(x,e);xg=np.einsum('i,eij->ej',N,X[EL]);v=np.cross(np.einsum('i,eij->ej',a,X[EL]),np.einsum('i,eij->ej',b,X[EL]));dA=np.linalg.norm(v,axis=1)
    nrm=v/dA[:,None];rad=np.c_[xg[:,0],0*xg[:,0],xg[:,2]];s=np.sign((nrm*rad).sum(1));nrm=nrm*s[:,None];GP.append((N,w*dA,xg,nrm))     # 바깥 법선
F=np.zeros((NN,3));name=np.array([c[0] for c in C])[ec]
def traction(sel,fn):
    for N,dA,xg,n in GP:
        f=fn(xg[sel],n[sel])*dA[sel][:,None]
        for k in range(8):np.add.at(F,EL[sel][:,k],N[k]*f)
# 질량(반 모델, t = 1e3 kg)
def rho(m):return dict(TI=4.43e-9,QI=1.58e-9,CASE=1.58e-9,AL=(P['mp']/1e3)/(700*2*np.pi*RS*20))[m]
mn=np.zeros(NN);am=np.zeros(len(EL));mass={}
for ci,(nm,p,t,m,ns) in enumerate(C):
    sel=np.where(ec==ci)[0];am[sel]=rho(m)*t+ns*1e-3
    mass[nm]=sum((dA[sel]*am[sel]).sum() for _,dA,_,_ in GP)*1e3
def ring(y,r,kg,tol=1.):
    """집중 질량을 고리에 고르게. S8 모서리 1, 가운데 2"""
    i=np.where((abs(X[:,1]-y)<tol)&(abs(rr-r)<tol))[0];assert len(i)==2*nt,(y,r,len(i));o=np.argsort(np.arctan2(X[i,2],X[i,0])%(2*np.pi-1e-6));w=np.ones(len(i));w[1::2]=2;w/=w.sum();return i[o],w*kg/1e3
yA=b1a[-1];y1f=b1f[-1];y2a=b2a[-1];y2f=b2f[-1];yT=C[-1][1][-1]
def near(ci,y):p=C[ci][1][::2];return p[np.argmin(abs(p[:,0]-y))]
RG=dict(nozzle1=(yA,90.),boss1=(y1f,8.),nozzle2=(y2a,14.),boss2=(y2f,4.),sep12=(near(CI['inter'],1370),14.),equip1=(near(CI['inter'],540),22.),equip2=(near(CI['fskirt'],2020),14.),clamp=(near(CI['fskirt'],2200),5.),aftring=(near(CI['aft'],-5000),10.),tip=(yT,4.5),saddle=(near(CI['fcyl'],2300),4.))
RN={}
for k,(p,kg) in RG.items():
    i,w=ring(p[0],p[1],kg);RN[k]=(i,w);mass[k]=kg
def vol(ci):
    p=C[ci][1];return abs(np.trapezoid(np.pi*p[:,1]**2,p[:,0]))
V1=sum(vol(CI[i]) for i in K1);V2=sum(vol(CI[i]) for i in K2);r1,r2=M1P/1e3/V1,M2P/1e3/V2
# 구조 질량을 절점으로
for N,dA,xg,n in GP:
    for k in range(8):np.add.at(mn,EL[:,k],N[k]*dA*am)
for i,w in RN.values():np.add.at(mn,i,w)
s1=[mass[k] for k in('aft',)+K1+('nozzle1','boss1','equip1','aftring')];hi=mass['inter'];s1=sum(s1)+hi+10;s2=sum(mass[k] for k in K2+('fskirt','cone','fr1','fr2','nozzle2','boss2','equip2','clamp'))+4
fair=sum(mass[k] for k in('fcyl','fnose','ftip','tipb','tip','saddle'));yc=lambda m,y:(m*y).sum()
tot=mn.sum()*1e3+M1P+M2P;cg=(1e3*(mn*X[:,1]).sum()+M1P*(-1850)+M2P*1625)/tot
info=dict(mass={k:round(v,2) for k,v in mass.items()},stage1_dry=s1,stage2_dry=s2,fairing=fair,skirt=mass['skirt'],total=tot,cg_y=cg,e1=s1/(s1+M1P),e2=s2/(s2+M2P),fill1=r1*1e12/1750,fill2=r2*1e12/1750)
# ---- 하중 경우
CASE1=np.isin(name,K1);CASE2=np.isin(name,K2);spring=False
def gas(p,sel,rings):
    traction(np.where(sel)[0],lambda x,n:p*n)
    for k,sg in rings:
        i,w=RN[k];rp=RG[k][0][1];F[i,1]+=sg*p*np.pi*rp*rp*w/w.sum()
def liquid(a,ay=0.):
    for sel,rh,rings in((CASE1,r1,(('nozzle1',-1),('boss1',1))),(CASE2,r2,(('nozzle2',-1),('boss2',1)))):
        traction(np.where(sel)[0],lambda x,n:(P['p0']+rh*a*(x[:,0]+R0))[:,None]*n)
        for k,sg in rings:i,w=RN[k];rp=RG[k][0][1];F[i,1]+=sg*(P['p0']+rh*a*R0)*np.pi*rp*rp*w/w.sum()
def propshear(a):
    """추진제 대체 질량의 관성을 통 벽에 전단으로(a: 3성분 함수)"""
    for nm,M in((K1[:3],M1P),(K2[:3],M2P)):
        sel=np.where(np.isin(name,nm))[0];A=sum(dA[sel].sum() for _,dA,_,_ in GP);traction(sel,lambda x,n:-a(x)*(M/1e3/A))
A=P['g']*G;fixY='hold';BK=''
if case in('spin','spinbrake','contact','inner'):
    k=dict(spin=1,spinbrake=1,contact=1.25,inner=.73)[case];F[:,0]+=mn*A*k;liquid(A*k);spring=True
    if case=='spinbrake':F[:,1]+=mn*3*G;propshear(lambda x:np.tile([0,-3*G,0],(len(x),1)))
elif case=='meop':gas(P['pm'],CASE1,(('nozzle1',-1),('boss1',1)));gas(P['pm2'],CASE2,(('nozzle2',-1),('boss2',1)))
elif case in('exit','burn'):
    # 공기력: 앞머리 접원뿔 근사 Cp, 받음각은 2 sin(2th) 성분. 치마 항력과 법선력은 aero/의 계수
    q=.5*1.12*2100.**2*1e-6 if case=='exit' else .10;al=np.radians(P['alpha']) if case=='exit' else np.radians(2.0);daf=P['daf'] if case=='exit' else 1.25
    fs=np.where(np.isin(name,['fcyl','fnose','ftip','tipb']))[0]
    def cp(x,n):
        s=np.clip(n[:,1],0,1);c=2.1*s**2+.6*s*0;up=-n[:,0]*np.cos(0)     # 바람이 -X 쪽에서 들어 올림
        return (c+2*2*s*np.sqrt(1-s*s)*al*up)*q*daf
    traction(fs,lambda x,n:-cp(x,n)[:,None]*n)
    i,w=RN['tip'];F[i,1]-=daf*q*1.84*np.pi*50**2*w/w.sum()
    Dn=F[:,1].sum()/daf/q/(np.pi*R0**2);info['cd_nose_model']=-Dn
    if case=='exit':
        i=np.where(name=='skirt')[0];Ask=2500*2*np.pi*R0;traction(i,lambda x,n:np.tile([0,-daf*q*(.175+.03+.03)*np.pi*R0**2/Ask,0],(len(x),1)))   # 치마 + 바닥 + 마찰
        cn=F[:,0].sum();tgt=daf*q*al*np.pi*R0**2   # 몸통 앞머리 CNa 2.5쯤, 치마 3.3
        traction(i,lambda x,n:np.tile([daf*q*al*3.3*np.pi*R0**2/Ask,0,0],(len(x),1)));info['CNa_nose_model']=cn/tgt
    else:
        T=(M1P/60*285*9.80665)*1e0*1.0;i,w=RN['nozzle1'];drop=M1P;F[i,1]+=T*daf*w/w.sum();info['thrust_kN']=T/1e3
    mp1=M1P if case=='exit' else 0.   # 연소 끝: 1단 추진제 없음(축 가속 최대)
    prop=np.zeros(NN)
    for nm,M in((K1[:3],mp1),(K2[:3],M2P)):
        sel=np.where(np.isin(name,nm))[0];AA=sum(dA[sel].sum() for _,dA,_,_ in GP)
        for N,dA,xg,n in GP:
            for kk in range(8):np.add.at(prop,EL[sel][:,kk],N[kk]*dA[sel]*(M/1e3/AA))
    mt=mn+prop
    if case=='burn':
        sk=np.unique(EL[name=='skirt']);sk=sk[X[sk,1]<-5001];mt[sk]=0.;F[sk]=0
    Mt=mt.sum();yc=(mt*X[:,1]).sum()/Mt;I=(mt*((X[:,1]-yc)**2)).sum();F0=F.sum(0);ax,ay=F0[0]/Mt,F0[1]/Mt;Mz=(F[:,0]*(X[:,1]-yc)-F[:,1]*X[:,0]).sum();al_=(Mz+0)/I
    F[:,0]-=mt*(ax+al_*(X[:,1]-yc));F[:,1]-=mt*ay;info.update(ax_g=ax/G,ay_g=ay/G,residual=[float(v) for v in F.sum(0)],rot_rad_s2=al_)
    # 대체 추진제의 X 모멘트(벽 전단 편차)는 남은 잔차로 확인
    fixY='free'
# ---- 받침 스프링(요람 안감, 압축만)
S=[];area=np.zeros(NN)
for N,dA,xg,n in GP:
    for k in range(8):np.add.at(area,EL[:,k],dA*(1/16 if k<4 else 3/16))
if spring:
    o=(abs(rr-R0)<1)&(ang<=P['arc']+.01);y=X[:,1];cr=(y>=-5000.1)&(y<=2358);pad=np.zeros(NN,bool)
    for yy in(-5740,-6500,-7260):pad|=(y<=yy+1)&(y>=yy-161)
    for i in np.where(o&(cr|pad))[0]:
        k=P['kc']*area[i]
        if P['rib']:k*=(3. if abs((y[i]+1650+3870)%180-90)>75 else .3)
        S.append([i,None,k])
    if P['sad']:
        ys=near(CI['fcyl'],2250)[0];yq=C[CI['sat']][1][:,0];
        for dy in(-2,0,2):
            kf=np.argmin(abs(C[CI['fcyl']][1][:,0]-ys))+dy;ksat=2*np.argmin(abs(yq[::2]-C[CI['fcyl']][1][kf,0]))
            for j in range(2*nt):
                if min(th[j],2*np.pi-th[j])<=np.pi/3+.01:S.append([key[(round(yq[ksat],2),215.,j)],key[(round(C[CI['fcyl']][1][kf,0],2),400.,j)],P['ksad']*P['h']*215*np.pi/nt])
info.update(nodes=NN,elements=len(EL),springs=len(S),applied=[float(v) for v in F.sum(0)])
f6=lambda v:'%.5e'%v
def write(act,buck):
    L=['*HEADING','vehicle','*NODE,NSET=NALL']+['%d,%s,%s,%s'%(i+1,*map(f6,x)) for i,x in enumerate(X)];ng=NN
    gl=[]
    for n,(i,j,k) in enumerate(S):
        if j is None:
            ng+=1;u=np.array([X[i,0],0,X[i,2]])/rr[i];L.append('%d,%s,%s,%s'%(ng,*map(f6,X[i]+100*u)));gl.append(ng)
        else:gl.append(j+1)
    for ci,c in enumerate(C):
        L.append('*ELEMENT,TYPE=S8R,ELSET=%s'%c[0]);L+=['%d,'%(e+1)+','.join(str(v+1) for v in EL[e]) for e in np.where(ec==ci)[0]]
    Ex,Eh,nu,Gx,_=props(CASE);Eq=props(QI)   # ccx 껍데기 재료축: 1 축, 2 둘레, 3 두께(내압 손계산과 맞춰 확인)
    L+=['*MATERIAL,NAME=CASE','*ELASTIC,TYPE=ENGINEERING CONSTANTS',','.join(f6(v) for v in(Ex,Eh,9e3,nu,.3,.3,Gx,4.5e3))+',','4.5e3,294.','*MATERIAL,NAME=QI','*ELASTIC','%s,%s'%(f6(Eq[0]),f6(Eq[2])),'*MATERIAL,NAME=AL','*ELASTIC','70000.,0.33','*MATERIAL,NAME=TI','*ELASTIC','110000.,0.31','*ORIENTATION,NAME=CYL,SYSTEM=CYLINDRICAL','0.,0.,0.,0.,1000.,0.']
    for c in C:L+=['*SHELL SECTION,ELSET=%s,MATERIAL=%s'%(c[0],c[3])+(',ORIENTATION=CYL' if c[3]=='CASE' else ''),f6(c[2])]
    e=len(EL);grp={}
    for n,(i,j,k) in enumerate(S):
        if act[n]:grp.setdefault(f6(k),[]).append(n)
    for gi,(k,ns) in enumerate(grp.items()):       # 같은 강성끼리 묶음
        L.append('*ELEMENT,TYPE=SPRINGA,ELSET=S%d'%gi)
        for n in ns:e+=1;L.append('%d,%d,%d'%(e,S[n][0]+1,gl[n]))
        L+=['*SPRING,ELSET=S%d'%gi,'',k]
    L+=['*BOUNDARY'];at=lambda y,a:np.argsort(abs(X[:,1]-y)+abs(ang-a)+1e6*(abs(rr-R0)>1))[0]+1;L+=['%d,3,3'%at(y,a) for y,a in((-5000,0),(900,0),(-5000,180))]
    for n,(i,j,k) in enumerate(S):
        if j is None:L.append('%d,1,3'%gl[n])
    if fixY=='hold':
        d=abs(X[:,1]+7395)+abs(ang-107)*7+1e6*(abs(rr-R0)>1);L+=['%d,2,2'%(i+1) for i in np.argsort(d)[:12]]
        if not spring:L+=['%d,1,1'%(np.argsort(abs(X[:,1]-y)+abs(ang-180)+1e6*(abs(rr-R0)>1))[0]+1) for y in(-5000,900)]
    else:
        pick=[np.argsort(abs(X[:,1]-y)+abs(ang-a)+1e6*(abs(rr-R0)>1))[0]+1 for y,a in((-4100,0),(1400,0))];L+=['%d,1,2'%pick[0],'%d,1,1'%pick[1]]
    cl=['*CLOAD']+['%d,%d,%s'%(i+1,d+1,f6(F[i,d])) for i in range(NN) for d in range(3) if abs(F[i,d])>1e-9]
    if buck:L+=['*STEP','*BUCKLE','4,1e-3,40']+cl+['*NODE FILE','U','*END STEP']
    else:L+=['*STEP','*STATIC']+cl+['*NODE PRINT,NSET=NALL','U','*NODE FILE','U','*EL FILE','E,S','*END STEP']
    open(W+TAG+'.inp','w').write('\n'.join(L)+'\n')
def solve():
    r=subprocess.run(['ccx',TAG],cwd=W,env=dict(os.environ,OMP_NUM_THREADS='1',CCX_NPROC_STIFFNESS='1'),capture_output=True,text=True);open(W+TAG+'.log','w').write(r.stdout+r.stderr)
    if 'ERROR' in r.stdout:print('\n'.join([l for l in r.stdout.split('\n') if 'ERROR' in l][:5]))
def readU():
    U=np.zeros((NN,3))
    for l in open(W+TAG+'.dat'):
        p=l.split()
        if len(p)==4 and p[0].isdigit() and int(p[0])<=NN:U[int(p[0])-1]=[float(v) for v in p[1:]]
    return U
act=np.ones(len(S),bool)
for it in range(14 if S else 1):
    write(act,0);solve();U=readU()
    if not S:break
    ii=np.array([s[0] for s in S]);ur=(U[ii,0]*X[ii,0]+U[ii,2]*X[ii,2])/rr[ii];jj=np.array([-1 if s[1] is None else s[1] for s in S]);m=jj>=0;ur[m]-=(U[jj[m],0]*X[jj[m],0]+U[jj[m],2]*X[jj[m],2])/rr[jj[m]]
    new=ur>0;ch=int((new!=act).sum());print('접촉 반복',it,'바뀐 스프링',ch,flush=True)
    if ch<=max(2,len(S)//1500) or (it>5 and ch<len(S)//100):break
    act=new
if S:
    k=np.array([s[2] for s in S]);fc=k*np.maximum(ur,0);info['cradle_force_x_kN']=sum(fc[q]*X[ii[q],0]/rr[ii[q]] for q in range(len(S)) if jj[q]<0)/1e3;info['saddle_force_x_kN']=sum(fc[q]*X[ii[q],0]/rr[ii[q]] for q in range(len(S)) if jj[q]>=0)/1e3;pr=[(round(a),round(float(max([fc[q]/area[ii[q]] for q in range(len(S)) if jj[q]<0 and abs(ang[ii[q]]-a)<4 and -3400<X[ii[q],1]<-300] or [0])),2)) for a in range(0,181,15)];info['pressure_by_angle']=pr;yb=np.arange(-7500,2521,180.);h=np.zeros(len(yb)-1);qq=[q for q in range(len(S)) if jj[q]<0];np.add.at(h,np.clip(((X[ii[qq],1]+7500)//180).astype(int),0,len(h)-1),fc[qq]*X[ii[qq],0]/rr[ii[qq]]);info['line_load_kN_per_180mm']=[(round(float(a)),round(float(b)/1e3,1)) for a,b in zip(yb,h)];info['pad_pressure_max']=float((fc[~m]/area[ii[~m]]).max())
# ---- 결과: 확장된 3D 절점의 변형률을 축/둘레로 돌려 섬유 방향 변형률을 봄
def frd():
    nd={};el={};blk=[];mode=None
    for l in open(W+TAG+'.frd'):
        if l[:6]=='    2C':mode='n';continue
        if l[:6]=='    3C':mode='e';continue
        if l[:3]==' -3':mode=None;continue
        if l[:3]==' -4':cur=l.split()[1];mode='r';blk.append((cur,{}));continue
        if l[:3]==' -5':continue
        if mode=='n' and l[:3]==' -1':nd[int(l[3:13])]=[float(l[13+12*i:25+12*i]) for i in range(3)]
        elif mode=='e':
            if l[:3]==' -1':ce=int(l[3:13]);el[ce]=[]
            elif l[:3]==' -2':el[ce]+=[int(v) for v in l[3:].split()]
        elif mode=='r' and l[:3]==' -1':blk[-1][1][int(l[3:13])]=[float(l[13+12*i:25+12*i]) for i in range((len(l.rstrip())-13)//12)]
    return nd,el,blk
nd,el,blk=frd();B={};[B.__setitem__(a,b) for a,b in blk if a not in B];ids=np.array(sorted(nd));XX=np.array([nd[i] for i in ids]);ix={k:n for n,k in enumerate(ids)}
EE=np.array([B['TOSTRAIN'].get(i,[0]*6) for i in ids]);ST=np.array([B['STRESS'].get(i,[0]*6) for i in ids]);UU=np.array([B['DISP'].get(i,[0]*3)[:3] for i in ids])
def ten(v):xx,yy,zz,xy,yz,zx=v.T;return np.stack([np.stack([xx,xy,zx],1),np.stack([xy,yy,yz],1),np.stack([zx,yz,zz],1)],1)
T=ten(EE);res={}
for ci,c in enumerate(C):
    if c[0]=='sat':continue
    k=np.unique([ix[n] for e in np.where(ec==ci)[0] for n in el.get(e+1,[])]).astype(int);x=XX[k];r=np.hypot(x[:,0],x[:,2]);p=c[1];sl=np.gradient(p[:,1])/np.hypot(np.gradient(p[:,1]),np.gradient(p[:,0]));o=np.argsort(p[:,0]);
    sr=np.interp(x[:,1],p[o,0],sl[o]);cy=np.sqrt(1-sr**2)*np.sign(p[-1,0]-p[0,0]);er=np.c_[x[:,0]/r,0*r,x[:,2]/r];et=np.c_[-x[:,2]/r,0*r,x[:,0]/r];em=er*sr[:,None]+np.c_[0*r,cy,0*r]
    mm=np.einsum('ni,nij,nj->n',em,T[k],em);hh=np.einsum('ni,nij,nj->n',et,T[k],et);mh=np.einsum('ni,nij,nj->n',em,T[k],et)
    best=0;bw=None;lo=0;hiS=0
    for a in((90,18,-18,45,-45) if c[3]=='CASE' else(0,90,45,-45)):
        cc,ss=np.cos(np.radians(a)),np.sin(np.radians(a));f=mm*cc*cc+hh*ss*ss+2*mh*cc*ss;hiS=max(hiS,f.max());lo=min(lo,f.min());w=np.argmax(abs(f))
        if abs(f[w])>best:best=abs(f[w]);bw=(a,[round(float(v)) for v in x[w]],f[w])
    res[c[0]]=dict(t=c[2],fiber_max=float(hiS),fiber_min=float(lo),at=bw[1],ply=bw[0],shear=float(2*abs(mh).max()),umax=float(np.linalg.norm(UU[k],axis=1).max()))
info['parts']=res;info['stations']=[[round(y),*[round(float(UU[np.argmin(abs(XX[:,1]-y)+abs(XX[:,0]-R0*np.cos(t))+abs(XX[:,2]-R0*np.sin(t)))][d]),2) for t in(0,np.pi) for d in(0,1)]] for y in(-7400,-4100,-1850,400,1400,2200,2400)];info['u_max']=float(np.linalg.norm(UU,axis=1).max())
if P['buck']:
    write(act,1);solve();d=open(W+TAG+'.dat').read().split('\n');q=[l.split() for l in d if len(l.split())==2 and l.split()[0].isdigit()];info['buckling']=[float(v[1]) for v in q[:4]]
    nd,el,blk=frd();mode=[b for a,b in blk if a=='DISP'][-4:][0] if blk else {};v=max(mode,key=lambda i:np.linalg.norm(mode[i][:3]));info['mode1_at']=[round(c) for c in nd[v]]
info['P']=P;json.dump(info,open(TAG+'.json','w'),ensure_ascii=False,indent=1)
print(json.dumps({k:v for k,v in info.items() if k not in('P','parts')},ensure_ascii=False))
for k,v in res.items():print('%-7s t%.1f 섬유 %+.2f / %+.2f e-3 전단 %.2f e-3 @%s ply%s u %.1f'%(k,v['t'],v['fiber_max']*1e3,v['fiber_min']*1e3,v['shear']*1e3,v['at'],v['ply'],v['umax']))
