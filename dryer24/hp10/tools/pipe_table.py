"""pipe() 로 만든 관·배선 부품의 길이·단면 기대 부피 대 실제 CAD 부피 표 (QA 1727 요청). 사용: cd /tmp && python3 /mnt/project-files/dryer24/hp10/tools/pipe_table.py > out.md"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import core
_rec = {}
_pipe0, _add0 = core.pipe, core.add
def pipe(pts, d, di=None, *a, **k):
    s = _pipe0(pts, d, di, *a, **k); _rec[id(s)] = (list(pts), d, di, s); return s
def add(name, shape, *a, **k):
    if id(shape) in _rec and _rec[id(shape)][3] is shape: _rec[name] = _rec.pop(id(shape))
    return _add0(name, shape, *a, **k)
core.pipe, core.add = pipe, add
import build2 as B
for _n, _p in B.PARTS.items():
    r = _rec.get(id(_p["shape"]))
    if r and r[3] is _p["shape"]: _rec[_n] = _rec.pop(id(_p["shape"]))
print("| 부품 | 바깥 Ø | 안 Ø | 꺾임 | 길이 mm | 기대 mm³ (길이 x 단면) | CAD mm³ | 차 % |")
print("|---|---|---|---|---|---|---|---|")
for n, (pts, d, di, _s) in sorted((k, v) for k, v in _rec.items() if isinstance(k, str)):
    if n not in B.PARTS: continue
    di = di or 0.0
    L = sum(math.dist(a, b) for a, b in zip(pts[:-1], pts[1:]))
    exp = L * math.pi / 4 * (d * d - di * di)
    v = B.PARTS[n]["shape"].Volume()
    print(f"| {n} | {d} | {di} | {len(pts) - 2} | {L:.0f} | {exp:.0f} | {v:.0f} | {100 * (v - exp) / exp:+.1f} |")
