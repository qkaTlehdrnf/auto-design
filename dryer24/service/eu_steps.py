"""서비스 부서 8) EU 2025/1353 수리성 지수. 단계 = 부품(묶음) 하나를 떼거나 공구를 바꿈. python3 eu_steps.py <snap>
공구: 나사 지름마다 비트 하나 (ST4.2·M4 T20, M5 T25, M6 이상 육각), 스냅은 스퍼저. 손은 공구가 아님. 나사 머리 모양은 도면에 없어 가정."""
import json, sys, subprocess
import disasm as D
def bit(n):
    if n.startswith("scr_cart"): return "T20"
    f = next((f for f in D.fl if f["name"] == n), None)
    if f is None or n in {s["name"] for s in D.sn}: return "스퍼저"
    return "T20" if f["d"] < 4.9 else "T25" if f["d"] < 6 else f"육각 M{f['d']:g}"
def steps(target):
    r = D.solve(target); seq = []; cur = None; n = 0; done = set()
    for g in r["order"]:
        fs = [f for f in D.FS if g in f["j"] and f["n"] not in done and (len(f["j"] & set(r["order"])) == 1 or True)]
        done |= {f["n"] for f in fs}
        kinds = sorted({bit(f["n"]) for f in fs}, key=lambda k: k != cur)
        for k in kinds:
            if cur is not None and k != cur: n += 1; seq.append(k)
            cur = k
        n += 1; seq.append(f"[{g}]")
    return n, seq
MDS = dict(펌프=(.14, 16.1), 베어링=(.09, 18.9), 벨트=(.25, 40.9), 문=(.08, 3), 모터=(.05, 49.4), 주기판=(.28, 13.7), 팬=(.05, 7.7))
pt = lambda n, m: next((s for f, s in ((.7, 10), (.9, 7), (1.1, 4), (1.3, 1)) if n <= f*m + 1e-9), 0)
def index(st, bad_tool=("베어링",), bad_fast=(), info=10):
    W = sum(w for w, _ in MDS.values()); s = lambda f: sum(w*f(p) for p, (w, _) in MDS.items())/W
    return round(.45*s(lambda p: pt(st[p], MDS[p][1])) + .225*s(lambda p: 0 if p in bad_fast else 10) + .225*s(lambda p: 0 if p in bad_tool else 10) + .1*info, 2)
T = dict(펌프=["펌프"], 베어링=["뒤판", "스냅링"], 벨트=["앞칸막이"], 모터=["드럼모터"], 주기판=["주기판"], 팬=["송풍카트리지"] if D.MOD else ["송풍기"])
if __name__ == "__main__":
    st, sq = {"문": 1}, {"문": ["[문]"]}
    for p, t in T.items(): st[p], sq[p] = steps(t)
    # 최적화 밖의 마무리: 벨트 1, 베어링 = 스냅링 플라이어 1 + 육각 1 + 하우징 1 + 풀러 1 + 베어링 1, 송풍기 모터 = 하우징 앞판 1 + 임펠러(육각) 1 + 임펠러 1 + T20 1 + 모터 1
    st["벨트"] += 1; st["베어링"] += 5; st["팬"] += 0 if D.MOD else 5
    print("송풍기 카트리지" if D.MOD else "지금 설계")
    for p in MDS: print(f"{p}: {st[p]} 단계 / 평균 {MDS[p][1]} -> {pt(st[p], MDS[p][1])} 점", " ".join(sq[p]))
    r = {"나쁜 경우(베어링 특수 공구 0점, 압입을 재사용 못 하는 체결로 봄)": index(st, bad_fast=("베어링",)), "보통(베어링 특수 공구 0점)": index(st), "베어링까지 기본 공구": index(st, ())}
    print(r); json.dump(dict(steps=st, index=r, seq=sq), open(f"{D.OUT}/eu_steps{'_mod' if D.MOD else ''}.json", "w"), indent=1, ensure_ascii=False)
