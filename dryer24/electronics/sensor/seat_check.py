# 덜 끼운 물통을 두 홀 값의 세기로 가리기. 두 값의 비 (각도) 로 플로트 높이를 알고, 그 높이에서 있어야 할 세기와 견줌. 계산, 측정 없음
import numpy as np
m=1e-3; g=(np.arange(12)+.5)/12-.5; X,Y=np.meshgrid(g*10*m,g*8*m); S1=825.2; S2=817.2
def b1(Br,gap,dz,y):
    B=0
    for zf,q in((2.5*m,1),(-2.5*m,-1)):
        rx=gap*m+5*m-X; ry=y*m-Y; rz=dz*m-zf; B+=q*Br*80e-6/144/4/np.pi*np.sum(rx/(rx**2+ry**2+rz**2)**1.5)
    return B*1e3
def B(Br,gap,z,y): return np.array([b1(Br,gap,s-z,y)+b1(Br,gap,s-(2*849.2-z),y) for s in(S1,S2)])
def pol(v): return np.degrees(np.arctan2(v[0],v[1]))%360, np.hypot(*v)
for y0 in(0,3,5,6):
    Z=np.arange(808.5,828.6,.25); T=np.array([pol(B(1.176,9.5,z,y0)) for z in Z]); i=np.argsort(T[:,0]); th,R=T[i,0],T[i,1]
    mono=np.all(np.diff(T[:,0])>0) or np.all(np.diff(T[:,0])<0)
    def ratio(Br,gm,gt,z,y,dr):      # gm: 기계 쪽 틈 (공장 기준 통으로 없앰), gt: 통 쪽 틈 차이
        k=np.hypot(*B(1.176,9.5+gm,825.2,y0))/np.hypot(*B(1.176,9.5,825.2,y0))
        a,r=pol(B(Br,9.5+gm+gt,z,y+y0)+np.array(dr)); return r/np.interp(a,th,R,period=360)/k
    C=[(Br,gm,gt,(d1,d2)) for Br in(1.176*.85,1.176*1.1) for gm in(-.5,.5) for gt in(-.3,.3) for d1 in(-.5,.5) for d2 in(-.5,.5)]
    zz=np.arange(810,827.1,1.5); out={}
    for e in(-.5,0,.5,1,1.5,2,3,4,5,6,7,8,9,10):
        q=[ratio(*c[:3],z,e,c[3]) for c in C for z in zz]; out[e]=(min(q),max(q))
    print('홀을 뒤로',y0,'각도 단조',mono,{e:(round(a,2),round(b,2)) for e,(a,b) in out.items()})
    lo=min(out[e][0] for e in(-.5,0,.5)); print('   앉음 ±0.5 안에서 가장 약함',round(lo,2),'; 문턱을 그 95 % 로 두면 모두 걸리는 덜 끼움',next((e for e in out if out[e][1]<lo*.95),None),'mm 부터')
