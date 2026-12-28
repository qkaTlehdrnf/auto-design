# 테 벌어짐: 나사 8개에 고정된 문 테를 곡선 보로 풂 (축 방향 처짐 + 비틀림). 유리는 원판이라 하중을 나눠 줌 -> 균일 하중은 나쁜 쪽
import cadquery as cq,math,numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
T=cq.Compound.makeCompound(cq.importers.importStep('/tmp/c_step_d2_v17/door_trim.step').solids().vals())
def sect(deg):
    a=math.radians(deg); wp=cq.Plane(origin=(300,0,530),xDir=(math.cos(a),0,math.sin(a)),normal=(-math.sin(a),0,math.cos(a)))
    f=cq.Face.makePlane(200,200,wp.origin+wp.xDir*230+cq.Vector(0,-28,0),wp.zDir)
    s=T.intersect(f); P=[]
    for q in s.Faces():
        def pts(w): 
            o=[]
            for e in w.Edges() if False else cq.Wire.assembleEdges(w.Edges()).Edges(): pass
            n=400; return [((v-cq.Vector(300,0,530)).dot(wp.xDir),v.y) for v in w.positions([i/n for i in range(n)])]
        P.append(Polygon(pts(q.outerWire()),[pts(i) for i in q.innerWires()]).buffer(0))
    return unary_union(P)
def props(g):
    x0,y0,x1,y1=g.bounds; h=.05; X,Y=np.meshgrid(np.arange(x0+h/2,x1,h),np.arange(y0+h/2,y1,h))
    import shapely; m=shapely.contains_xy(g,X,Y); A=m.sum()*h*h; cx,cy=X[m].mean(),Y[m].mean()
    Ix=((Y[m]-cy)**2).sum()*h*h   # 축(y) 방향 처짐에 저항
    t=2*g.area/g.length; J=g.area*t*t/3
    return A,cx,cy,Ix,J,t
for d in(180,120,0): 
    g=sect(d); print(d,g.geom_type,'넓이 %.1f 중심 r %.2f y %.2f I %.0f J %.0f 평균 살 %.2f'%props(g),[round(v,1) for v in g.bounds])
A,rc,cy,I,J,t=props(sect(180)); E=2200.; G=E/2/1.38
def solve(q,I,J,foam=lambda d:True,rq=223.):
    n=720; w=np.zeros(3*n); K=np.zeros((3*n,3*n)); F=np.zeros(3*n); L=2*rc*math.sin(math.pi/n)   # w, 두 기울기 (전역)
    for i in range(n):
        j=(i+1)%n; th=(i+.5)*2*math.pi/n; tx,tz=-math.sin(th),math.cos(th)
        # 지역: w1, 비틀림1, 굽힘1, ...
        a=12*E*I/L**3;b=6*E*I/L**2;c=4*E*I/L;d=2*E*I/L;e=G*J/L
        k=np.array([[a,0,b,-a,0,b],[0,e,0,0,-e,0],[b,0,c,-b,0,d],[-a,0,-b,a,0,-b],[0,-e,0,0,e,0],[b,0,d,-b,0,c]])
        # 벡터 회전 (rx,rz): 비틀림=rx*tx+rz*tz ; 굽힘 기울기 dw/ds=rx*(-tz)+rz*tx
        R=np.array([[1,0,0],[0,tx,tz],[0,-tz,tx]]); M=np.zeros((6,6)); M[:3,:3]=R; M[3:,3:]=R; k=M.T@k@M
        ix=[3*i,3*i+1,3*i+2,3*j,3*j+1,3*j+2]; K[np.ix_(ix,ix)]+=k
        if foam(math.degrees(th)):
            for m in(i,j):
                p=q*L*rq/rc/2; F[3*m]+=p; tm=m*2*math.pi/n
                # 안쪽으로 치우친 하중의 비틂 모멘트: w(r)=w+(r-rc)*dw/dr ; dw/dr=rx*(-sin)... 접선 둘레 회전
                F[3*m+1]+=p*(rq-rc)*(-math.sin(tm))*S; F[3*m+2]+=p*(rq-rc)*math.cos(tm)*S
    fx=[3*int(round(a/360*n))+k for a in(45,75,105,135,225,255,285,315) for k in(0,1,2)]
    fr=np.setdiff1d(np.arange(3*n),fx); w[fr]=np.linalg.solve(K[np.ix_(fr,fr)],F[fr]); W=w.reshape(-1,3)
    # 턱 끝의 처짐
    tm=np.arange(n)*2*math.pi/n; tw=-W[:,1]*np.sin(tm)+W[:,2]*np.cos(tm); lip=W[:,0]+S*(rq-rc)*tw
    return W[:,0],lip
foam=lambda d: 24.4<d<335.6
for S in(1,-1):
    w,l=solve(.1,I,J,foam); print('S',S,'q 0.1 N/mm: 180도 중심 %.3f 턱 %.3f | 60도 구간 최대 턱 %.3f | 0도 %.3f'%(w[360],l[360],np.abs(l[150:270]).max(),l[0]))
