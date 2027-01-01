"""부호 확인: 설계 23절의 회전 식 그대로 모터를 돌리고 벨트 길이를 따로 셈 (swing2.py 와 다른 길)"""
import math
HM=(565.,90.);MOT=(525.,125.);DR=(300.,538.);DF=(505.,284.3)
def rt(p,t):
    c,s=math.cos(math.radians(t)),math.sin(math.radians(t))
    return(HM[0]+(p[0]-HM[0])*c-(p[1]-HM[1])*s,HM[1]+(p[0]-HM[0])*s+(p[1]-HM[1])*c)
def length(m):
    out=[]
    for P in([(DR,280.15),(DF,-27.15),(m,12.15)],[(DR,280.15),(m,12.15),(DF,-27.15)]):
        S=[];tot=0
        for i in range(3):
            (a,ra),(b,rb)=P[i],P[(i+1)%3];dx,dy=b[0]-a[0],b[1]-a[1];d=math.hypot(dx,dy)
            th=math.atan2(dy,dx)-math.asin((rb-ra)/d)   # 접점 = 중심 + r (sin th, -cos th), r>0 반시계
            pa=(a[0]+ra*math.sin(th),a[1]-ra*math.cos(th));pb=(b[0]+rb*math.sin(th),b[1]-rb*math.cos(th))
            L=math.hypot(pb[0]-pa[0],pb[1]-pa[1]);e=math.cos(math.atan2(pb[1]-pa[1],pb[0]-pa[0])-th)
            assert e>.9999,e
            S.append(th);tot+=L
        w=[]
        for i in range(3):
            r=P[i][1];tw=(S[i]-S[i-1])*(1 if r>0 else -1)%(2*math.pi);tot+=abs(r)*tw;w.append(round(math.degrees(tw)))
        out.append((tot,w))
    return min(out,key=lambda o:abs(o[0]-2190))   # 두 꼴 가운데 도면 (2190, 모터 감김 약 181도)
if __name__=='__main__':
    L0=length(MOT)
    for t in(-19,-9,-5,0,5,9,16.6,19):
        m=rt(MOT,t);L=length(m);print(t,'모터',[round(v,1) for v in m],'벨트',round(L[0]),L[1],'차이',round(L[0]-L0[0],1))
