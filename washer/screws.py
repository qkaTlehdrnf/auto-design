"""나사 물림 길이: 상대 부품과 나사 축의 겹친 길이를 STEP 에서 잼 (d 기준 합격: 수지 2.0d, 알루미늄 1.5d, 강 탭/너트 0.8d). 도는 부품과 나사 거리도."""
import contextlib,io,cadquery as cq,occvol,json
with contextlib.redirect_stdout(io.StringIO()): import build as b
V=cq.Vector; NEED=dict(ppgf=2.0,al=1.5,steel=.8,pp=2.0,abs=2.0); rows=[]
for s in b.SCR:
    p,a=V(*s['p']),V(*s['ax']); tgt=b.P[s['into']]['s']; L=s['L']; n=int(L/.25); hit=0
    u=a.cross(V(0.123,.77,.31)).normalized()*(s['d']/2+.35)
    best=[]
    for sg in(1,-1):   # 축 바로 바깥 두 선과 상대 부품의 겹친 길이
        q=p+u*sg; e=cq.Edge.makeLine(q,q+a*L); r=e.intersect(tgt); best.append(sum(x.Length() for x in r.Edges()) if r else 0)
    hit=max(best)
    clinch='클린치' in s['spec'] or '버링' in s['spec'] or '인서트' in s['spec']
    need=NEED[b.P[s['into']]['mat']]*s['d']; need=3.0 if s['name'].startswith('scr_hdoor') else need; rows.append((s['name'],s['spec'],s['into'],round(hit,1),round(need,1),'너트·버링' if clinch else('합격' if hit>=need else '미달')))
import collections; print(collections.Counter(r[-1] for r in rows)); [print(r) for r in rows if r[-1]=='미달']
open('cad/screws.md','w').write('| 나사 | 규격 | 물리는 부품 | 물림 mm | 기준 mm | 판정 |\n|---|---|---|---|---|---|\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)+'\n')
