import cadquery as cq,numpy as np,trimesh,shapely
D='/mnt/project-files/dryer24/design/step_tank/'; V=cq.Vector; L=lambda n:cq.importers.importStep(D+n+'.step').val()
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
N='body inlet_cage inlet_valve float_insert float_bottom float_disc float_capsule float_magnet lid front foot'.split(); S={n:L('tank_'+n) for n in N}; rib=L('housing_rib')
b=S['body']; q=b.BoundingBox(); print('몸체',b.isValid(),len(b.Solids()),round(b.Volume()/1e3,1),'cc',[round(v,1) for v in(q.xmin,q.xmax,q.ymin,q.ymax,q.zmin,q.zmax)])
for a in('inlet_cage','inlet_valve'): print(a,[(n,round(S[a].intersect(S[n]).Volume(),2),round(S[a].distance(S[n]),2)) for n in('body','float_insert','lid')])
print('갈비-마개',round(rib.intersect(S['inlet_valve']).Volume(),2),'갈비',[round(v,1) for v in(rib.BoundingBox().zmin,rib.BoundingBox().zmax)])
print('플로트-통 거리',round(S['float_disc'].distance(S['float_insert']),2),'마개 자리 둘레 살',[ [round(e.Length(),2) for e in cq.Edge.makeLine(V(x,308,825),V(x,308,846)).intersect(b).Edges()] for x in(67.5,68.5,92,94,96)])
v,f=b.tessellate(.08,.15); m=trimesh.Trimesh([p.toTuple() for p in v],f)
X,Y=np.meshgrid(np.arange(19.75,146,1.),np.arange(-.25,561,1.5)); st=[]; zz=np.arange(695.25,844.2,.5)
for z in zz:
    c=m.section(plane_origin=[0,0,z],plane_normal=[0,0,1]); k=np.zeros(X.shape,bool)
    if c is not None:
        for d in c.discrete:
            if len(d)>3: p=shapely.make_valid(shapely.Polygon(d[:,:2])); shapely.prepare(p); k^=shapely.contains_xy(p,X,Y)
    st.append(k)
st=np.array(st); np.savez_compressed('st.npz',st=st)
def layers(a): return (np.diff(np.r_[np.zeros((1,)+a.shape[1:],bool),a].astype(int),axis=0)==1).sum(0)
from scipy import ndimage as nd
for nm,sel in(('아래 통',zz<792),('위 통',zz>792)):
    a=st[sel]; n=layers(a); lab,c=nd.label(n>1); print(nm,'두 겹 이상 기둥',int((n>1).sum()),'/',int((n>0).sum()))
    for i in range(1,c+1):
        w=lab==i
        if w.sum()>=4:
            iy,ix=np.where(w); j=len(ix)//2; col=a[:,iy[j],ix[j]]; e=np.flatnonzero(np.diff(np.r_[0,col.astype(int),0])); print('   x',X[0,ix.min()],X[0,ix.max()],'y',Y[iy.min(),0],Y[iy.max(),0],'칸',int(w.sum()),'살 z',[(float(zz[sel][p]),float(zz[sel][r-1])) for p,r in zip(e[::2],e[1::2])])
# 왼벽 두께
for y in(60,105,134,163,250,279,285,300,320,337,395,511):
    print('y',y,[(z,[ (round(e.BoundingBox().xmin,1),round(e.Length(),2)) for e in sorted(cq.Edge.makeLine(V(15,y,z),V(34,y,z)).intersect(b).Edges(),key=lambda e:e.BoundingBox().xmin)][:2]) for z in(730,780,800,826)])
