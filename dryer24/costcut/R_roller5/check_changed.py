import cadquery as cq,os
from concurrent.futures import ProcessPoolExecutor
P='/mnt/project-files/dryer24/costcut/R_roller5/parts/';N=['rear_roller_bracket_L','rear_roller_bracket_R','rear_thrust_pad_L','rear_thrust_pad_R','rear_panel','scr_rear_shelf_L_530','scr_rear_shelf_L_556'];L=lambda p:cq.importers.importStep(p).val()
S={n:L(P+n+'.step') for n in N}
new={f for f in os.listdir(P)};import json;RM=json.load(open(P+'../parts_branch.json'))['_removed']
def j(f):
    s=L(f);n=os.path.basename(f)[:-5];b=s.BoundingBox();o=[]
    for k,t in S.items():
        q=t.BoundingBox()
        if k==n or b.xmin>q.xmax+1 or b.xmax<q.xmin-1 or b.ymin>q.ymax+1 or b.ymax<q.ymin-1 or b.zmin>q.zmax+1 or b.zmax<q.zmin-1: continue
        d=s.distance(t)
        if d<1.01:o.append((n,k,round(d,2),round(s.intersect(t).Volume(),1) if d<.01 else 0))
    return o
if __name__=='__main__':
    fs=[P+f for f in new]+['/tmp/snap2/'+f for f in os.listdir('/tmp/snap2') if f.endswith('.step') and not f.startswith('FAST__') and f not in new and f[:-5] not in RM]
    with ProcessPoolExecutor(4) as e: R=sum(e.map(j,fs,chunksize=6),[])
    print('겹침',[r for r in R if r[3]>.3]);print('받이',[r for r in R if 'pad' in r[1]])
