import cadquery as cq,os,json
from concurrent.futures import ProcessPoolExecutor
P='/tmp/p5/';M=json.load(open('/tmp/parts_branch.json'));RM=M['_removed']
L=lambda p:cq.importers.importStep(p).val()
def near(a,b,m=.1): return not(a.xmin>b.xmax+m or a.xmax<b.xmin-m or a.ymin>b.ymax+m or a.ymax<b.ymin-m or a.zmin>b.zmax+m or a.zmax<b.zmin-m)
RS={n:L('/tmp/snap2/'+n+'.step') for n in RM if os.path.exists('/tmp/snap2/'+n+'.step')}
NS={f[:-5]:L(P+f) for f in os.listdir(P)}
def job(n):   # 본 부품 가운데 뺀 부품에 닿아 있던 것
    s=L('/tmp/snap2/'+n+'.step');b=s.BoundingBox()
    return n,[k for k,t in RS.items() if near(b,t.BoundingBox()) and s.distance(t)<.05],[k for k,t in NS.items() if near(b,t.BoundingBox()) and s.distance(t)<.05]
def j2(n):
    s=NS[n];b=s.BoundingBox();return n,[k for k,t in NS.items() if k!=n and near(b,t.BoundingBox()) and s.distance(t)<.05]
if __name__=='__main__':
    al=[f[:-5] for f in os.listdir('/tmp/snap2') if f.endswith('.step') and not f.startswith('FAST__') and f[:-5] not in RM and f[:-5] not in('rear_bulkhead','side_panel_L','side_panel_R')]
    print('없는 뺀 부품',[n for n in RM if n not in RS])
    with ProcessPoolExecutor(4) as e: A=list(e.map(job,al,chunksize=8));C=dict(e.map(j2,NS,chunksize=2))
    print('뺀 부품에 닿아 있던 본 부품:',[(n,r) for n,r,_ in A if r])
    for n,_,k in A:
        for q in k: C[q].append('본:'+n)
    json.dump(C,open('/tmp/rr/hold.json','w'),ensure_ascii=False)
    for n in sorted(C): print(n,len(C[n]),C[n][:5])
