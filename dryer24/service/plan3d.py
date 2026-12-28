"""서비스 부서 4) 격자 탐색 (3차원 평행 이동, 8 mm, 처음 24 mm 는 4 mm): 정해진 묶음만 치웠을 때 부품이 캐비닛 밖으로 나올 길이 있는지.
회전은 안 봄 -> '못 나옴'은 '돌리지 않고는 못 나옴'. python3 plan3d.py <snap> <out>"""
import sys, json, heapq, time, numpy as np
from multiprocessing import Pool
import groups
groups.G["HP모듈"] += groups.G.pop("모듈덮개", [])
import sweep as W
CASES = [("드럼모터", ["오른옆판"]), ("아이들러", ["오른옆판"]), ("보조팬", ["뒤판"]), ("보조팬", ["오른옆판"]), ("송풍기", ["뒤판"]), ("송풍기", ["뒤판", "뒤덕트"]), ("송풍기", ["뒤판", "뒤덕트", "왼옆판", "전기함", "전기함덮개", "주기판", "방열팬", "펌프"]),
         ("펌프", ["앞판+문"]), ("펌프", ["왼옆판"]), ("주기판", ["앞판+문", "전기함덮개", "방열팬"]), ("주기판", ["왼옆판", "전기함덮개", "방열팬"]),
         ("드럼", ["앞판+문", "앞칸막이", "물통", "스냅링"]), ("앞칸막이", ["앞판+문", "물통"]), ("뒤덕트", ["뒤판"]), ("앞판+문", []),
         ("HP모듈", ["오른옆판", "앞판+문", "앞칸막이", "물통", "드럼", "스냅링", "드럼모터", "모터받침", "아이들러", "카세트", "펌프", "보조팬"]),
         ("HP모듈", ["오른옆판", "앞판+문", "앞칸막이", "물통", "드럼", "스냅링", "드럼모터", "모터받침", "아이들러", "카세트", "펌프", "보조팬", "뒤판", "뒤덕트"])]
def solve(c, tmax=300):
    g, rem = c; t0 = time.time(); obs = [h for h in W.G if h != g and h not in rem]
    lo = np.array([min(W.BB[n][0][i] for n in W.G[g]) for i in range(3)]); hi = np.array([max(W.BB[n][1][i] for n in W.G[g]) for i in range(3)])
    hits = {}
    def bad(o):
        o = np.array(o, float)
        for h in obs:
            for a in W.G[g]:
                for b in W.G[h]:
                    if W.hit(a, b, o): hits[h] = hits.get(h, 0) + 1; return True
        return False
    def dout(o):   # 밖까지 남은 거리 (바닥 방향 제외)
        return min(W.HI[0] - (lo[0] + o[0]), hi[0] + o[0], hi[1] + o[1], W.HI[1] - (lo[1] + o[1]), W.HI[2] - (lo[2] + o[2]))
    Q = [(dout((0, 0, 0)), 0, (0, 0, 0))]; seen = {(0, 0, 0): None}; n = 0
    while Q:
        _, k, o = heapq.heappop(Q); n += 1
        if dout(o) <= 0:
            path = [o]
            while seen[path[-1]] is not None: path.append(seen[path[-1]])
            return g, rem, "나옴", n, path[::-1][:: max(1, len(path) // 8)], {}
        if time.time() - t0 > tmax: return g, rem, "시간 초과", n, [], hits
        st = 4 if max(map(abs, o)) < 24 else 8
        for d in W.DIR.values():
            p = tuple(o[i] + d[i] * st for i in range(3))
            if p in seen or bad(p): continue
            seen[p] = o; heapq.heappush(Q, (dout(p) + 0.3 * (k + st), k + st, p))
    return g, rem, "못 나옴", n, [], dict(sorted(hits.items(), key=lambda x: -x[1]))
if __name__ == "__main__":
    with Pool(4) as po: R = list(po.imap(solve, CASES, chunksize=1))
    json.dump(R, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
    for r in R: print(r[0], "| 치움:", ",".join(r[1]), "|", r[2], r[3], r[4][-3:] if r[4] else r[5])
