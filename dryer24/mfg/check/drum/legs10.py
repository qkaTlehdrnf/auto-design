"""내린 코일의 다리 길, 드라이어 자리, 물 떨어지는 자리의 틈 (성능 조건 여섯)"""
import cadquery as cq,os
D='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;S={}
new=max(os.path.getmtime(D+f) for f in os.listdir(D) if f.endswith('.step'))
for f in sorted(os.listdir(D)):
    if not f.endswith('.step') or os.path.getmtime(D+f)<new-3600: continue
    try: s=cq.importers.importStep(D+f).val();q=s.BoundingBox()
    except Exception: continue
    if q.xmax>400 and q.ymin<420 and q.ymax>150: S[f[:-5]]=(s,q)
def near(b,lim=25,skip=()):
    B=b.BoundingBox();o=[]
    for n,(s,q) in S.items():
        if n in skip or n.startswith('drum_shell') or q.xmin>B.xmax+lim or q.xmax<B.xmin-lim or q.ymin>B.ymax+lim or q.ymax<B.ymin-lim or q.zmin>B.zmax+lim or q.zmax<B.zmin-lim: continue
        d=b.distance(s)
        if d<lim: o.append((round(d,1),n))
    return sorted(o)[:7]
def tube(pts,d):
    o=None
    for a,b in zip(pts,pts[1:]):
        a,b=V(*a),V(*b);c=cq.Solid.makeCylinder(d/2,(b-a).Length,a,b-a);o=c if o is None else o.fuse(c)
    return o
if __name__=='__main__':
    bb=lambda n:[round(v,1) for v in(S[n][1].xmin,S[n][1].xmax,S[n][1].ymin,S[n][1].ymax,S[n][1].zmin,S[n][1].zmax)]
    for n in S:
        if any(k in n for k in('pipe','drier','capill','compressor','evap','discharge','pclip','drain','sump','harness','wire','conn')): print(n,bb(n))
    dr=S['filter_drier'][0]
    print('액관~드라이어 겹침',[round(v,1) for v in (lambda c:(c.ymin,c.ymax,c.zmin,c.zmax))(S['pipe_liquid'][0].intersect(cq.Workplane('XY').box(30,110,40).translate((560,295,296)).val()).BoundingBox())])
    sk=('capillary_cap','capillary_tube')
    for dy in(0,-8,-12,-16): print('드라이어',dy,near(dr.translate(V(0,dy,0)),12,sk+('filter_drier','pipe_liquid')))
    A=tube([(560,347,296),(560,347,280),(541,306,262),(541,306,88)],2)
    B=tube([(485,302,40),(485,302,262),(446,200,266)],14)
    print('입구 다리',near(A,25,sk));print('증발기 다리 폼 Ø14',near(B,30,sk));print('증발기 다리 세로만',near(tube([(485,302,40),(485,302,250)],14),45,sk))
    print('물 떨어지는 자리',near(cq.Workplane('XY').box(75,70,18).translate((505,315,32.5)).val(),20,sk))
