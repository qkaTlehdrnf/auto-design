"""스파이더+축: 앞·뒤 베어링에서 반지름으로 잡고, 팔 끝 (드럼과 닿는 면) 을 강체로 묶어 드럼 쪽 힘·모멘트를 준다.
경우 1: 탈수 1300 rpm, 편심 0.30 kg 앞 (동역학 A) + 원심력. 2: 편심 0.60 kg (감지 고장). 3: 세탁 25 kg 젖은 무게 65 kg (도는 굽힘, 피로)."""
import sys,json,numpy as np; sys.path.insert(0,'..'); sys.path.insert(0,'.')
from fe import *; from spec import *
D=json.load(open('../calc/dyn.json')); P='../cad/parts/'
t,X,E,com,vol=mesh([P+'spider.step',P+'shaft.step'],float(sys.argv[1]) if len(sys.argv)>1 else 7.0,'sp')
x0=X-np.array([CX,0,CZ]); r=np.hypot(x0[:,0],x0[:,2])
sh=min(com,key=lambda k:abs(com[k][1]-(BF['y0']+20))); print('nodes',len(t),'vol',vol,'shaft',sh)
ends=t[(r>R_DR-1.2)&(X[:,1]>Y_DB)]; yb1,yb2=BF['y0']+BF['B']/2,BR['y0']+BR['B']/2
def ring(y,rr): return t[(abs(r-rr)<.15)&(abs(X[:,1]-y)<5)]
n1,n2=ring(yb1,BF['d']/2),ring(yb2,BR['d']/2); print(len(ends),len(n1),len(n2))
REF,ROT=900001,900002
def case(k):
    a=D[k]; L=(yb2-yb1)/1000; f1,f2=a['brg_front'][0],a['brg_rear'][0]
    return f1,f2
cs=[]
for k in D:
    if k[0] in 'AG': f1,f2=case(k); cs.append((k,f1,f2))
W=65*9.81; ygl=(Y_DF+Y_DB)/2
with open('spider.inp','w') as f:
    head(f,t,X,E); f.write(f'*NODE\n{REF},{CX},{yb1},{CZ}\n{ROT},{CX},{yb1},{CZ}\n*NSET,NSET=NEND\n'); wr(f,ends)
    f.write('*RIGID BODY,NSET=NEND,REF NODE=%d,ROT NODE=%d\n'%(REF,ROT))
    f.write('*MATERIAL,NAME=AL\n*ELASTIC\n71000,.33\n*DENSITY\n2.7E-9\n*MATERIAL,NAME=ST\n*ELASTIC\n206000,.3\n*DENSITY\n7.85E-9\n')
    for k in E: f.write(f'*SOLID SECTION,ELSET=E{k},MATERIAL={"ST" if k==sh else "AL"}\n')
    f.write('*ELSET,ELSET=EALL\n'+''.join(f'E{k},\n' for k in E))
    f.write('*NSET,NSET=B1\n'); wr(f,n1); f.write('*NSET,NSET=B2\n'); wr(f,n2)
    c=n2[np.argmin(X[np.isin(t,n2),0])]
    f.write(f'*BOUNDARY\nB1,1,1\nB1,3,3\nB2,1,1\nB2,3,3\nB1,2,2\n')
    steps=[(k,F1,F2,1) for k,F1,F2 in cs]+[('W',0,0,0)]
    # 앞 베어링 점 둘레의 힘·모멘트: 탈수 F=f1-f2 (반대 방향), M=f2*L. 세탁 F=W, M=W*(yb1-ygl)
    for ang in (90,):
      for (k,F1,F2,cf) in steps:
        F,M=(F1-F2,F2*(yb2-yb1)) if cf else (W,W*(yb1-ygl))
        # 힘을 +Z (팔 90도 방향과 30도 팔 사이) 로. 드럼이 앞(-y)에 있어 모멘트 = (-(Δy) x F)
        f.write(f'*STEP\n*STATIC\n*CLOAD,OP=NEW\n{REF},3,{F:.6g}\n{ROT},1,{-M:.6g}\n*DLOAD,OP=NEW\n')
        if cf: f.write(f'EALL,CENTRIF,{OM**2:.6g},{CX},0.,{CZ},0.,1.,0.\n')
        else: f.write('EALL,GRAV,0.001,0.,0.,-1.\n')
        f.write('*NODE FILE\nU\n*EL FILE\nS\n*NODE PRINT,NSET=B1,TOTALS=ONLY\nRF\n*END STEP\n'); 
ok=solve('spider'); print('ok',ok); R=frd('spider'); ix=dict(zip(t,range(len(t)))); out={}
SS=[x for x in R if x[0]=='STRESS']; UU=[x for x in R if x[0]=='DISP']
al=np.zeros(len(t),bool); al[[ix[n] for k in E if k!=sh for n in np.unique(E[k][1]).astype(int)]]=1; st=np.zeros(len(t),bool); st[[ix[n] for n in np.unique(E[sh][1]).astype(int)]]=1
far=(r<R_DR-12)&(r>24)   # 강체로 묶은 끝과 축 경계면 바로 옆 제외
for (k,*_),S,Ux in zip(steps,SS,UU):
    i=np.array([ix[n] if n in ix else -1 for n in S[1]]); g=i>=0; v=np.zeros(len(t)); v[i[g]]=vm(S[2][g]); q=np.zeros((len(t),3)); j=np.array([ix.get(n,-1) for n in Ux[1]]); q[j[j>=0]]=Ux[2][j>=0][:,:3]
    a=v*(al&far); b=v*(st&(X[:,1]>BF['y0']-12)&(X[:,1]<yb1-7)); p=int(a.argmax())
    e=np.isin(t,ends); A=np.c_[np.ones(e.sum()),x0[e][:,2]]; tilt=np.linalg.lstsq(A,q[e][:,1],rcond=None)[0][1]
    out[k]=dict(al_max=float(a.max()),al_p999=float(np.quantile(v[al&far],.999)),at=X[p].round(1).tolist(),shaft=float(b.max()),tilt_rad=float(tilt),front_lip_mm=float(abs(tilt)*(Y_DB-Y_DF)))
    print(k,{a_:(round(b_,5) if isinstance(b_,float) else b_) for a_,b_ in out[k].items()})
    np.savez(f'spider_{k[0]}.npz',t=t,X=X,v=v,q=q)
M=W*(yb1-ygl); out['moment_wash_Nmm']=M; json.dump(out,open('spider.json','w'),ensure_ascii=False,indent=1)
