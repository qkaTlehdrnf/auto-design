import cadquery as cq,glob,os,json
from multiprocessing import Pool
P='/mnt/project-files/dryer24/hp10/out/parts/'
OUT=('door_outer','door_inner_bowl','door_gasket','door_magnet','hinge_','control_fascia','knob','button_cap','display_lens','controller_pcb','fire_buzzer','spare_side_plugs','front_panel','top_panel','water_tank','label_rating')
g=lambda p:cq.importers.importStep(p).val()
def j(a):
    n,o=a; A,Bs=g(f'dh2/{n}.step'),[]
    for m in o:
        s=g(P+m+'.step'); x=A.intersect(s); v=x.Volume()
        if v>.5: b=x.BoundingBox(); Bs.append((n,m,round(v,1),[round(q,1) for q in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)]))
    return Bs
if __name__=='__main__':
    R=[r for r in json.load(open('hp10bb.json')) if not r[0].startswith(OUT) and not isinstance(r[2],str)]
    J=[]
    for f in glob.glob('dh2/*.step'):
        n=os.path.basename(f)[:-5]
        b=g(f).BoundingBox(); q=(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)
        o=[r[0] for r in R if all(r[1][2*k]<q[2*k+1] and r[1][2*k+1]>q[2*k] for k in range(3))]
        if o: J.append((n,o))
    with Pool(4) as p:
        for x in p.imap_unordered(j,J):
            for y in x: print(*y)
