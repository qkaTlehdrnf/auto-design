"""표준 레일(높이 2 m, 두께 0.4 m)에서 힘-전류-간격 지도와 자기 에너지(증분 인덕턴스). 2D, 유효 길이 7.66 m."""
import sys;sys.path.insert(0,'../verify')
from fem import *
SetNumThreads(2);LE=7.66;m=M2(rail2d('A2'),.05,3);o=[]
Is=[.6e6,.94e6,1.1e6,1.25e6,1.41e6,1.57e6,1.72e6,1.8e6,1.88e6,1.96e6,2.1e6,2.4e6,2.7e6]
for dx_ in(0.,-.02,.02):
    m.phi.vec[:]=0
    for I in Is:
        f=m.solve(I,dx_=dx_);a=BilinearForm(m.fes,symmetric=True);a+=m.E;W=a.Energy(m.phi.vec)
        o.append(dict(dx_mm=dx_*1e3,I_MA=I/1e6,F_MN=-f[0]*LE/1e6,W_MJ=W*LE/1e6));print(o[-1],flush=True)
json.dump(o,open('map2d_I.json','w'),indent=0)
