exec(open('/root/mfg/check/d2_1228/probe.py').read().split("print(len(BD)")[0])
src=open('/root/mfg/check/d2_1228/probe.py').read(); exec(src[src.index("def hit"):src.index("for x in(12,588)")])
Xc=lambda r,y,z,a,b:cq.Solid.makeCylinder(r,b-a,V(a,y,z),V(1,0,0))
sk=tuple(n for n in BD if n.startswith(('water_tank','band_drawer','tank_','orange','float')) and n!='tank_housing')
print('물통 쪽 뺀 것',sk); print('나사',[(n,bb(L(n))) for n in BD if 'lock' in n])
for z in(843.5,834,828,824,820):
    for r in(12,18): print('축 z',z,'머리 Ø',2*r,'머리',hit(Xc(r,30,z,18.2,78),sk),'손잡이 앞으로',hit(Y(r,60,z,-200,30),sk))
