import cadquery as cq,json,glob,os
V=cq.Vector;J=json.load(open('parts.json'));C={}
def L(n):
    if n not in C:
        try:C[n]=cq.importers.importStep(f'parts/{n}.step').val()
        except Exception as e:C[n]=None
    return C[n]
def ov(a,b):return not(a[0]>b[1] or b[0]>a[1] or a[2]>b[3] or b[2]>a[3] or a[4]>b[5] or b[4]>a[5])
def hit(s,skip=(),th=.5):
    q=s.BoundingBox();q=[q.xmin,q.xmax,q.ymin,q.ymax,q.zmin,q.zmax];o=[]
    for n,d in J.items():
        if n in skip or not ov(q,d['bb']):continue
        x=L(n)
        if x is None:o.append((n,'못읽음'));continue
        v=s.intersect(x).Volume()
        if v>th:o.append((n,round(v)))
    return o
if __name__=='__main__':
    M=('fire_sense_holder','fire_sense_screw','fire_sense_foam','ntc_fire','ntc_air_out','thermal_fuse')
    cyl=lambda r,l:cq.Solid.makeCylinder(r,l,V(520.5,75,279),V(1,0,0))
    for l in(30,60,100,140,160):print('드라이버 x 방향 Ø7',l,hit(cyl(3.5,l),M))
    print('손잡이 Ø25, 60 뒤',hit(cq.Solid.makeCylinder(12.5,60,V(560,75,279),V(1,0,0)),M))
    print('낮은 라쳇 30x20 (x520~550)',hit(cq.Solid.makeBox(30,90,20,V(521,-10,269)),M))
    for d in(5,10,18,25,35):
        print('받침 +x',d,{n:hit(L(n).translate(V(d,0,0)),M) for n in M if n not in('fire_sense_screw',) and hit(L(n).translate(V(d,0,0)),M)})
    print('받침 뺀 뒤 앞으로',{n:hit(L(n).translate(V(30,-70,0)),M) for n in M if hit(L(n).translate(V(30,-70,0)),M)})
    b=cq.Solid.makeBox(60,120,80,V(509,-30,240));print('손 상자',hit(b,M,5))
    print('둘레',sorted([(n,d['bb']) for n,d in J.items() if ov([500,660,0,110,235,320],d['bb']) and n not in M],key=lambda x:x[1][0]))
