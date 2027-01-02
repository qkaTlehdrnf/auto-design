"""회전축 위험 속도: 티모셴코 보 + 자이로, 베어링 강성을 바꿔 가며. python3 rotor.py [축지름mm]"""
import sys,os,math,json,numpy as np

from scipy.linalg import eig
d=float(sys.argv[1]) if len(sys.argv)>1 else 3.0
q=json.load(open(os.path.expanduser('~/w/v/imp_mass.json'))); mi,Ip,It,zi=[q[k] for k in ('m','Ip','It','z')]   # imp_mass.py 가 CAD 에서 잰 값 (kg, mm)
z0=126.0; zt=z0+14+1.7; L0,L1=z0+1,zt+26.6; n=54; z=np.linspace(L0,L1,n+1); E=205e3; G=79e3; rs=7.85e-6
M=np.zeros((4*(n+1),)*2); Kk=M.copy(); Gy=M.copy()
def seg(i): 
    zc=(z[i]+z[i+1])/2; return 11.0 if zt+9.2<zc<zt+21.2 else (5.5 if zt+4.5<zc<zt+22.2 else d)      # 22판: 베어링 턱 Ø5.5
for i in range(n):
    l=z[i+1]-z[i]; D=seg(i); As=math.pi*d*d/4; Iz=math.pi*d**4/64*(6 if D>6 else (D/d)**4)   # 자석·슬리브 강성은 보수적으로 축의 6배만
    ph=12*E*Iz/(G*As*.9*l*l); k=E*Iz/(l**3*(1+ph))*np.array([[12,6*l,-12,6*l],[6*l,(4+ph)*l*l,-6*l,(2-ph)*l*l],[-12,-6*l,12,-6*l],[6*l,(2-ph)*l*l,-6*l,(4+ph)*l*l]])
    ml=rs*math.pi*D*D/4*l; me=ml/420*np.array([[156,22*l,54,-13*l],[22*l,4*l*l,13*l,-3*l*l],[54,13*l,156,-22*l],[-13*l,-3*l*l,-22*l,4*l*l]])
    for p in (0,1):
        ix=[4*i+2*p,4*i+2*p+1,4*i+4+2*p,4*i+5+2*p]; M[np.ix_(ix,ix)]+=me; Kk[np.ix_(ix,ix)]+=k
    for q in (i,i+1):
        jp=ml*D*D/8/2; Gy[4*q+1,4*q+3]+=jp; Gy[4*q+3,4*q+1]-=jp
j=int(np.argmin(abs(z-zi))); 
for p in (0,1): M[4*j+2*p,4*j+2*p]+=mi; M[4*j+2*p+1,4*j+2*p+1]+=It
Gy[4*j+1,4*j+3]+=Ip; Gy[4*j+3,4*j+1]-=Ip
res={'축지름':d,'팬g':round(mi*1e3,2),'팬무게중심z':round(zi,1),'표':[]}
for kb in (100.,300.,1000.,3000.,5000.,10000.,30000.):   # N/mm
    K=Kk.copy()
    for zb in (zt+2.5,zt+24.2):
        q=int(np.argmin(abs(z-zb))); K[4*q,4*q]+=kb; K[4*q+2,4*q+2]+=kb
    # 위험 속도(앞 휘돌이): (K - w^2 (M - iG합)) ; 복소 좌표로 줄임
    a=[x for q in range(n+1) for x in (4*q,4*q+1)]; a2=[x+2 for x in a]; Mr=M[np.ix_(a,a)]*1e0; Kr=K[np.ix_(a,a)]; Gr=np.zeros_like(Mr)
    for q in range(n+1): Gr[2*q+1,2*q+1]=Gy[4*q+1,4*q+3]
    f=lambda A: sorted(float(np.sqrt(x.real*1e3)*60/2/math.pi) for x in eig(Kr,A)[0] if np.isfinite(x) and abs(x.imag)<1e-6*abs(x) and x.real>0)[:3]   # N/mm, kg -> 1e3
    res['표'].append({'베어링강성N/mm':kb,'앞휘돌이위험속도rpm':[round(x) for x in f(Mr-Gr)],'뒤휘돌이rpm':[round(x) for x in f(Mr+Gr)]})
print(json.dumps(res,ensure_ascii=False,indent=0)); json.dump(res,open(f'fea/rotor_d{d:g}_v22.json','w'),ensure_ascii=False,indent=1)
