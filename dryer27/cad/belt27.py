"""벨트: 흔들 모터 각에 따른 길이, 길이 공차 ±0.5 % 와 늘어남 1 % 를 받는지, 미끄럼에 필요한 장력 (24인치 값 기준 비례)"""
import sys,math,json; sys.path.insert(0,"/mnt/project-files/dryer24/hp10")
from beltpath import loop
def L(c,R,idl,mot,hm,th):
    a=math.radians(th); dx,dz=mot[0]-hm[0],mot[1]-hm[1]; m=(hm[0]+dx*math.cos(a)-dz*math.sin(a),hm[1]+dx*math.sin(a)+dz*math.cos(a))
    return loop([(c,R+2.15),(idl,-27.15),(m,12.15)],n_arc=60)[1:]
o={}
for k,c,R,i,m,h in(("24",(300,538),278,(505,284.3),(525,125),(575,140)),("27",(343,581),321,(591,284.3),(611,125),(661,140))):
    t={a:L(c,R,i,m,h,a) for a in(-14.5,-13,0,13,14.5)}; o[k]={a:round(v[0],1) for a,v in t.items()}; print(k,o[k],"감김",[round(x) for x in t[0][1]])
r=o["27"]; mid=(r[-14.5]+r[14.5])/2; rng=r[14.5]-r[-14.5]; 
for tol in(.5,.4,.3): print("공차 ±",tol,"% + 늘어남 1 %: 필요",round(mid*(2*tol+1)/100,1),"mm, 흔들 판이 받는",round(rng,1),"mm")
F=1.7; print("드럼 바깥 힘 비",F,"-> 필요 T0 (느슨한 끝)",round(207*F),"N, 7PJ 한 줄기당",round(207*F/7,1),"N (24인치",round(207/4,1),")")
json.dump(dict(len=o,range_mm=rng),open("belt27.json","w"))
