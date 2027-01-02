"""매달린 묶음 6자유도 시간 적분 (24인치 dyn.py 를 바탕으로 스프링 4개로 일반화): 스프링, 마찰 댐퍼 4, 벨로즈, 도는 편심, 자이로.
질량·관성은 CAD STEP 에서. 결과: 흔들림 (과도·정상), 바닥 힘, 베어링 반력·수명 (FEA 입력)."""
import json,math,os,sys,numpy as np,cadquery as cq
from numba import njit
from multiprocessing import Pool
from spec import *
H0=os.path.dirname(os.path.abspath(__file__)); J=json.load(open(H0+'/cad/parts.json')); GEO=json.load(open(H0+'/cad/geo.json'))
def props(gs):
    m=0;c=np.zeros(3);I=np.zeros((3,3));L=[]
    for n,v in J.items():
        if v['g'] not in gs: continue
        s=cq.importers.importStep(f'{H0}/cad/parts/{n}.step').val(); Vv=s.Volume(); mm=v['m']
        L.append((mm,np.array(s.Center().toTuple()),np.array(cq.Shape.matrixOfInertia(s))*mm/Vv))
    m=sum(a for a,_,_ in L); c=sum(a*b for a,b,_ in L)/m
    for a,b,M in L: d=b-c; I+=M+a*(d@d*np.eye(3)-np.outer(d,d))
    return m,c/1000,I*1e-6
SPT,SPB,DT,DB=[np.array(GEO[k])/1000 for k in ('SPT','SPB','DMT','DMB')]
GK=np.array([CX,50.,CZ])/1000; AX=np.array([CX,0,CZ])/1000; YB=np.array([BF['y0']+BF['B']/2,BR['y0']+BR['B']/2])/1000
@njit(cache=True)
def run(T,dt,tp,wp,M,Mi,Ii,Jp,c,mu,ru,yu,sp,sb,L0,ks,dmt,dmb,Fd,kg,cg,gk,ax,pts,mr,rr,Jr,yb,every,gd,ff):
    n=int(T/dt); x=np.zeros(6); v=np.zeros(6); ph=0.0; nS=sp.shape[0]
    pk=np.zeros(4); eng=np.zeros(4)
    for j in range(4): d=dmb[j]-dmt[j]; pk[j]=np.sqrt((d*d).sum())
    out=np.zeros((n//every+1,1+12+pts.shape[0]*3)); k=0; g=np.array([0.,0.,-9.81]); pb=np.array([ax[0],yb,ax[2]])
    for i in range(n):
        t=i*dt; w=np.interp(t,tp,wp); al=(np.interp(t+1e-3,tp,wp)-w)/1e-3
        X=x.copy();Vv=v.copy(); a=np.zeros(6)
        for st in range(2):
            F=M*g; N=np.zeros(3); foot=np.zeros(3); th=X[3:];om=Vv[3:]
            for j in range(nS):
                r=sp[j]-c; p=sp[j]+X[:3]+np.cross(th,r); d=sb[j]-p; L=np.sqrt((d*d).sum()); f=ks*(L-L0[j])*d/L; F=F+f; N=N+np.cross(r,f); foot=foot-f
            for j in range(4):
                r=dmt[j]-c; p=dmt[j]+X[:3]+np.cross(th,r); d=dmb[j]-p; L=np.sqrt((d*d).sum()); u=d/L; vr=((Vv[:3]+np.cross(om,r))*u).sum(); 
                if st==0:
                    eng[j]=0.0
                    if L-pk[j]>gd: pk[j]=L-gd; eng[j]=1.0
                    elif L-pk[j]<-gd: pk[j]=L+gd; eng[j]=1.0
                f=-(Fd if eng[j]>0 else ff)*np.tanh(vr/0.01)*u
                F=F+f; N=N+np.cross(r,f); foot=foot-f
            r=gk-c; q=X[:3]+np.cross(th,r); vq=Vv[:3]+np.cross(om,r); f=-kg*q-cg*vq; F=F+f; N=N+np.cross(r,f); foot=foot-f
            s,co=np.sin(ph),np.cos(ph); er=np.array([co,0.,-s]); et=np.array([-s,0.,-co])
            fu=mu*ru*(w*w*er-al*et)+mu*g; ru_=np.array([ax[0]+ru*co,yu,ax[2]-ru*s])-c; F=F+fu; N=N+np.cross(ru_,fu)
            N=N-np.cross(om,np.array([0.,Jp*w,0.]))
            a[:3]=F*Mi; a[3:]=Ii@N
            if st==0: X=x+0.5*dt*v; Vv=v+0.5*dt*a; ph+=0.5*w*dt
        v=v+dt*a; x=x+dt*Vv; ph+=0.5*w*dt
        if i%every==0:
            out[k,0]=w; ar=a[:3]+np.cross(a[3:],rr-c); Fb=mr*(ar-g)-fu
            Nb=Jr*a[3:]+np.cross(rr-pb,mr*(ar-g))-np.cross(ru_+c-pb,fu)+np.cross(v[3:],np.array([0.,Jp*w,0.])); Nb[1]=0
            out[k,1:4]=Fb; out[k,4:7]=Nb; out[k,7:10]=foot; out[k,10:13]=x[:3]
            for j in range(pts.shape[0]): out[k,13+3*j:16+3*j]=x[:3]+np.cross(x[3:],pts[j]-c)
            k+=1
    return out[:k]
q=lambda *p: [v/1000 for v in p]
PTS=np.array([q(CX+R_TB+16,Y_TS,CZ),q(CX-R_TB-16,Y_TS,CZ),q(CX+R_TB,Y_TF,CZ),q(CX-R_TB,Y_TF,CZ),q(CX,CWT_Y0,CZ+CWT_H),q(CX,Y_TF-14,CZ+R_TO),q(CX,Y_BELT+10,CZ),q(CX,Y_BELT,CZ-PUL_R),q(MOT[0]+60,700,MOT[1]),q(CX,Y_TF,CZ-334),q(CX-113,CWT_Y0,CZ+CWT_H)])
NM=['수조 오른 둘레','수조 왼 둘레','앞 오른','앞 왼','윗 추','앞 입','축 끝','풀리 아래','모터 오른','히터통 아래','윗추 앞왼']
def pr():
    f=H0+'/calc/props.json'
    if os.path.exists(f) and os.path.getmtime(f)>os.path.getmtime(H0+'/cad/parts.json'):
        d=json.load(open(f)); return [(a[0],np.array(a[1]),np.array(a[2])) for a in d]
    d=[props('MB'),props('R')]; json.dump([[a,b.tolist(),c.tolist()] for a,b,c in d],open(f,'w')); return d
def comb(*A):
    m=sum(a[0] for a in A); c=sum(a[0]*a[1] for a in A)/m; I=np.zeros((3,3))
    for a in A: d=a[1]-c; I+=a[2]+a[0]*(d@d*np.eye(3)-np.outer(d,d))
    return m,c,I
def case(mu,yu,nmax,load_dry,wet=0.6,Fd=F_DMP,ks=K_SPR,dt=2.5e-4,extra=None):
    (mt,ct,It),(mr,cr,Ir)=PR; ml=load_dry*(1+wet); LD=(Y_DB-Y_DF)/1000; rl=.225 if load_dry>12 else .255; yl=(Y_DF+Y_DB)/2000
    IL=np.diag([ml*rl**2/2+ml*LD**2/12,ml*rl**2,ml*rl**2/2+ml*LD**2/12]); cl=np.array([AX[0],yl,AX[2]]); R=comb((mr,cr,Ir),(ml,cl,IL))
    G=comb((mt,ct,It),R,(mu,np.array([AX[0],yu,AX[2]]),np.eye(3)*mu*.03)); E=comb((mt,ct,It),(mr,cr,Ir))
    L=np.linalg.norm(SPB-SPT,axis=1); u=(SPB-SPT)/L[:,None]
    # 빈 상태에서 CAD 높이·기울기 0 이 되게 앞·뒤 스프링 몫을 나눔 (앞뒤 스프링의 처음 길이를 다르게)
    y1,y2=SPT[0,1],SPT[1,1]; lam=(y2-E[1][1])/(y2-y1); sh=np.array([lam if abs(p[1]-y1)<1e-6 else 1-lam for p in SPT])/2
    L0=L-E[0]*9.81*sh/u[:,2]/ks
    up=(nmax-400)/25; t3=7+(min(nmax,400)-90)/30.; tp=np.array([0,2,7,t3,t3+max(up,.01),t3+max(up,.01)+60]); T=tp[4]+5
    wp=np.array([0,90,90,min(nmax,400),nmax,nmax])*2*math.pi/60
    o=run(T,dt,tp,wp,G[0],1/G[0],np.linalg.inv(G[2]),R[2][1,1],G[1],mu,R_DR/1000,yu,SPT,SPB,L0,ks,DT,DB,Fd,np.array([1800.,3500.,1800.]),18.,GK,AX,PTS,R[0],R[1],np.diag(R[2]).copy(),YB[0],4,GAP_D/1000,F_FREE)
    return o,G,R,sh
def one(kv):
    k,a=kv; o,G,R,sh=case(*a); rpm=o[:,0]*60/2/math.pi; n=len(o); st=o[n-3000:]
    D=o[:,13:].reshape(n,-1,3)*1000; i2=o[:,0]>1; mx=D[i2].max(0); mn=D[i2].min(0); pk=int(np.abs(D[:,0,0]-D[:,0,0].mean()).argmax())
    F=st[:,1:4]; N=st[:,4:7]; span=YB[1]-YB[0]; r2=np.stack([-N[:,2]/span,0*N[:,0],N[:,0]/span],1); r1=F-r2
    f1,f2=np.linalg.norm(r1[:,[0,2]],axis=1),np.linalg.norm(r2[:,[0,2]],axis=1); foot=np.abs(st[:,9]-st[:,9].mean()).max(); i=i2&(rpm>90); ft=np.abs(o[i,9]-o[i,9].mean()).max()
    r=dict(M=G[0],cg_y=G[1][1],share=sh.tolist(),dx=[float(min(mn[:,0])),float(max(mx[:,0]))],pts={NM[j]:[[round(float(mn[j,c]),1),round(float(mx[j,c]),1)] for c in range(3)] for j in range(len(NM))},peak_rpm=float(rpm[pk]),steady_amp_mm=float(np.ptp(st[:,13])*500),brg_front=[float(f1.mean()),float(f1.max())],brg_rear=[float(f2.mean()),float(f2.max())],foot_N=float(foot),foot_trans_N=float(ft))
    r['L10h']=[float((BF['C']/f1.mean())**3*1e6/60/a[2]),float((BR['C']/f2.mean())**3*1e6/60/a[2])]
    txt=f"{k} | M {G[0]:.1f} CGy {G[1][1]*1000:.0f} 스프링 앞/뒤 {sh[0]*2:.2f}/{sh[1]*2:.2f} | x {min(mn[:,0]):.1f}~{max(mx[:,0]):.1f} y {mn[:,1].min():.1f}~{mx[:,1].max():.1f} z {mn[:,2].min():.1f}~{mx[:,2].max():.1f} @ {rpm[pk]:.0f} rpm | 정상 ±{r['steady_amp_mm']:.2f} | 베어링 앞 {f1.mean():.0f} 뒤 {f2.mean():.0f} N L10 {r['L10h'][0]:.0f}/{r['L10h'][1]:.0f} h | 바닥 ±{foot:.0f} (과도 {ft:.0f}) N"
    # 점별 극값 순간의 강체 자세 (t, 회전) -> 간섭 검사용
    idx=np.flatnonzero(i2); W=np.abs(D[idx].reshape(len(idx),-1)); ps=set()
    for c in range(D.shape[1]*3):
        v=D[idx].reshape(len(idx),-1)[:,c]; ps|={int(idx[v.argmax()]),int(idx[v.argmin()])}
    A=np.zeros((len(PTS)*3,6))
    for n_,p in enumerate(PTS*1000):
        A[3*n_:3*n_+3,:3]=np.eye(3); A[3*n_:3*n_+3,3:]=[[0,p[2],-p[1]],[-p[2],0,p[0]],[p[1],-p[0],0]]
    r['poses']=[np.linalg.lstsq(A,D[q_].reshape(-1),rcond=None)[0].tolist() for q_ in sorted(ps)]
    if k[0] in 'AE': np.save(f'{H0}/calc/dyn_{k[0]}.npy',np.c_[np.arange(n)[::10]*1e-3,rpm[::10],D[::10,0,:],D[::10,4,:]])
    return k,r,txt
PR=pr()
yf,ym,yb_=(Y_DF+25)/1000,(Y_DF+Y_DB)/2000,(Y_DB-25)/1000
CS={'A 0.30kg 앞 1300 9kg':(.3,yf,1300,9),'B 0.30kg 앞 1300 25kg':(.3,yf,1300,25),'C 0.30kg 뒤 1300 2kg':(.3,yb_,1300,2),'D 0.50kg 앞 1000 9kg':(.5,yf,1000,9),'E 0.80kg 앞 600 9kg':(.8,yf,600,9),'F 0.80kg 가운데 600 3kg':(.8,ym,600,3),'G 0.60kg 앞 1300 (감지 고장 2배) 2kg':(.6,yf,1300,2),'H 0.80kg 뒤 600 25kg':(.8,yb_,600,25)}
if __name__=='__main__':
    print('수조 묶음',round(PR[0][0],1),'회전체',round(PR[1][0],1),'중심 y',PR[0][1][1].round(3),PR[1][1][1].round(3)); res={}
    with Pool(4) as po:
        for k,r,t in po.imap(one,list(CS.items()),1): res[k]=r; print(t)
    json.dump(res,open(H0+'/calc/dyn.json','w'),ensure_ascii=False,indent=1)
