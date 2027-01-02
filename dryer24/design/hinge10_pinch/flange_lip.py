import sys,os
os.chdir('/root/work/h27s');sys.path.insert(0,'.');sys.argv=['x','25','mid','A','12']
import pg,trimesh,cadquery as cq
from multiprocessing import Pool
D='/mnt/project-files/dryer27/cad/door540/'
def job(c):
    y,sh=c
    import probe
    M=dict(pg.M)
    if y is not None:
        fp=cq.importers.importStep(D+'front_panel.step').cut(cq.Workplane().box(40,20+y,120,centered=False).translate((530,-20,470)));f=f'/tmp/fp{y}{sh[1]}.stl';cq.exporters.export(fp,f,tolerance=.03);M['front_panel']=trimesh.load(f,force='mesh')
    return y,sh,[(a,b,n,min(g),max(g),[round(float(q),1) for q in at]) for a,b,n,g,at in probe.run(M,pg.door,(597.5,-22.),530.,6,half=126,dias=(23,24,25),reach=40,back=5.6,shift=sh,step=1.0) if n]
if __name__=='__main__':
    m=pg.M['front_panel'].section(plane_origin=(0,0,530),plane_normal=(0,0,1)).vertices;k=(m[:,0]>545)&(m[:,0]<600);print(sorted({(round(a,1),round(b,1)) for a,b in m[k][:,:2]})[:30])
    with Pool(2) as p:
        for r in p.imap(job,[(None,(-1.1,0,-.9)),(None,(0,0,-.9)),(2.,(-1.1,0,-.9)),(3.,(-1.1,0,-.9))]): print(*r,flush=True)
