"""붙드는 것 없는 부품 검사 (QA R64): 부품마다 나사·핀·붙임·걸림·끼움 가운데 무엇으로 누구에게 묶였나. 나사는 build.py 표에서, 나머지는 아래 표에서 읽고 이웃까지의 실제 거리를 STEP 에서 잼 (닿음 0.6 이하). 끝으로 모두가 바닥판까지 이어지는지 봄 -> cad/hold.md"""
import json,os,re,cadquery as cq
H0=os.path.dirname(os.path.abspath(__file__)); J=json.load(open(H0+'/cad/parts.json')); S=json.load(open(H0+'/cad/screws.json'))
H={}
def h(m,to,*ns):
    for n in ns: H.setdefault(n,[]).append((m,to))
exec(open(H0+'/hold_table.py').read())
C={}
import fcl,numpy as np
def L(n):
    if n not in C:
        v,f=cq.importers.importStep(f'{H0}/cad/parts/{n}.step').val().tessellate(.1,.15); v=np.array([p.toTuple() for p in v]); m=fcl.BVHModel(); m.beginModel(len(v),len(f)); m.addSubModel(v,np.array(f)); m.endModel(); C[n]=fcl.CollisionObject(m)
    return C[n]
def dist(a,b): return max(0,fcl.distance(L(a),L(b),fcl.DistanceRequest(),fcl.DistanceResult()))
E={n:[] for n in J}
for s in S:
    for c in s['clamp']: E[c].append((s['into'],'나사 '+s['name'])); E[s['into']].append((c,'나사 '+s['name']))
bad=[];row=[]
for n in J:
    if n in H:
        for m,t in [(m,t) for m,to in H[n] for t in to.split(',')]:
            d=dist(n,t); E[n].append((t,f'{m} (거리 {d:.2f})')); E[t].append((n,m))
            if d>(HOSE if n.startswith('hose') else LIM.get(n,.6)): bad.append((n,t,m,round(d,2)))
    if not E[n]: bad.append((n,'묶는 것 없음'))
seen={'base_pan'};q=['base_pan']
while q:
    for b,_ in E[q.pop()]:
        if b not in seen: seen.add(b); q.append(b)
lost=[n for n in J if n not in seen]
with open(H0+'/cad/hold.md','w') as f:
    f.write(f'# 붙드는 것 검사 ({len(J)} 부품)\n\n묶는 것 없음·거리 0.6 초과 (호스 3.6, 스프링 고리 1.0, 손잡이 축 7.0, 단추 고무 1.4, 서랍 1.6 은 조임쇠·고리·축을 안 그려서): {bad or "없음"}\n\n바닥판까지 안 이어짐: {lost or "없음"}\n\n| 부품 | 무엇으로 누구에게 |\n|---|---|\n')
    for n in J: f.write(f'| {n} | '+'; '.join(sorted({f'{a}: {b}' for a,b in E[n]})[:6])+' |\n')
print('문제',bad); print('안 이어짐',lost)
