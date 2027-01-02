"""(sync=1: 편심이 만드는 앞방향 동기 회전, 자이로 포함 -> It-Ip; sync=0: 멈춘 상태)
수조 묶음과 회전체 두 강체를 베어링통의 기울기·옆 강성 (메시 해석 값) 으로 이은 고유 진동수. 탈수 최고 회전수의 1배와 비교."""
import numpy as np,json,sys
import dyn; from spec import *
def f(Kt_tub,Kt_rot,load,Kr=8e6,sync=1):
    (mt,ct,It),(mr,cr,Ir)=dyn.PR; ml=load; LD=(Y_DB-Y_DF)/1000; rl=.225 if load>20 else .255
    cl=np.array([dyn.AX[0],(Y_DF+Y_DB)/2000,dyn.AX[2]]); IL=np.diag([ml*rl**2/2+ml*LD**2/12,ml*rl**2,ml*rl**2/2+ml*LD**2/12])
    m2,c2,I2=dyn.comb((mr,cr,Ir),(ml,cl,IL)) if ml else (mr,cr,Ir)
    K=1/(1/Kt_tub+1/Kt_rot); pb=np.array([dyn.AX[0],dyn.YB.mean(),dyn.AX[2]])
    M=np.zeros((12,12)); M[:3,:3]=np.eye(3)*mt; M[3:6,3:6]=It; M[6:9,6:9]=np.eye(3)*m2; Is=I2.copy(); Ip=I2[1,1]; Is[0,0]-=Ip*sync; Is[2,2]-=Ip*sync; M[9:,9:]=Is
    def J(c):
        d=pb-c; S=np.array([[0,d[2],-d[1]],[-d[2],0,d[0]],[d[1],-d[0],0]]); return np.c_[np.eye(3),S]
    B=np.c_[-J(ct),J(c2)]; R=np.c_[np.zeros((3,3)),-np.eye(3),np.zeros((3,3)),np.eye(3)]
    KK=Kr*B.T@B+R.T@np.diag([K,0,K])@R; w=np.linalg.eigvals(np.linalg.solve(M,KK)).real; w=np.sqrt(np.clip(np.sort(w),0,None))/2/np.pi
    return [round(x,1) for x in w if x>1][:3]
if __name__=='__main__':
    Kt=float(sys.argv[1]); Kr=float(sys.argv[2]); R={}
    for l in (0,3,15,40): R[l]=[float(x) for x in (*f(Kt,Kr,l)[:2],*f(Kt,Kr,l,sync=0)[:2])]; print('젖은 빨래',l,'kg:',R[l],'Hz (앞 둘: 회전 동기 위험 속도, 뒤 둘: 정지 고유 진동. 최고 회전 21.7 Hz)')
    json.dump(R,open('calc/modal2.json','w'))
