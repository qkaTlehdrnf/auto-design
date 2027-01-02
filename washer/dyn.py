"""매달린 묶음 6자유도 시간 적분: 두 스프링 + 마찰 댐퍼 4 + 벨로즈, 도는 편심, 자이로. 질량·관성은 CAD STEP 에서.
결과: 흔들림(과도·정상), 바닥에 가는 힘, 베어링 반력 (FEA 입력)."""
import json,math,os,numpy as np,cadquery as cq
from numba import njit
from spec import *
H0=os.path.dirname(os.path.abspath(__file__)); J=json.load(open(H0+'/cad/parts.json'))
def props(gs):
    m=0;c=np.zeros(3);I=np.zeros((3,3));L=[]
    for n,v in J.items():
        if v['g'] not in gs: continue
        s=cq.importers.importStep(f'{H0}/cad/parts/{n}.step').val(); V=s.Volume(); mm=v['m']
        g=np.array(s.Center().toTuple()); M=np.array(cq.Shape.matrixOfInertia(s))*mm/V; L.append((mm,g,M))
    m=sum(a for a,_,_ in L); c=sum(a*b for a,b,_ in L)/m
    for a,b,M in L: d=b-c; I+=M+a*(d@d*np.eye(3)-np.outer(d,d))
    return m,c/1000,I*1e-6
mt,ct,It=props('MB'); mr,cr,Ir=props('R')
SPT=[(CX+284*math.cos(math.radians(a)),Y_SP,CZ+284*math.sin(math.radians(a))) for a in (40,140)]
SPB=[(CX+272,Y_SP,806.),(CX-272,Y_SP,806.)]
DT=[];DB=[]
for a in (232,308):
    for y in Y_DM:
        x,z=CX+282*math.cos(math.radians(a)),CZ+282*math.sin(math.radians(a)); DT.append((x,y,z)); DB.append((x+(-52 if a<270 else 52),y,52.))
SPT,SPB,DT,DB=[np.array(q)/1000 for q in (SPT,SPB,DT,DB)]
@njit(cache=True)
def run(T,dt,tp,wp,M,Mi,Ii,I,Jp,c,mu,ru,yu,sp,sb,L0,ks,dmt,dmb,Fd,kg,cg,pts,mr,rr,Jr,every,gap,FL):
    n=int(T/dt); x=np.zeros(6); v=np.zeros(6); ph=0.0
    out=np.zeros((n//every+1,1+12+pts.shape[0]*3)); k=0
    g=np.array([0.,0.,-9.81])
    sl=np.zeros(4); Lq=np.zeros(4); first=True
    for j in range(4):
        d=dmb[j]-dmt[j]; sl[j]=np.sqrt((d*d).sum())
    for i in range(n):
        t=i*dt; w=np.interp(t,tp,wp); al=(np.interp(t+1e-3,tp,wp)-w)/1e-3
        X=x.copy();Vv=v.copy(); a=np.zeros(6)
        for st in range(2):   # 중점법
            F=M*g; N=np.zeros(3); foot=np.zeros(3)
            th=X[3:];om=Vv[3:]
            for j in range(2):
                r=sp[j]-c; p=sp[j]+X[:3]+np.cross(th,r); d=sb[j]-p; L=np.sqrt((d*d).sum()); f=ks*(L-L0[j])*d/L; F=F+f; N=N+np.cross(r,f); foot=foot-f
            for j in range(4):
                r=dmt[j]-c; p=dmt[j]+X[:3]+np.cross(th,r); d=dmb[j]-p; L=np.sqrt((d*d).sum()); u=d/L; vr=((Vv[:3]+np.cross(om,r))*u).sum(); Lq[j]=L; e=L-sl[j]; eng=(e>=gap-1e-9 and vr<0) or (e<=-gap+1e-9 and vr>0); f=-(Fd if eng else FL)*np.tanh(vr/0.02)*u; F=F+f; N=N+np.cross(r,f); foot=foot-f
            r=np.array([c[0]*0+0.3,0.05,0.44])-c; q=X[:3]+np.cross(th,r); vq=Vv[:3]+np.cross(om,r); f=-kg*q-cg*vq; F=F+f; N=N+np.cross(r,f); foot=foot-f
            s,co=np.sin(ph),np.cos(ph); er=np.array([co,0.,-s]); et=np.array([-s,0.,-co])
            fu=mu*ru*(w*w*er-al*et)+mu*g; ru_=np.array([0.3+ru*co,yu,0.44-ru*s])-c; F=F+fu; N=N+np.cross(ru_,fu)
            N=N-np.cross(om,np.array([0.,Jp*w,0.]))
            a[:3]=F*Mi; a[3:]=Ii@N
            if st==0:
                X=x+0.5*dt*v; Vv=v+0.5*dt*a; ph+=0.5*w*dt
        for j in range(4): sl[j]=min(max(sl[j],Lq[j]-gap),Lq[j]+gap)
        v=v+dt*a; x=x+dt*Vv; ph+=0.5*w*dt
        if i%every==0:
            out[k,0]=w
            # 베어링이 회전체에 주는 힘·모멘트 (앞 베어링 자리 기준)
            ar=a[:3]+np.cross(a[3:],rr-c); Fb=mr*(ar-g)-fu
            pb=np.array([0.3,0.4835,0.44]); al3=a[3:]; 
            Nb=Jr*al3+np.cross(rr-pb,mr*(ar-g))-np.cross(ru_+c-pb,fu)+np.cross(x[3:]*0+v[3:],np.array([0.,Jp*w,0.])); Nb[1]=0
            out[k,1:4]=Fb; out[k,4:7]=Nb; out[k,7:10]=foot; out[k,10:13]=x[:3]
            for j in range(pts.shape[0]):
                out[k,13+3*j:16+3*j]=x[:3]+np.cross(x[3:],pts[j]-c)
            k+=1
    return out[:k]
PTS=np.array([[.3+.278,.28,.44],[.3-.278,.28,.44],[.3+.265,.10,.44],[.3-.265,.10,.44],[.3,.19,.815],[.3,.072,.44],[.3,.57,.44],[.3,.57,.295],[.492,.49,.106],[.3,.12,.126],[.208,.12,.815]])
NM=['수조 오른 둘레','수조 왼 둘레','앞 오른','앞 왼','윗 추','앞 입','축 끝','풀리 아래','모터 아래','히터통 아래','윗추 앞왼']
def case(mu,yu,nmax,load_dry,wet=0.6,Fd=F_DMP,ks=K_SPR,T=None,dt=2.5e-4,water=0,ramp=30.,gap=GAP_D,FL=F_LOW):
    ml=load_dry*(1+wet); rl=.19; yl=(Y_DF+Y_DB)/2000
    IL=np.diag([ml*rl**2/2+ml*.355**2/12,ml*rl**2,ml*rl**2/2+ml*.355**2/12])
    def comb(*A):
        m=sum(a[0] for a in A); c=sum(a[0]*a[1] for a in A)/m; I=np.zeros((3,3))
        for a in A: d=a[1]-c; I+=a[2]+a[0]*(d@d*np.eye(3)-np.outer(d,d))
        return m,c,I
    cl=np.array([.3,yl,.44]); R=comb((mr,cr,Ir),(ml,cl,IL)); 
    if water: pass
    G=comb((mt,ct,It),R,(mu,np.array([.3,yu,.44]),np.zeros((3,3))+np.eye(3)*mu*.03))
    E=comb((mt,ct,It),(mr,cr,Ir))
    L=np.linalg.norm(SPB-SPT,axis=1); u=(SPB-SPT)/L[:,None]; L0=L-E[0]*9.81/2/u[:,2]/ks   # 빈 상태에서 CAD 높이
    up=(nmax-400)/25; tp=np.array([0,2,7,7+ (min(nmax,400)-90)/ramp, 7+(min(nmax,400)-90)/ramp+max(up,.01),60.]); T=T or tp[4]+6
    wp=np.array([0,90,90,min(nmax,400),nmax,nmax])*2*math.pi/60
    o=run(T,dt,tp,wp,G[0],1/G[0],np.linalg.inv(G[2]),G[2],R[2][1,1],G[1],mu,R_DR/1000,yu,SPT,SPB,L0,ks,DT,DB,Fd,np.array([1500.,3000.,1500.]),15.,PTS,R[0],R[1],np.diag(R[2]),4,gap,FL)
    return o,G,R
if __name__=='__main__':
    print('수조 묶음',round(mt,1),'회전체',round(mr,1),'중심 y',ct[1],cr[1]); res={}; POSE=[]; T_OUT=1e-3
    yf,ym,yb=.116,.2735,.431
    CS={'A 0.25kg 앞 1400 10kg':(.25,yf,1400,10),'B 0.25kg 앞 1400 2kg':(.25,yf,1400,2),'C 0.35kg 가운데 1400 2kg':(.35,ym,1400,2),'D 0.35kg 뒤 1400 2kg':(.35,yb,1400,2),'E 0.40kg 앞 600 2kg':(.4,yf,600,2),'F 0.40kg 가운데 600 10kg':(.4,ym,600,10),'G 0.50kg 앞 1400 (감지 고장) 2kg':(.5,yf,1400,2)}
    for k,a in CS.items():
        o,G,R=case(*a); rpm=o[:,0]*60/2/math.pi; n=len(o); st=o[int(n-3000):]; q0=o[(rpm>85)&(rpm<91)][-500:].mean(0)
        D=o[:,13:].reshape(n,-1,3)*1000; base=D[0]*0; i2=np.arange(n)*T_OUT>4.0   # 첫 4초는 빨래를 갑자기 얹은 계산상 튐이라 뺌
        mx=D[i2].max(0); mn=D[i2].min(0)
        for q in {int(x) for x in np.r_[D[i2].reshape(i2.sum(),-1).argmax(0),D[i2].reshape(i2.sum(),-1).argmin(0)]}: POSE.append((k,float(rpm[i2][q]),D[i2][q].tolist()))
        pk=int(np.abs(D[:,0,0]-D[:,0,0].mean()).argmax())
        F=st[:,1:4]; N=st[:,4:7]; span=(BR['y0']+BR['B']/2-BF['y0']-BF['B']/2)/1000
        # 뒤 베어링 반력 r2, 앞 r1 (앞 베어링 자리 모멘트 = (0,span,0) x r2)
        r2=np.stack([-N[:,2]/span,0*N[:,0],N[:,0]/span],1); r1=F-r2
        f1,f2=np.linalg.norm(r1[:,[0,2]],axis=1),np.linalg.norm(r2[:,[0,2]],axis=1)
        foot=np.abs(st[:,9]-st[:,9].mean()).max()
        res[k]=dict(M=G[0],dx=[float(min(mn[:,0])),float(max(mx[:,0]))],pts={NM[j]:[[round(float(mn[j,c]),1),round(float(mx[j,c]),1)] for c in range(3)] for j in range(len(NM))},peak_rpm=float(rpm[pk]),steady_amp_mm=float(np.ptp(st[:,13])*500),brg_front=[float(f1.mean()),float(f1.max())],brg_rear=[float(f2.mean()),float(f2.max())],foot_N=float(foot))
        L1=(BF['C']/f1.mean())**3*1e6/60/a[2]; L2=(BR['C']/f2.mean())**3*1e6/60/a[2]; res[k]['L10h']=[float(L1),float(L2)]
        print(k,'| M %.1f'%G[0],'| 옆 (수조 둘레)',[round(float(mn[:4,0].min()),1),round(float(mx[:4,0].max()),1)],'윗추',[round(float(mn[4,0]),1),round(float(mx[4,0]),1)],'공진 %.0f rpm'%rpm[pk],'| 앞뒤 y',round(mn[:,1].min(),1),round(mx[:,1].max(),1),'| z',round(mn[:,2].min(),1),round(mx[:,2].max(),1),'| 정상 ±%.2f'%res[k]['steady_amp_mm'],'| 베어링 앞 %.0f 뒤 %.0f N, L10 %.0f/%.0f h'%(f1.mean(),f2.mean(),L1,L2),'| 바닥 ±%.0f N'%foot)
        if k[0] in 'AE': np.save(f'{H0}/cad/dyn_{k[0]}.npy',np.c_[np.arange(n)[::10]*1e-3,rpm[::10],D[::10,0,:],D[::10,4,:]])
    json.dump(dict(pts=(PTS*1000).tolist(),poses=POSE),open(H0+'/cad/poses.json','w'))
    json.dump(res,open(H0+'/dyn.json','w'),ensure_ascii=False,indent=1)
