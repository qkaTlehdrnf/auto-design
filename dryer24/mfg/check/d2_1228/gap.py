exec(open('/root/mfg/check/d2_1228/probe.py').read().split("print(len(BD)")[0])
a=L('tank_housing'); t=L('top_panel') if 'top_panel' in BD else None
print([n for n in BD if 'top' in n],bb(a)); 
for n in BD:
    if 'top' in n: print(n,bb(L(n)))
T=[n for n in BD if n.startswith('top')]
import itertools
for y0,y1 in((55,61),(61,63.2),(63.2,70),(100,200),(300,400),(540,566)):
    s=B(0,170,y0,y1,835,860); h=a.intersect(s)
    if h.Volume()<.01: continue
    q=bb(h); print(y0,y1,'하우징 위',q, [(n,round(h.distance(L(n).intersect(s)),2)) for n in T if L(n).intersect(s).Volume()>.01])
