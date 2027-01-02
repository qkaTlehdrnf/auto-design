# 가지 검사: 새 부품 ~ 본 조립체 (뺀 부품 빼고) 겹침·거리, 드럼 ~ 새 부품 거리
import cadquery as cq, os, json, sys
from concurrent.futures import ProcessPoolExecutor
D = '/mnt/project-files/dryer24/hp10/out/parts/'
B = '/mnt/project-files/dryer24/hp10/branch_autowash/parts/'
M = json.load(open(B + '../parts_branch.json'))
REM = {'wash_grommet', 'wash_grommet_plug', 'evap_guard', 'base_pan', 'hp_module_lower', 'hose_pump_out', 'hp_module_upper', 'plinth_sponge', 'plinth_filter_cassette'}
V = cq.Vector
def load(p):
    try: return cq.importers.importStep(p).val()
    except Exception: return None
def job(args):
    n, path, newnames = args
    s = load(path)
    if s is None: return []
    q = s.BoundingBox(); out = []
    for k in newnames:
        t = NEWS[k]; b = t.BoundingBox()
        if q.xmin > b.xmax + 6 or q.xmax < b.xmin - 6 or q.ymin > b.ymax + 6 or q.ymax < b.ymin - 6 or q.zmin > b.zmax + 6 or q.zmax < b.zmin - 6: continue
        d = s.distance(t); v = 0.0
        if d < 1e-3:
            try: v = s.intersect(t).Volume()
            except Exception: v = -1
        if d < 6: out.append((n, k, round(d, 2), round(v, 1)))
    return out
NEWS = {f[:-5]: load(B + f) for f in os.listdir(B) if f.endswith('.step')}
if __name__ == '__main__':
    todo = [(f[:-5], D + f, [k for k in NEWS]) for f in sorted(os.listdir(D)) if f.endswith('.step') and f[:-5] not in REM and not f.startswith('FAST__')]
    todo += [('NEW:' + k, B + k + '.step', [m for m in NEWS if m > k and 'wash_grommet_plug' not in (k, m)]) for k in NEWS]
    R = []
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(job, todo, chunksize=4): R += r
    clash = [r for r in R if r[3] > 0.5 or r[3] < 0]
    near = sorted([r for r in R if r[3] <= 0.5 and r[3] >= 0], key=lambda r: r[2])
    json.dump(dict(clash=clash, near=near), open(B + '../check_branch.json', 'w'), ensure_ascii=False, indent=0)
    print('clash', clash); print('near', near[:60])
