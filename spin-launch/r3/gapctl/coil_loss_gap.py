"""gapctl.py의 모델로 코일 회로 상실과 채널 고장 겹침을 계산."""
import gapctl
from gapctl import *
out=gapctl.out=[]
P=lambda *a:print(*a,flush=True);n=200;c=lambda d:"%d%s"%(d["fail"],"" if d["move_max_mm"] is None else "(%.0f)"%d["move_max_mm"])
if __name__=="__main__":
    for nl in(1,2,3,4,6,12): P('회로 상실',nl,{'tau%g'%q:(c(go(n,2100.,4,12e6,9,0.,nl,q,1.5)),out[-1]['t_touch_min_ms']) for q in(.1,.3,1.,3.)})
    for nl in(1,2): P('회로 상실+채널 고장(못 알아챔)',nl,{(N,f):c(go(n,2100.,N,12e6,f,9.,nl,.3,1.5)) for N in(3,4,6) for f in(0,1,2,3)})
    for nl in(1,2): P('회로 상실+채널 고장(5 ms)',nl,{(N,f):c(go(n,2100.,N,12e6,f,.005,nl,.3,1.5)) for N in(3,4,6) for f in(0,1,2,3)})
    json.dump(out,open('coil_loss_gap.json','w'),indent=0,ensure_ascii=False)
