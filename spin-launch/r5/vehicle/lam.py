"""적층판 상수 (고전 적층 이론). 일반적인 탄소섬유/에폭시 값이며 특정 제품의 보증값이 아님 [가정]."""
import numpy as np
E1,E2,G12,NU=130e3,9e3,4.5e3,.3
def Q(a):
    d=1-NU*NU*E2/E1;q=np.array([[E1/d,NU*E2/d,0],[NU*E2/d,E2/d,0],[0,0,G12]]);c,s=np.cos(np.radians(a)),np.sin(np.radians(a))
    T=np.array([[c*c,s*s,2*c*s],[s*s,c*c,-2*c*s],[-c*s,c*s,c*c-s*s]]);R=np.diag([1,1,2.]);return np.linalg.inv(T)@q@R@T@np.linalg.inv(R)
def props(plies):
    """plies: [(각도(축 방향 기준), 두께)] -> Ex(축), Ey(둘레), nu_xy, Gxy"""
    t=sum(p[1] for p in plies);A=sum(Q(a)*h for a,h in plies)/t;S=np.linalg.inv(A);return 1/S[0,0],1/S[1,1],-S[0,1]/S[0,0],1/S[2,2],t
CASE=[(90,2.6),(18,.9),(-18,.9),(45,.3),(-45,.3)]
QI=[(0,1),(90,1),(45,1),(-45,1)]
if __name__=='__main__': print('case',props(CASE));print('qi',props(QI))
