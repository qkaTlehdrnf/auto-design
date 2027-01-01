"""벨트 세 안: 감김, 길이, 장력 산포. 손 계산, 실물 없음"""
import cadquery as cq,os,sys,math
H='/mnt/project-files/dryer24/hp10/';D=H+'out/parts/';sys.path.insert(0,H)
from beltpath import loop
g=lambda n:cq.importers.importStep(D+n+'.step').val().BoundingBox()
c=lambda b:((b.xmin+b.xmax)/2,(b.zmin+b.zmax)/2)
p=g('drum_motor_pulley');ds=g('drum_shell');M=c(p);C=c(ds);i=g('idler_pulley');I=c(i)
print('모터 풀리',M,'y',p.ymin,p.ymax,'드럼',C,ds.xlen/2,'y',ds.ymin,ds.ymax,'아이들러',I)
if '-near' in sys.argv:
    for f in sorted(os.listdir(D)):
        try: b=g(f[:-5])
        except Exception: continue
        if b.xmin<M[0]+35 and b.xmax>M[0]-35 and b.zmin<M[1]+80 and b.zmax>M[1]-25 and b.ymin<440 and b.ymax>300: print('  가까이',f[:-5],*[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
R=ds.xlen/2+2.15;r=10+2.15
for rr,t in((7.5+2.15,'Ø15'),(r,'Ø20')):
    _,L,w=loop([(C,R),(M,rr)]);print(t,'아이들러 없이: 길이',round(L),'감김 드럼·모터',[round(x) for x in w])
_,L0,w=loop([(C,R),(M,r)])
gap=math.dist(C,M)-R-r
print('드럼과 풀리 사이',round(gap),' 모터를 드럼 쪽으로 옮겨 벨트를 걸 때 짧아지는 길이/mm:',round((L0-loop([(C,R),((M[0],M[1]+10),r)])[1])/10,2))
th=math.radians(w[1]);F=1.47/.010            # 꼭 필요한 기동 1.30 N·m (Ø17.7) 을 Ø20 으로 옮기면 1.47 N·m
RT=math.exp(.512*th);T2=F/(RT-1);need=T2+F/2      # 카탈로그 기준: 180도에서 팽팽/느슨 = 5 (지수 0.512)
print(f'감김 {w[1]:.0f}도, 줄 차이 {F:.0f} N -> 미끄럼 없이 필요한 정지 장력 {need:.0f} N (한 줄)')
print('모터 축 힘 (정지) /N', *[f'{T}: {2*T*math.sin(th/2):.0f}' for T in(175,200,250)])
for n,lo,hi in(('4PJ',140,200),('5PJ',175,250),('7PH',175,245)):      # Hutchinson FleXonic: PJ 35~50, PH 25~35 N/골/줄
    print(n,'늘어나는 벨트 거는 장력',lo,'~',hi,'-> 20 % 풀린 뒤',round(lo*.8),'~',round(hi*.8),'필요',round(need))
for e in(.02,.03,.05):
    dL=math.hypot(.003*L0,1.9,math.pi*.8*w[0]/360)      # 길이 ±0.3 % (가정), 중심 거리 ±1.0, 드럼 지름 ±0.8
    print(f'늘어남 {e*100:.0f} %: 걸 때 {e*L0:.0f} mm 늘임, 장력 산포 ±{dL/L0/e*100:.0f} %')
for wr in(180,200): print('아이들러 둘, 감김',wr,'느슨한 쪽 최소',round(F/(math.exp(.512*math.radians(wr))-1)),'N')
S=math.sqrt(math.dist(C,M)**2-(R-r)**2);print('줄 길이',round(S),'진동수 (0.033 kg/m, 175 N)',round(math.sqrt(175/.033)/(2*S/1000)),'Hz')
