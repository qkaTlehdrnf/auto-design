"""레일 손실: (1) 얇은 판 두께 방향 와전류, (2) 이력, (3) 끝부분 진행 방향 자속(By)이 판 면 전체에 만드는 와전류.
(3)은 3D 해(A.npz)의 레일 표면 접선장 Hy(y)를 y=v t로 보고 1D 확산(반무한체) 표면 전기장으로 계산."""
import numpy as np, json
OUTF=globals().get('OUTF','loss.json')
MU0=4e-7*np.pi; V=2100.; F=39.7e6; RHOM=7600.; CP=460.; LAP=2*np.pi*1000
d=np.load('/home/user/w/ver/A.npz'); ys=d['ys']; dy=ys[1]-ys[0]; dt=dy/V
full=lambda q,sg: np.concatenate([sg*q[::-1],q],0)     # y<0 대칭: Hy는 홀함수
def pass_loss(Hy,rho):
    """Hy[t,s] A/m -> 표면 단위면적당 손실 J/m2"""
    pk=np.abs(Hy).max(0); mu=MU0*(1+np.minimum(24,2/MU0/np.maximum(pk,1)))   # 적층 방향 유효 투자율(포화 시 감소)
    n=len(Hy); k=2*(np.sqrt(np.arange(1,n+1))-np.sqrt(np.arange(n)))*np.sqrt(dt)     # 1/sqrt 적분을 구간별로
    dH=np.diff(np.vstack([np.zeros_like(Hy[:1]),Hy]),axis=0)/dt
    E=np.array([np.convolve(dH[:,j],k)[:n] for j in range(Hy.shape[1])]).T*np.sqrt(rho*mu/np.pi)
    return (E*Hy).sum(0)*dt, np.sqrt(rho*2e-4/mu)
out={}
for nm,rho in(('3%Si',4.8e-7),('6.5%Si',8.2e-7)):
    r=rho/.96; tot=0; parts={}
    for k,s,w in(('앞면',d['z'],2),('뒷면',d['z'][d['z']<.8],2),('윗면',d['xs'],2)):
        key={'앞면':'face','뒷면':'back','윗면':'top'}[k]; H=full(d[key][...,1],-1)/MU0
        if key=='face': 
            m_=s<.8; H=H[:,m_]; s=s[m_]
        e,dep=pass_loss(H,r); parts[k]=float(w*e.sum()*(s[1]-s[0])); 
        if key=='face': pkE=float(e.max()); pkH=float(np.abs(H).max()*MU0); dd=float(np.median(dep))
    tot=sum(parts.values())
    # (1),(2): 두께 0.1/0.2/0.35 mm. 실제 상승 거리는 앞면 Bx에서
    Bx=np.abs(full(d['face'][...,0],1))[:,d['z']<.8]; Bc=np.minimum(Bx,2.0); g2=((np.gradient(Bc,dt,axis=0))**2).sum(0).mean()*dt
    bxmax=Bc.max(0).mean()
    cls={t:float(t*t*1e-6/12/rho*g2*.4*1.6*.96) for t in(.1,.2,.35)}
    hys=250.*.4*1.6     # J/m3 한 통과(0->약 2 T->0, 편측 이력에 여유분 포함, 가정) x 부피/m
    ratio={t:(tot+cls[t]+hys)/F for t in cls}
    out[nm]=dict(end_By_N=tot,parts_N=parts,classical_N=cls,hyst_N=hys,drag_ratio=ratio,face_peak_J_m2=pkE,face_peak_By_T=pkH,skin_mm=dd*1e3,
        dT_surface_per_pass=pkE/(dd*RHOM*CP),dT_bulk_59laps_C=59*(tot+cls[.1]+hys)*.5/(.4*1.6*RHOM*CP))
print(json.dumps(out,indent=1,ensure_ascii=False)); json.dump(out,open(OUTF,'w'),indent=1,ensure_ascii=False)
