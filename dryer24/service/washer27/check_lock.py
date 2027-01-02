from sv import *
off={'door_gasket','gasket_clamp_tub','gasket_ring_front','hose_gasket','door_lock','door_lock_roof'}|{n for n in J if J[n]['g']=='D'}|{s for s in S if S[s]['g']=='D'}
lk=L('door_lock')
for y in(18,22,26):
  print(y,{x:h for x in range(0,121,10) if (h:=hit(lk.translate(V(x,y,0)),off,ALL))})
print('문 구멍으로 나오기',[(x,y,hit(lk.translate(V(x,y,0)),off,ALL)) for x in(120,160,200) for y in(0,-40)])
print([n for n in S if 'lock' in n])
c=L('door_gasket');h=L('hose_gasket')
for d in(5,15,25,35):print('고무 아래 꼭지 위로',d,[ (n) for n in hit(h.translate(V(0,0,d)),off,ALL)])
