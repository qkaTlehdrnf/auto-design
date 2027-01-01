import re
s=open('/tmp/v6/filter2_v3.py').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r("s=s.cut(box(282.2,317.8,14.3,YF+.1,121.8,168.2)).fuse(box(281,319,12.5,14.3,120.5,169.5))","s=s")
r("def two(h=21.5,y0=2.,y1=13.,b0=2.08,b1=2.46)","def two(h=21.5,y0=2.,y1=24.,b0=2.1,b1=2.5)")
r("cy(x,228,5,1.9,YF-2)","cy(x,228,4,1.9,YF-2)")
r("[(-1,19),(3,19),(3,22),(2,23),(-1,23)]","[(-1,16.9),(.8,16.9),(3,19),(3,22),(2,23),(-1,23)]")
r("box(x-3,x+3,26,116,44.05,45.5)","box(x-3,x+3,16.9,116,44.05,45.5)")
i=s.index("    s=s.fuse(rr((A0-.8,A1+.8,B0-.8,B1+.8),8.8,128.4,129.8)");j=s.index("\n",i)
s=s[:i]+"    s=s.cut(rr(grow(OUT,1),9,130.5,139).cut(rr(grow(OUT,-.8),7.2,130,140))).fuse(SNAP)"+s[j:]
# 뒤 턱: 0.5 여덟 토막을 새 자리 (0.8 안쪽) 로
k=s.index("    s=s.fuse(cq.Solid.makeLoft([t2");m=s.index("\n",k)
s=s[:k]+"""    o_=lambda e,y:w(OUT,e,y,8)
    SNAP=cq.Solid.makeLoft([o_(-.3,135.8),o_(-.8,136.8)],True).cut(rr(INN,6,135,138)).intersect(cq.Compound.makeCompound([box(x-11,x+11,135,138,z-20,z+20) for x in(222,300,378) for z in(45,242)]+[box(x-9,x+9,135,138,128,158) for x in(164,436)]))"""+s[m:]
s=s.split("if __name__")[0]+"""
c=cassette();print('덩어리',len(c.Solids()),c.isValid(),'g',round(c.Volume()*1.05e-3))
cq.exporters.export(cq.Workplane().add(c),'/tmp/v6/fix.step')
"""
open('/tmp/v6/mk2.py','w').write(s)
