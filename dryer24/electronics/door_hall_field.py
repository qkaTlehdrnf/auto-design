"""문 홀 센서 자석 계산 (전장 2026-12-26). 축대칭 정자기 유한체적 + 구멍 뚫린 앞판. 측정 없음.
조건 (QA): 닫힘 최악 >= 켜짐 최대의 2배, 문 끝을 10 mm 열기 전에 꺼짐. 센서 문턱은 25 °C 자료표 (문턱과 NdFeB 가 같이 -0.12 %/K 라 온도는 상쇄).
"""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
def solve(D,L,Br,gap,hole,t=.8,mur=300,steel=True,R=60,h=.25,zlo=-40,zhi=40):
    # 강판 앞면 z=0, 뒤로 +z. 자석 면은 z=-gap. 자석이 +z 로 자화
    nr=int(R/h); nz=int((zhi-zlo)/h); r=(np.arange(nr)+.5)*h; z=zlo+(np.arange(nz)+.5)*h
    Rr,Z=np.meshgrid(r,z,indexing='ij'); mu=np.ones((nr,nz)); 
    if steel: mu[(Z>0)&(Z<t)&(Rr>hole/2)]=mur
    mag=(Rr<D/2)&(Z<-gap)&(Z>-gap-L); M=np.where(mag,Br,0.)   # B=mu H + Br
    I=np.arange(nr*nz).reshape(nr,nz); rows=[];cols=[];v=[];b=np.zeros((nr,nz))
    def face(i,j,g):
        i=i.ravel();j=j.ravel();g=g.ravel(); rows.extend([i,j,i,j]);cols.extend([i,j,j,i]);v.extend([g,g,-g,-g])
    hm=lambda a,c:2*a*c/(a+c)
    face(I[:-1],I[1:],hm(mu[:-1],mu[1:])*(r[:-1]+h/2)[:,None])
    face(I[:,:-1],I[:,1:],hm(mu[:,:-1],mu[:,1:])*r[:,None])
    Mf=(M[:,:-1]+M[:,1:])/2; b[:,:-1]-=Mf*r[:,None]*h; b[:,1:]+=Mf*r[:,None]*h
    diag=np.zeros((nr,nz)); diag[-1]+=2*(R)*1; diag[:,0]+=2*r; diag[:,-1]+=2*r
    rows.append(I.ravel());cols.append(I.ravel());v.append(diag.ravel())
    A=sp.csc_matrix((np.concatenate(v),(np.concatenate(rows),np.concatenate(cols)))); p=sl.spsolve(A,b.ravel()).reshape(nr,nz)
    Bz=-(p[:,2:]-p[:,:-2])/(2*h); return r,z[1:-1],Bz*1e3
def at(s,rr,zz):
    r,z,B=s; from numpy import interp; k=np.array([interp(zz,z,B[i]) for i in range(20)]); return float(interp(rr,r[:20],k))
SENS = {"DRV5033FA": (6.8, .5), "DRV5023AJ": (12, 1), "DRV5023BI": (24, 3), "TLE4964-1M": (23.5, 8.4), "TLE4964-2M": (36., 15.9)}   # 켜짐 최대, 꺼짐 최소 mT
G = [.5, 1, 1.5, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 15, 18, 24, 32]
if __name__ == "__main__":
    s = solve(10, 3, 1.17, 3, 0); print("지금 CAD (앞판에 구멍 없음, 소자 y9), NdFeB Ø10x3 이라도 %.1f mT" % at(s, 0, 9))
    print("자석 범위 ±10 %, 노화 -5 %. 이동 = 자석이 센서에서 멀어지는 거리. 문 끝 거리 = 이동 x 465/427.5 (경첩 축 x525, 문 끝 x60, 자석 x97.5)")
    for D, L in ((8, 3), (10, 3), (8, 5), (10, 5)):
        S = {g: solve(D, L, 1.17, g, 18) for g in G}
        B3 = at(solve(D, L, 1.17, 3, 0, steel=False), 0, 0)
        for gn, dg, off, e in ((2, .7, 2, 1.7), (2.5, .7, 2, 1.7), (2.5, .7, 2, 1.2), (2.5, 1, 3, 1.7), (2, 1, 2, 1.2)):
            c0 = [at(S[g], 0, e) for g in G]; cf = [at(S[g], off, e) for g in G]; row = []
            for n, (bop, brp) in SENS.items():
                hi = np.interp(gn + dg, G, cf) * .9 * .95; op = np.arange(3, 28, .1); lo = np.exp(np.interp(gn - dg + op, G, np.log(c0))) * 1.1
                x = next((o for o, b in zip(op, lo) if b <= brp), 99); row.append(f"{n} {hi/bop:.1f}배 문끝 {x*465/427.5:.1f}")
            print(f"Ø{D}x{L} (공기 중 3 mm 앞 {B3:.0f} mT) 틈 {gn}±{dg} 옆 {off} 소자 {e}:", " | ".join(row))
