"""지레를 STEP 에서 직접: 모터 풀리와 고정 풀리·드럼 겉에 닿는 벨트 두 줄의 방향으로 힘의 합을 내고 경첩까지 수직 거리"""
import math,cadquery as cq
import importlib.util as u;sp=u.spec_from_file_location('sg','sign.py');s=u.module_from_spec(sp);sp.loader.exec_module(s)
D='/mnt/project-files/dryer24/hp10/out/parts/'
c=lambda n:(lambda q:((q.xmin+q.xmax)/2,(q.zmin+q.zmax)/2,q.xlen))(cq.importers.importStep(D+n+'.step').val().BoundingBox())
m=c('drum_motor_pulley');f=c('idler_pulley');print('STEP 모터 풀리',m,'고정 풀리',f)
H=s.HM=(575.,140.)
def runs(M):
    o=[]
    for(P,R,sg)in((s.DR,280.15,1),(s.DF,27.15,-1)):
        r=12.15*1 if sg>0 else 12.15
        d=math.dist(P,M);best=[]
        base=math.atan2(P[1]-M[1],P[0]-M[0])
        for w in(1,-1):
            a=base+w*(math.asin((R-r)/d) if sg>0 else math.asin((R+r)/d))
            best.append(a)
        o.append(best)
    return o
def lever(t):
    M=s.rt(s.MOT,t);(a1,a2),(b1,b2)=runs(M);out=[]
    for a in(a1,a2):
        for b in(b1,b2):
            fx,fz=math.cos(a)+math.cos(b),math.sin(a)+math.sin(b)
            # 벨트 힘이 경첩 둘레에 주는 모멘트 / T, 지레 = /2
            out.append((abs((M[0]-H[0])*fz-(M[1]-H[1])*fx)/2,math.degrees(a),math.degrees(b)))
    dl=(s.length(s.rt(s.MOT,t+.25))[0]-s.length(s.rt(s.MOT,t-.25))[0])/math.radians(.5)/2
    return dl,min(out,key=lambda o:abs(o[0]-dl))
for t in(-14.5,-13,-7,0,7,13,14.5): 
    dl,o=lever(t);M=s.rt(s.MOT,t);print(t,'기울기 지레',round(dl,1),'힘 방향 지레',[round(v,1) for v in o],'모터~경첩',round(math.dist(M,H),1))
