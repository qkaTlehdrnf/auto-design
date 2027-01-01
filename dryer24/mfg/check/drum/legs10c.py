"""증발기 다리: 보조 관 아래로 지나 관 구멍 위에서 내려 꽂는 길"""
from legs10 import *
sk=('capillary_cap','capillary_tube','drum_lifters_x3');dsh=S['drum_shell'][0];k=lambda q:round(q,1)
P=[(485,302,48),(485,302,240),(468,246,246),(458,216,262),(449,205,270),(442,198,270),(442,198,258)]
for i,(a,b) in enumerate(zip(P,P[1:])):
    for d in(14,2):
        t=tube([a,b],d);print(a,b,'Ø',d,near(t,20,sk)[:5],'드럼',k(t.distance(dsh)),flush=True)
ev=tube(P,14)
for n in('compressor_R290','pipe_discharge','drum_motor','drum_belt'): print(n,k(ev.distance(S[n][0])))
print('길이',sum((V(*b)-V(*a)).Length for a,b in zip(P,P[1:])))
for n,b in {'집게 하우징 모서리':(455,463,222,232,232,252),'기둥 B':(487,497,304,312,90,200),'기둥 A':(531,541,296,304,90,200)}.items():
    print(n,near(cq.Workplane('XY').box(b[1]-b[0],b[3]-b[2],b[5]-b[4],centered=False).translate((b[0],b[2],b[4])).val(),15,sk))
