"""밀기 사슬: 부품을 d 로 밀면 막는 이웃도 함께 밀림. 그 사슬이 나사로 몸통에 묶인 부품에 닿으면 그 방향은 붙들림. 닿기까지의 거리 합도 냄."""
import json,heapq
H=json.load(open('hold_pairs.json')); J=json.load(open('out/parts.json')); D=list(next(iter(H.values()))); neg=lambda d:','.join(str(-int(c)) for c in d.split(','))
B={n:{d:dict(H[n][d]) for d in D} for n in H}
for n in H:
    for d in D:
        for q,s in H[n][d].items(): B[q][neg(d)][n]=min(s,B[q][neg(d)].get(n,99))
def run(glue,root='chassis'):
    G={n:set() for n in H}; 
    for s in J['screws']:
        h=('rear_R' if s['at'][1]<0 else 'rear_L') if s['head']=='rear' else s['head']; G[h].add(s['thread']); G[s['thread']].add(h)
    for a,b in glue: G[a].add(b); G[b].add(a)
    out={n:{} for n in H}
    for d in D:
        nd=neg(d); dist={root:0}; pq=[(0,root)]
        while pq:
            c,x=heapq.heappop(pq)
            if c>dist[x]: continue
            for y,s in list(B[x][nd].items())+[(y,0) for y in G[x]]:      # y 를 d 로 밀면 x 에 닿음
                if c+s<dist.get(y,1e9): dist[y]=c+s; heapq.heappush(pq,(c+s,y))
        for n in H: out[n][d]=dist.get(n)
    return out
def show(o,lim=4):
    for n,v in o.items():
        op=[d for d in D if v[d] is None]; lo=[(d,v[d]) for d in D if v[d] and v[d]>lim]
        if op or lo: print(n,'| 안 막힘',len(op),op if len(op)<10 else op[:3],'| 헐거움(mm 합)',sorted(lo,key=lambda x:-x[1])[:3])
if __name__=='__main__': show(run([]))
