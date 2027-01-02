"""제어 전원이 모두 꺼졌을 때 저절로 생기는 복원력이 있나: 닫힌 초전도 고리의 자속 보존만으로 음의 강성이 얼마나 줄어드는지.
r4/coupled.py 의 2D 비선형 철 모델. K = dF/dx|I - k^T L^-1 dlam/dx (자속이 묶인 회로 집합마다)."""
import os,sys,json;os.chdir('/mnt/project-files/spin-launch/r4')
sys.path.insert(0,'/mnt/project-files/spin-launch/r3/verify')
src=open('coupled.py').read().split("o=[analyse(I)")[0];exec(src)
I0=1.01e6;N=len(SETS);I=np.zeros(N);I[0]=I0;d=.01e6;h=.002
F0,l0=solve(I,0.);L=np.zeros((N,N));k=np.zeros(N)
for j in range(N):
    r=[]
    for sg in(1,-1):J=I.copy();J[j]+=sg*d;r.append(solve(J,0.))
    L[j]=(r[0][1]-r[1][1])/2/d;k[j]=(r[0][0]-r[1][0])/2/d
L=.5*(L+L.T);a,b=solve(I,h),solve(I,-h);Kx=(a[0]-b[0])/2/h;lx=(a[1]-b[1])/2/h
print('F0 %.2f MN'%(F0*LE/1e6));R_=3200.;M_=13600.
def rep(nm,T):
    """T: 열마다 닫힌 회로 하나의 도선 조합"""
    if T is None:K=Kx
    else:
        LL=T.T@L@T;kk=T.T@k;K=Kx-kk@np.linalg.solve(LL,T.T@lx)
    K*=LE;g=np.sqrt(abs(K)/M_);print('%-46s K %.1f MN/m 부호 %s, 자라는 시간 %.1f ms'%(nm,K/1e6,'불안정' if K*np.sign(F0)*-1>0 else '안정?',1e3/g),flush=True);return K
e=np.eye(N);idx={c:i+1 for i,c in enumerate(CAND)}
pair=lambda x,z1,z2:e[:,idx[(x,z1)]]-e[:,idx[(x,z2)]]
o={}
o['I']=rep('주 코일 전류 일정',None);o['main']=rep('주 코일 자속 보존',e[:,[0]])
P=[pair(-.722,ZS[i],ZS[i+1]) for i in range(5)]
o['main+face']=rep('주 코일 + 앞면 닫힌 고리 5쌍',np.c_[e[:,0],np.array(P).T])
P+= [pair(-.60,ZS[i],ZS[i+1]) for i in range(5)]
o['all']=rep('주 코일 + 앞면과 뒤 고리 10쌍',np.c_[e[:,0],np.array(P).T])
json.dump({k:float(v) for k,v in o.items()},open('/home/user/w5/src/passive.json','w'))
