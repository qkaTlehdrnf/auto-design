"""붙드는 것 없는 부품 검사. python3 hold2.py out 2 -> hold_pairs.json. 부품마다 26 방향으로 0.5/1/2/4/8 mm 밀어 겹침이 0.12 mm3 넘게 느는 이웃을 모두 적음."""
import sw2 as S, check as C, json, itertools, math, numpy as np
from check import R
from concurrent.futures import ProcessPoolExecutor
DR=[d for d in itertools.product((-1,0,1),repeat=3) if any(d)]
def f(n):
    o={}
    for d in DR:
        L_=math.sqrt(sum(c*c for c in d)); h={}
        for s in (.5,1.,2.,4.,8.):
            for m0 in S.M(n):
                m=m0.translate(tuple(s*c/L_ for c in d)); b=S.bb(m)
                for q in R:
                    if q!=n and q not in h and C.bbo(b,R[q]['bb']):
                        v=sum((m^x).volume()-(m0^x).volume() for x in S.M(q))
                        if v>.12: h[q]=s
        o[','.join(map(str,d))]=h
    return n,o
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: json.dump(dict(ex.map(f,R)),open('hold_pairs.json','w'))
