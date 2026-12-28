"""서비스 부서 3) 밀봉 히트펌프 모듈(덮개·보조 팬 포함 한 덩어리) 현장 교체 경로를 촘촘히 찾는다. python3 sweep_hp.py <snap> <out>"""
import sys, json, numpy as np
from multiprocessing import Pool
import groups
groups.G["HP모듈"] += groups.G.pop("모듈덮개") + groups.G.pop("보조팬")
import sweep as W, sweep2 as W2
def job(a):
    d1, h, d2 = a; v1 = np.array(W.DIR[d1], float); v2 = np.array(W.DIR[d2], float); g = "HP모듈"; blk = {}
    lo = np.array([min(W.BB[n][0][i] for n in W.G[g]) for i in range(3)]); hi = np.array([max(W.BB[n][1][i] for n in W.G[g]) for i in range(3)])
    W2.seg(g, v1 * 0, v1, h, 4, blk)
    i = int(np.argmax(abs(v2))); L = (W.HI[i] - lo[i]) if v2[i] > 0 else (hi[i] - W.LO[i])
    W2.seg(g, v1 * h, v2, L, 6, blk); return f"{d1}{h} 뒤 {d2}", blk
if __name__ == "__main__":
    J = [("+z", h, d) for h in (8, 12, 20, 28, 60, 300, 600) for d in ("+x", "-x", "-y", "+y")]
    with Pool(4) as po: R = dict(po.imap_unordered(job, J))
    json.dump(R, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
    for k, b in sorted(R.items(), key=lambda x: len(x[1])): print(k, {h: v[:1] + v[1:] for h, v in b.items()} if len(b) < 11 else sorted(b))
