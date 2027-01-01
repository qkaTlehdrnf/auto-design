src=open('/tmp/judge3.py').read()
import re
i=src.index("for nm,o in ((");j=src.index("\n",i);k=src.index("def wall") 
s=src[:k]+src[src.index("hp=np.argwhere"):src.index("\n",src.index("hp=np.argwhere"))+1]
s=s.replace("/tmp/occ2.npz","/tmp/occ4.npz")
s+='''fp=z['fp']
def sh(n):  # 앞판을 바깥(-y)으로 n mm
  q=np.zeros_like(fp)
  if n>=0: q[:,:fp.shape[1]-n]=fp[:,n:]
  else: q[:,-n:]=fp[:,:n]
  return o0|q
for nm,o in (('새 안',sh(0)),('앞판 안으로 2',sh(-2)),('앞판 밖으로 2',sh(2)),('앞판 밖으로 4',sh(4)),('앞판 밖으로 3',sh(3))):'''+src[j:]
s=s.replace("<112","<140").replace("np.arange(0,112)","np.arange(0,140)").replace("c<=80","c<=110").replace("굽힘 80mm","굽힘 110mm").replace("hp[::2]","hp[::2]")
exec(s)
dh=nd.distance_transform_edt(~hv)
