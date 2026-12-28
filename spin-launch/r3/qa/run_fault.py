"""사용: MASS=11130 FK=1 TI=0.05 python run_fault.py N LOCK PLATE 이름 [both] -> 결과 한 줄 JSON"""
import sys,json,collections,time
from dyn5_fault import *
from dyn5_fault import _z
set_num_threads(int(os.environ.get('NT','1')))
n=int(sys.argv[1]);L=float(sys.argv[2]);pl=float(sys.argv[3]);both=int(sys.argv[5]) if len(sys.argv)>5 else 1
T1=.0017453;t=time.time()
o=many(n,2007,0,0.,1.2,both,5e-4,.95,T1,L,pl);c,amp=classify(o,T1);ok=o[:,7]<0
U=pot(T1);iA=np.argmin(U[:300]);iB=380+np.argmin(U[380:]);im=iA+np.argmax(U[iA:iB]);E=np.interp(o[:,0],_z,U)+o[:,1]**2/2
A=o[:,0]<_z[im];use=(E-np.where(A,U[iA],U[iB]))/(U[im]-np.where(A,U[iA],U[iB])) # 1이면 가운데 문턱에 닿음
bad=(c=='충돌/이탈')|(c=='미결정');q=lambda a,p:float(np.percentile(a,p))
d=dict(name=sys.argv[4],mass=m_,FK=FK,TI=TI,n=n,counts=dict(collections.Counter(c.tolist())),fail=int(bad.sum()),
 fail_t0=[float(o[bad,13].min()),float(o[bad,13].max())] if bad.any() else None)
if ok.any(): d.update(gap_move_max_mm=float(max(o[ok,2].max(),-o[ok,3].min())*1e3),roll_max_mrad=float(o[ok,4].max()*1e3),pitch_max_mrad=float(o[ok,5].max()*1e3),
 gap_force_peak_of_limit=float(o[ok,11].max()/4e6),roll_force_peak_of_limit=float(o[ok,12].max()/2.5e6),
 barrier_used_p50_p99_max=[q(use[ok],50),q(use[ok],99),float(use[ok].max())],barrier_worst_t0=float(o[ok,13][np.argmax(use[ok])]))
d['sec']=round(time.time()-t);print(json.dumps(d,ensure_ascii=False),flush=True)
