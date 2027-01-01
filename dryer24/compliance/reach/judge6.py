src=open('/tmp/judge3.py').read()
import re
i=src.index("for nm,o in ((");j=src.index("\n",i);k=src.index("def wall") 
s=src[:k]+src[src.index("hp=np.argwhere"):src.index("\n",src.index("hp=np.argwhere"))+1]
s=s.replace("/tmp/occ2.npz","/tmp/occ5.npz")
s+='''fp=z['fp']
fl=np.zeros_like(fp)
fl[58:60,12:22,22:221]=True; fl[341:343,12:22,22:221]=True   # 턱 10 mm: x158~160, x441~443, y0~10, z44~243
def sh(p,n):
  q=np.zeros_like(fp)
  if n>=0: q[:,:fp.shape[1]-n]=p[:,n:]
  return o0|q
for nm,o in (('지금 턱없음 0',sh(fp,0)),('턱 0',sh(fp|fl,0)),('턱 밖3',sh(fp|fl,3)),('턱 밖5',sh(fp|fl,5)),('턱 밖7',sh(fp|fl,7)),('턱 밖10',sh(fp|fl,10))):'''+src[j:]
s=s.replace("<112","<140").replace("np.arange(0,112)","np.arange(0,140)").replace("c<=80","c<=110").replace("굽힘 80mm","굽힘 110mm").replace("hp[::2]","hp[::2]")
exec(s)
dh=nd.distance_transform_edt(~hv)
