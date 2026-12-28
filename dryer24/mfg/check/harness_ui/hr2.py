exec(open('/tmp/hr.py').read().split("# 바닥 가로")[0])
for n in S:
    b=S[n].BoundingBox()
    if 'harness' in n or 'comp' in n or 'hv' in n: print(n,[round(v) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
for z in(270,285,300,312,322):
    for y in(12,20,30): T(f'가로 y{y} z{z}',bx(14,582,y-5,y+5,z-5,z+5))
T('왼쪽 세로 x14',bx(8,20,20,32,130,320)); T('오른쪽 고압 둘레 x560~600 z20~300',bx(560,600,1,45,20,300))
