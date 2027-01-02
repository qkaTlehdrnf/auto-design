"""휨 확인: 회전체를 베어링 가운데를 축으로 기울여 드럼 앞이 SH mm 옮겨간 자세 (네 방향) 에서 수조·고무까지 남는 틈. 고무 (벨로즈) 는 본체에 물려 있어 따로 봄."""
import sys,math,json,cadquery as cq; from multiprocessing import Pool; from spec import *
SH=float(sys.argv[1]); yb=(BF['y0']+BR['y0']+22)/2; th=math.degrees(math.atan(SH/(yb-Y_DF)))
L=lambda n:cq.importers.importStep(f'cad/parts/{n}.step').val()
def f(a):
    r=math.radians(a); ax=(math.cos(r),0,math.sin(r)); c=cq.Vector(CX,yb,CZ); o=[]
    for r_ in ('drum_shell','drum_front','spider','pulley'):
        s=L(r_).rotate(c,c+cq.Vector(*ax),th)
        for m in ('tub_front','tub_rear','heater','door_gasket') if r_[0]=='d' else ('tub_rear','bearing_housing'): o.append((round(s.distance(L(m)),2),r_,m,a))
    return o
if __name__=='__main__':
    with Pool(4) as p: R=sorted(sum(p.map(f,(0,90,180,270)),[])); 
    print('기울기',round(th,3),'도'); best={}
    for d,a,b,c in R: best.setdefault(a+'-'+b,d)
    print(best); json.dump(best,open('calc/front_gap.json','w'),ensure_ascii=False)
