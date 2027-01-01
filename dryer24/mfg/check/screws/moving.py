"""나사 끝과 도는 부품·벨트·팔 사이 거리. 나사 길이는 CAD 가 아니라 사양 글의 실제 길이 (M4x6 의 6) 로. 5 mm 안만 적음"""
import cadquery as cq,json,re,os,math
H='/mnt/project-files/dryer24/hp10/out/';D=H+'parts/';V=cq.Vector
names=[f[:-5] for f in os.listdir(D) if f.endswith('.step')]
mv=[n for n in names if re.search(r'^drum(?!_motor|.*felt|.*seal)|belt|impeller|pulley|idler_arm|idler_stop|aux_fan_120|shaft|lifter|roller_(?!bracket)',n)]
print('도는 것',mv)
P={n:cq.importers.importStep(D+n+'.step').val() for n in mv};B={n:s.BoundingBox() for n,s in P.items()}
for f in json.load(open(H+'fasteners.json')):
    m=re.search(r'(?:M|ST|PT ?)\s?[\d.]+x(\d+\.?\d*)',f['spec']);L=max(float(m[1]) if m else f['L'],f['L'] if f['kind']=='screw' else 1.5)
    r=f['d']/2 if f['kind']=='screw' else 7
    p=V(*f['p']);a=V(*f['axis']);t=cq.Solid.makeCylinder(r,L,p,a);h=cq.Solid.makeCylinder(f['d'] if f['d']<8 else 7.5,f['d']*.65,p-a*(f['d']*.65),a)
    for k,c in(('끝',t),('머리',h)):
        b=c.BoundingBox()
        for n in mv:
            q=B[n]
            if q.xmin>b.xmax+5 or q.xmax<b.xmin-5 or q.ymin>b.ymax+5 or q.ymax<b.ymin-5 or q.zmin>b.zmax+5 or q.zmax<b.zmin-5: continue
            d=c.distance(P[n])
            if d<5: print(f['name'],k,f'L{L:g}',n,round(d,2),flush=True)
