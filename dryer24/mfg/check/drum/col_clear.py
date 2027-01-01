"""강판 기둥 안 (k1) 의 둘레 틈: 모든 부품 + 흔들 판 묶음 -13/0/+13도"""
exec(open('tool9.py').read().split("for x,y in((476")[0])
P={'발':bx(467.5,562,258,342,21.2,23.2),'기둥':bx(497,533,304,330,23.3,256.4),'앞판':bx(460,586,304,305.2,23.3,75),'앞판 발':bx(460,586,292,305,23.2,24.4),'뒤판':bx(477,586,328.8,330,23.3,60)}
sw=[n for n in S if any(k in n for k in('motor','spring','belt','swing','drum_drive','pulley','idler'))];print('흔드는 후보',sw)
for k,b in P.items():
    o=sorted((round(b.distance(s),1),n) for n,(s,q) in S.items() if q.xmin<b.BoundingBox().xmax+20 and q.ymin<b.BoundingBox().ymax+20 and q.ymax>b.BoundingBox().ymin-20 and q.zmin<b.BoundingBox().zmax+20 and q.zmax>b.BoundingBox().zmin-20)
    print(k,o[:9])
    for a in(-13,13):
        for n in sw:
            d=b.distance(S[n][0].rotate(V(575,0,140),V(575,1,140),-a))
            if d<25: print('   회전',a,n,round(d,1))
