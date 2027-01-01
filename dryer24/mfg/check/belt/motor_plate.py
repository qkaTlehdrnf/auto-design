"""모터를 스프링 판에 다는 안: 움직이는 길의 거리, 고유 진동, 방향 차이, 미끄럼 여유"""
import cadquery as cq,math,os
D='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector
L=lambda n:cq.importers.importStep(D+n+'.step').val()
u=(.478,-.878);N={}
for f in sorted(os.listdir(D)):
    if not f.endswith('.step') or any(k in f for k in('belt','idler','drum_motor','drive_bracket')): continue
    try: s=L(f[:-5]);b=s.BoundingBox()
    except Exception: continue
    if b.xmin<625 and b.xmax>425 and b.ymin<520 and b.ymax>350 and b.zmin<240 and b.zmax>20: N[f[:-5]]=s
print(list(N))
for d in(-10,0,11,18):
    c=cq.Solid.makeCylinder(50,135,V(525+d*u[0],382,125+d*u[1]),V(0,1,0))
    print('모터 이동',d,sorted((round(c.distance(s),1),n) for n,s in N.items())[:5],flush=True)
th=math.radians(111)
for F in(104,147,170,192):
    r=[round(F/(math.exp(m*th)-1)+F/2) for m in(.512,.8,1.03)];print('줄 차이',F,'필요 T0 (지수 .512/.8/1.03)',r)
for EA in(10e3,20e3,40e3): k=2*EA/386*math.cos(math.radians(34.5))**2;print('벨트 EA',EA,'N: 고유 진동',round(math.sqrt(k*1000/3.3)/2/math.pi,1),'Hz (모터 1,283 rpm = 21.4)')
for l in(80,120,160):
    a=l*math.cos(math.radians(34.5));S=126*2*a;F=147;print('피벗 거리',l,'기동 때 느슨한 쪽: 바로/거꾸로',round((S-(a+10)*F)/(2*a)),round((S-(a-10)*F)/(2*a)))
print('튕긴 소리 Hz (0.033 kg/m)',[round(math.sqrt(T/.033)/.772) for T in(100,126,150)])
