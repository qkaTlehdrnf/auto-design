"""귀 깎기와 받침 내림 각: 핀 자리 -14.5도에서 받침을 내리고 올리는 동안, 운전 중 범위"""
import cadquery as cq,importlib.util as u
sp=u.spec_from_file_location('sg','sign.py');s=u.module_from_spec(sp);sp.loader.exec_module(s);s.HM=(575.,140.)
D='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;L=lambda n:cq.importers.importStep(D+n+'.step').val()
R=lambda b,t,P:b.rotate(V(P[0],0,P[1]),V(P[0],-1,P[1]),t)
pl,br=L('motor_swing_plate'),L('defl_pulley_bracket').fuse(L('idler_pulley'))
H,P=(575.,140.),(550.,282.)
q=pl.BoundingBox();print('판',[round(v,1) for v in(q.xmin,q.xmax,q.zmin,q.zmax)]);e=pl.intersect(cq.Workplane('XY').box(200,20,30).translate((530,380,247)).val());q=e.BoundingBox();print('귀 위',[round(v,1) for v in(q.xmin,q.xmax,q.zmin,q.zmax)])
q=br.BoundingBox();print('받침',[round(v,1) for v in(q.xmin,q.xmax,q.zmin,q.zmax)])
import math
def rt(p,t,P):
    c,w=math.cos(math.radians(t)),math.sin(math.radians(t));return(P[0]+(p[0]-P[0])*c-(p[1]-P[1])*w,P[1]+(p[0]-P[0])*w+(p[1]-P[1])*c)
bx=lambda a,b,c,d:cq.Workplane('XY').box(b-a,20,d-c,centered=False).translate((a,370,c)).val()
cut={'그대로':pl,
 '(가) x537 오른쪽은 z248 까지':pl.cut(bx(537,600,248,290)),
 '(나) (가)+ 왼 위 모서리':pl.cut(bx(537,600,248,290)).cut(bx(500,537,258,290)),
 '(다) 긴 구멍 250 까지, 귀 위 256':pl.cut(bx(537,600,248,290)).cut(bx(500,537,256,290))}
k=s.DF
for a in(10,15,20,25): s.DF=rt(k,a,P);print('내림',a,'가장 짧은 벨트 여유',round(2167.1-s.length(s.rt(s.MOT,-14.5))[0],1))
s.DF=k
for n,p in cut.items():
    a=R(p,-14.5,H);print(n,'핀 자리',{d:round(R(br,d,P).distance(a),1) for d in(0,10,15,20,25)},'운전',{t:round(R(p,t,H).distance(br),1) for t in(-13,-8,-3,0,5,13)},flush=True)
print('--- (라) 긴 구멍 240~248, 귀 위 253, 왼 위 모서리 R6')
p=pl.cut(bx(480,600,253,290))
for nm,b in(('받침+풀리',br),('받침 판만',L('defl_pulley_bracket')),('풀리',L('idler_pulley'))):
    a=R(p,-14.5,H);print(nm,'핀 자리',{d:round(R(b,d,P).distance(a),1) for d in(0,10,15,20,25)},'운전',{t:round(R(p,t,H).distance(b),1) for t in(-13,-8,-3,0,5,13)},flush=True)
print('긴 구멍 위 끝 (525,248)',[[round(v) for v in s.rt((525,248),t)] for t in(-14.5,0,13,14.5)])
