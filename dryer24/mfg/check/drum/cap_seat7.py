"""모세관 덮개 둘레의 잡을 자리 (일곱째 판)"""
import cadquery as cq,os
D='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;S={}
import time
new=max(os.path.getmtime(D+f) for f in os.listdir(D) if f.endswith('.step'))
for f in sorted(os.listdir(D)):
    if not f.endswith('.step') or os.path.getmtime(D+f)<new-3600: continue
    try: s=cq.importers.importStep(D+f).val();q=s.BoundingBox()
    except Exception: continue
    if q.xmax>430 and q.ymin<390 and q.ymax>250 and q.zmax>200 and q.zmin<320: S[f[:-5]]=(s,q)
c=S['capillary_cap'][0]
print(sorted(S))
for n,(s,q) in S.items():
    d=c.distance(s)
    if d<45 and n!='capillary_cap': print(n,round(d,1),[round(v) for v in(q.xmin,q.xmax,q.ymin,q.ymax,q.zmin,q.zmax)])
# z 단면
for z in(252,255,258,262,266):
    for n in('capillary_cap','hp_module_upper','hp_module_lower'):
        if n not in S: continue
        sl=S[n][0].intersect(cq.Workplane('XY').box(180,160,.4).translate((505,320,z)).val());print(z,n,[[round(v) for v in(b.xmin,b.xmax,b.ymin,b.ymax)] for b in(a.BoundingBox() for a in sl.Solids())][:8])
def near(b,k=4): return sorted((round(b.distance(s),1),n) for n,(s,q) in S.items() if n not in('capillary_cap',))[:k]
bx=lambda a,b,c,d,e,f:cq.Workplane('XY').box(b-a,d-c,f-e,centered=False).translate((a,c,e)).val()
print('아래 기둥 길 (x509~521 y314~326, z 아래로):')
for z0 in(240,220,200,180,160): print(z0,near(bx(509,521,314,326,z0,248)))
print('왼쪽 혀 길 x440~511 y312~328 z250~256',near(bx(440,509,312,328,250,256)));print('z257~260',near(bx(430,500,312,328,257,260)))
print('오른쪽 받침판 쪽 (옆판 롤러 받침?) x519~590',near(bx(521,590,312,328,250,256)));print('뒤로 y326~382 z250~256',near(bx(507,523,326,381.9,250,256)),'z246~256',near(bx(507,523,326,381.9,244,256)))
