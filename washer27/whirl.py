"""24인치 whirl.py 를 W27 치수로: 회전체·수조의 휨 강성 (메시 해석) 을 넣은 동기 회전 응답. 베어링 모멘트 증폭, 드럼 앞 상대 이동, 위험 속도, 빨래 양별 최고 회전수."""
import numpy as np,sys,json,math,dyn
from spec import *
def run(kr,kt,wet,mu,yu,rpm):
    k=1/(1/kr+1/kt); kl=2.5e8; w=rpm*2*math.pi/60; sb=float(dyn.YB.mean()); (mt,ct,Itt),(mr,cr,Ir)=dyn.PR
    LD=(Y_DB-Y_DF)/1000; rl=.225 if wet>20 else .255
    m1,c1,I=dyn.comb((mr,np.array([0,cr[1],0]),Ir),(wet+1e-6,np.array([0,(Y_DF+Y_DB)/2000,0]),np.diag([wet*rl**2/2+wet*LD**2/12,wet*rl**2,wet*rl**2/2+wet*LD**2/12])))
    It,Jp=(I[0,0]+I[2,2])/2,I[1,1]; I2=(Itt[0,0]+Itt[2,2])/2; a,b=sb-c1[1],sb-ct[1]
    v=np.array([1,a,-1,-b]); t=np.array([0,1,0,-1]); K=kl*np.outer(v,v)+k*np.outer(t,t); M=np.diag([m1+mu,It-Jp,mt,I2]); f=mu*R_DR/1000*w*w*np.array([1,yu-c1[1],0,0])
    x=np.linalg.solve(K-w*w*M,f); x0=np.linalg.solve(1e9*np.outer(v,v)+1e9*np.outer(t,t)-w*w*M,f); w2=np.linalg.eigvals(np.linalg.solve(M,K)).real; cr_=sorted(math.sqrt(q)*60/2/math.pi for q in w2 if q>100)[0]
    rel=lambda s:(x[0]+x[1]*(s-c1[1]))-(x[2]+x[3]*(s-ct[1])); return dict(front_mm=abs(rel(Y_DF/1000))*1000,M=abs(k*(x[1]-x[3])),M_rigid=abs(1e9*(x0[1]-x0[3])),crit=cr_)
if __name__=='__main__':
    kr,kt=map(float,sys.argv[1:3]); R={}
    for wet,rpm in ((0,1300),(3,1300),(10,1300),(15,1300),(24,1300),(40,1300)):
        r=run(kr,kt,wet,.1,(Y_DF+25)/1000,rpm); mu=min(.30 if rpm>1000 else .5, .1*8.0/r['front_mm']); mu=int(mu*100)/100
        r=run(kr,kt,wet,mu,(Y_DF+25)/1000,rpm); r['mu']=mu; R[f'{wet}kg {rpm}rpm']=r
        print(f'젖은 {wet} kg {rpm} rpm: 편심 한도 {mu} kg, 드럼 앞 {r["front_mm"]:.1f} mm, 모멘트 {r["M"]:.0f} (단단 {r["M_rigid"]:.0f}), 위험 속도 {r["crit"]:.0f} = {r["crit"]/rpm:.2f}배')
    json.dump(dict(kr=kr,kt=kt,R=R),open('calc/whirl.json','w'),ensure_ascii=False,indent=1)
