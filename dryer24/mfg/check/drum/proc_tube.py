# 공정관 35 mm + 집게 밸브 자리 찾기 (안 나: 오른 옆판만 떼면 닿게). 옆판 R 은 뗀 상태
# 가정: 관 Ø6.35, 밸브 묶음 26 x 34 x 34 (관 따라 20~30 가운데), 손·공구 길 = 밸브에서 +x 로 x640 까지 44 x 44
import cadquery as cq,glob,os,itertools
p='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;S={}
R=(440,605,0,262,60,300)
def box(a,b,c,d,e,f): return cq.Solid.makeBox(b-a,d-c,f-e,V(a,c,e))
for f in glob.glob(p+'*.step'):
    n=os.path.basename(f)[:-5]
    if n=='side_panel_R' or os.path.getsize(f)>8e6: continue
    s=cq.importers.importStep(f).val();b=s.BoundingBox()
    if b.xmax>R[0] and b.xmin<R[1] and b.ymax>R[2] and b.ymin<R[3] and b.zmax>R[4] and b.zmin<R[5]:
        c=s.intersect(box(*R))
        if c.Volume()>1: S[n]=(c,c.BoundingBox())
print(len(S),sorted(S))
C=S['compressor_R290'][0];print('압축기',[round(v,1) for v in(S['compressor_R290'][1].xmin,S['compressor_R290'][1].xmax,S['compressor_R290'][1].ymin,S['compressor_R290'][1].ymax)])
def hit(b,skip=()):
    q=b.BoundingBox();o=[]
    for n,(s,c) in S.items():
        if n in skip or c.xmin>q.xmax or c.xmax<q.xmin or c.ymin>q.ymax or c.ymax<q.ymin or c.zmin>q.zmax or c.zmax<q.zmin: continue
        if s.distance(b)<=0: o.append(n)
    return o
ok=[]
for d in('+z','-z','+y','-y'):
  for x in(560,568,576,582):
    for y in range(20,250,12):
      for z in range(90,250,16):
        sg=1 if d[0]=='+' else -1
        if d[1]=='z':
            if not(80<=z+sg*35<=285): continue
            z0,z1=sorted((z,z+sg*35));t=box(x-13.2,x+13.2,y-13.2,y+13.2,z0,z1+0);zm=z+sg*25;v=box(x-13,x+21,y-17,y+17,zm-13,zm+13);a=box(x+21,640,y-22,y+22,zm-22,zm+22)
        else:
            y0,y1=sorted((y,y+sg*35))
            if y0<14 or y1>250: continue
            t=box(x-13.2,x+13.2,y0,y1,z-13.2,z+13.2);ym=y+sg*25;v=box(x-13,x+21,ym-13,ym+13,z-17,z+17);a=box(x+21,640,ym-22,ym+22,z-22,z+22)
        if hit(v) or hit(t) or hit(a): continue
        ok.append((d,x,y,z,round(C.distance(cq.Vertex.makeVertex(x,y,z)),0)))
print('되는 자리',len(ok))
for d in('+z','-z','+y','-y'):
    q=sorted([o for o in ok if o[0]==d],key=lambda o:o[4]);print(d,len(q),q[:8])
