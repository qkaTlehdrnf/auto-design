"""물이 끝까지 찬 자세에서 호스 셋의 양 끝 직선 거리와 지금 길이. 직선이 길이보다 길면 팽팽함."""
import json,numpy as np,cadquery as cq
import full as f, dyn as d
V=cq.Vector
def Ln(p): return cq.Edge.makeSpline([V(*q) for q in p]).Length()
H={'세제함 - 수조 (주름, 편 길이 135)':([(92,222.5,737.0),(92.3,222.3,724),(106,212,707),(132,187,700),(145.5,180,686),(150.2,180,675.0)],-1,135),
 '수위 호스: 공기실 - 첫 걸이 (60,510,690)':([(67,314,285.2),(65,314,292),(44,306,308),(18,292,375),(13,340,470),(17,425,585),(60,510,690)],0,None),
 '배수: 수조 - 펌프 (주름)':([(350,150,125.8),(351,149,113),(368,128,98),(400,90,91),(420.5,85,90)],0,None)}
C={'물 87 kg':(87,.2745,7.25e4),'가장 나쁨 (스프링 -10 %, 멈춤 반, 5 mm 뒤)':(87,.2795,3.6e4,7200.)}; out={}
for n,(p,k,free) in H.items():
    L=free or Ln(p); m=np.array(p[k],float); o=np.array(p[0 if k else -1],float)
    for c,a in C.items():
        x,_,_=f.sol(*a); q=m+(x[:3]+np.cross(x[3:],m/1e3-f.E_c))*1e3; r=np.linalg.norm(q-o); out[n+' / '+c]=dict(지금_직선=round(float(np.linalg.norm(m-o)),1),찬_직선=round(float(r),1),길이=round(float(L),1),여유=round(float(L-r),1)); print(n,c,out[n+' / '+c])
json.dump(out,open(d.H0+'/hoses.json','w'),ensure_ascii=False,indent=1)
