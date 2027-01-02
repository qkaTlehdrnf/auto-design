"""위아래로 빠지는지: 세로 줄마다 살-빈틈-살 이 있으면 걸림. + 두께"""
import trimesh,numpy as np,os,sys,json
H=os.path.dirname(os.path.abspath(__file__)); R={}
for n in('tank_tray','fill_bridge'):
    m=trimesh.load(os.path.join(H,'parts',n+'.stl')); lo,hi=m.bounds; s=1.0
    xs=np.arange(lo[0]+.37,hi[0],s); ys=np.arange(lo[1]+.41,hi[1],s); g=np.array(np.meshgrid(xs,ys)).reshape(2,-1).T
    o=np.c_[g,np.full(len(g),lo[2]-5)]; loc,ri,_=m.ray.intersects_location(o,np.tile([0,0,1.],(len(o),1)),multiple_hits=True)
    bad=[];A=0
    od=np.argsort(ri,kind='stable'); ri=ri[od]; z=loc[od,2]; sp=np.split(np.arange(len(ri)),np.flatnonzero(np.diff(ri))+1)
    for k in sp:
        if not len(k): continue
        q=np.sort(z[k]); q=q[np.r_[True,np.diff(q)>0.02]]
        A+=1
        if len(q)>=4 and len(q)%2==0:
            gap=q[2:-1:2]-q[1:-2:2]
            if gap.max()>0.1: bad.append([*o[ri[k[0]]][:2],*q[1:3]])
    bad=np.array(bad); print(n,'투영 cm2',A*s*s/100,'걸린 줄',len(bad))
    if len(bad):
        import collections
        c=collections.Counter((int(b[0]//10)*10,int(b[1]//20)*20,int(b[2]//5)*5) for b in bad); print(c.most_common(14))
    R[n]=dict(projected_cm2=A*s*s/100,undercut_cols=len(bad))
json.dump(R,open(os.path.join(H,'check_mold.json'),'w'))
