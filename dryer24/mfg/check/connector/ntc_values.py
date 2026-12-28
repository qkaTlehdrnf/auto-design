# 세 NTC (입구 10k, 출구 47k, 권선 100k, B 3950 가정) 가 바뀌었을 때 읽히는 온도와 서로의 차이
import math, itertools
N={'입구':10,'출구':47,'권선':100}
def rd(T,true,assumed): return 1/(1/(T+273.15)+math.log(true/assumed)/3950)-273.15
for T in(-10,25,43):
    for p in itertools.permutations(N):
        v=[rd(T,N[s],N[pos]) for pos,s in zip(N,p)]
        print(T,'바른' if p==tuple(N) else '바뀜',p,[round(x,1) for x in v],'최대 차이 %.1f'%(max(v)-min(v)))
