"""3D 정자장(와전류로 진행 방향 자속이 막힌 고속 한계)에서 전류별 힘. 표준 레일."""
import sys;sys.path.insert(0,'../verify')
import fem3d;from fem3d import *
def rail3(kind,face,groove,tb,L=6.5): return Box((face-.4,0,-1.),(face,L,1.))
fem3d.rail3=rail3;SetNumThreads(1);I=float(sys.argv[1])*1e6;h=float(sys.argv[2]) if len(sys.argv)>2 else .12
d=run(I,0.,kind='A2',groove=0,hf=h,ha=h*.85);json.dump(d,open('f3d_%s_%g.json'%(sys.argv[1],h),'w'),default=float);print(d,flush=True)
