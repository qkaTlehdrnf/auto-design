"""서비스 부서 2) 꺾인 경로: 먼저 v1 으로 h mm 움직이고 v2 로 끝까지 뺀다 (예: 들어 올린 뒤 옆으로).
지배되지 않는 (막는 묶음 집합이 더 작은) 경로만 남긴다. 실행: python3 sweep2.py <snap> <out.json>"""
import sys, json, numpy as np
from multiprocessing import Pool
import sweep as W
T = ["펌프", "주기판", "방열팬", "전기함", "전기함덮개", "송풍기", "드럼모터", "보조팬", "아이들러", "HP모듈", "모듈덮개", "뒤덕트", "드럼", "앞칸막이", "모터받침", "베어링"]
H = (16, 40, 80, 150, 260)
def seg(g, o0, v, L, st, blk):
    for s in np.arange(st, L + st, st):
        off = o0 + v * min(s, L)
        for h, ps in W.G.items():
            if h == g or h in blk: continue
            for a in W.G[g]:
                k = next((b for b in ps if W.hit(a, b, off)), None)
                if k: blk[h] = [[round(float(x)) for x in off], a, k]; break
def job(a):
    g, d1 = a; v1 = np.array(W.DIR[d1], float)
    lo = np.array([min(W.BB[n][0][i] for n in W.G[g]) for i in range(3)]); hi = np.array([max(W.BB[n][1][i] for n in W.G[g]) for i in range(3)])
    out = []; blk1 = {}; p = 0
    for h in H:
        seg(g, v1 * p, v1, h - p, 5, blk1); p = h
        if "바닥" in blk1: break
        for d2, v2 in W.DIR.items():
            v2 = np.array(v2, float)
            if abs(v1 @ v2) > 0 or d2 == "-z": continue
            i = int(np.argmax(abs(v2))); L = (W.HI[i] - lo[i]) if v2[i] > 0 else (hi[i] - W.LO[i])
            blk = dict(blk1); seg(g, v1 * h, v2, L, 8, blk)
            out.append((f"{d1}{h} 뒤 {d2}", blk))
    return g, out
if __name__ == "__main__":
    R = {g: [] for g in T}
    with Pool(4) as po:
        for g, o in po.imap_unordered(job, [(g, d) for g in T for d in ("+z", "-y", "+y", "-x", "+x")]): R[g] += o
    res = {}
    for g, o in R.items():
        o = sorted([(d, b) for d, b in o if "바닥" not in b], key=lambda x: len(x[1])); keep = []
        for d, b in o:
            if not any(set(k[1]) <= set(b) for k in keep): keep.append((d, b))
        res[g] = {d: b for d, b in keep}; print(g, [(d, sorted(b)) for d, b in keep[:6]])
    json.dump(res, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
