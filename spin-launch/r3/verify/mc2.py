from dyn5 import *
import time,collections
set_num_threads(2)
T1=.0017453; res={}
C={'회로 2/12 상실, 제어 ±12 MN':(3000,9,0,1,0,5e-4,T1,1155.,0.),'회로 2/12 + 1벌 정지, 제어 ±12 MN':(3000,9,0,1.2,1,5e-4,T1,1155.,0.)}
sel=sys.argv[1:] 
for i,(k,a) in enumerate(C.items()):
    t=time.time(); n,mode,lo,hi,both,dl,tilt,L,pl=a
    o=many(n,1000*i+99,mode,float(lo),float(hi),both,dl,.95,tilt,L,pl); c,amp=classify(o,tilt); np.save('/home/user/w/v3/mcb%d.npy'%i,o)
    ok=o[:,7]<0; cn=dict(collections.Counter(c)); soft=int(((o[:,2]>.025)|(o[:,3]<-.020))[ok].sum())
    res[k]=dict(n=n,counts=cn,soft_touch=soft,xmax_mm=float(o[ok,2].max()*1e3) if ok.any() else None,xmin_mm=float(o[ok,3].min()*1e3) if ok.any() else None,roll_mrad=float(o[ok,4].max()*1e3) if ok.any() else None,pitch_mrad=float(o[ok,5].max()*1e3) if ok.any() else None,Aamp=float(amp[c=='A'].max()) if (c=='A').any() else 0,v_end_min=float(o[:,8].min()))
    print(k,res[k],round(time.time()-t),flush=True); json.dump(res,open('mc2.json','w'),ensure_ascii=False,indent=1)
